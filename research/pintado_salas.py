"""Contrasta orden, índices y planos en salas preparadas contra el repintado VGA."""
from collections import Counter
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import subprocess
import sys

from PIL import Image

from bloques import require, root
from objetos_sueltos import Room, script
from seleccion_dos import room_sizes


def package():
    # Repetir la generación para localizar cada imagen dentro de art::store.
    # El ejecutable de prueba lee los píxeles de su propia compilación.
    sys.path.insert(0, str(root/'tools'))
    import recursos
    emitted = set()
    original = recursos.bitmap
    previous = getattr(recursos, 'emit', None)

    def record(name, path, *args, **kwargs):
        if path.startswith('objects/'):
            emitted.add(tuple(map(int, Path(path).stem.split('-'))))
        original(name, path, *args, **kwargs)

    try:
        recursos.emit = lambda _: None
        recursos.bitmap = record
        recursos.export()
    finally:
        recursos.bitmap, recursos.emit = original, previous
        sys.path.pop(0)
    require(len(emitted) == 568, len(emitted))

    @lru_cache(None)
    def image(room, depth, n=None):
        folder = 'backgrounds' if n is None else 'objects'
        directory = 'masks' if n is None else 'object-masks'
        key = f'{room:04}' if n is None else f'{room:04}-{n:04}'
        paths = [root/f'assets/{folder}/{key}.png']
        paths += [root/f'assets/{directory}/{key}-{i+1}.png' for i in range(depth)]
        result = []
        for path in paths:
            with Image.open(path) as im:
                if not result:
                    result.extend(im.size)
                require(im.size == tuple(result[:2]), path)
                result.append(recursos.offsets[bytes(im.getdata())])
        return tuple(result)
    return emitted, image


def cases(room, images, image):
    # La copia compara el bit alto de Y con el estado del padre. Se activan
    # los ascendientes necesarios, excepto si son incompatibles con la pareja.
    objects, parents = [], {}
    for n in room.ids:
        if (room.number, n) not in images:
            continue
        data = script(room.number, f'OC_{n:04}')
        if data[12]:
            parents[n] = room.ids[data[12]-1], data[10] >> 7
        x, y = room.pos(n)
        w, h = image(room.number, len(room.back)-1, n)[:2]
        objects.append((n, x, y, w, h))

    def choose(active):
        wanted = set(active)
        for n in active:
            while n in parents:
                n, state = parents[n]
                if not state or n in wanted:
                    break
                wanted.add(n)
        shown = set(wanted)
        for n in wanted:
            ancestor = n
            while ancestor in parents:
                ancestor, state = parents[ancestor]
                if state != (ancestor in wanted):
                    shown.remove(n)
                    break
        return wanted, tuple(n for n in reversed(room.ids) if n in shown)

    # Fondo sin objetos, cada objeto solo y cada par con intersección rectangular.
    yield (), 0, *choose(())
    for n, x, y, w, h in objects:
        yield (n,), min(x, room.width-320), *choose((n,))
    for (a, x, y, w, h), (b, u, v, s, t) in combinations(objects, 2):
        if max(x, u) < min(x+w, u+s) and max(y, v) < min(y+h, v+t):
            yield (a,b), min(max(x,u), room.width-320), *choose((a,b))


def check(exe):
    images, image = package()
    frequencies = Counter()
    seen = set()
    with subprocess.Popen([exe, '--planos'], stdin=subprocess.PIPE, stdout=subprocess.PIPE) as app:
        for room, width, height in room_sizes():
            if not height or room == 90:
                continue
            base = Room(room)
            views = {0: base}
            for active, camera, wanted, order in cases(base, images, image):
                if camera not in views:
                    views[camera] = Room(room, camera)
                vm = views[camera]
                for n in vm.ids:
                    vm.estado(n, int(n in wanted))
                expected = vm.draw()
                where = (room, camera, active)
                require(tuple(vm.orders) == order, ('orden', where, vm.orders, order))
                depth = len(expected)-1
                w, h, *offsets = image(room, depth)
                require((w,h) == (width,height), where)
                fields = [w,h,camera,depth,len(order),*offsets]
                for n in order:
                    fields.extend((*vm.pos(n), *image(room, depth, n)))
                    seen.add((room, n))
                app.stdin.write((' '.join(map(str, fields))+'\n').encode())
                app.stdin.flush()
                for plane, data in enumerate(expected):
                    got = app.stdout.read(len(data))
                    require(len(data) == len(got), (where, plane, len(got)))
                    if data != got:
                        offset = next(i for i, (a,b) in enumerate(zip(data, got)) if a != b)
                        raise AssertionError((where, order, plane, offset, data[offset], got[offset]))
                    frequencies['bytes' if plane else 'pixels'] += len(data)
                frequencies[len(active)] += 1
                if not set(active).issubset(order):
                    frequencies['suppressed'] += 1
        app.stdin.close()
        require(app.wait() == 0, app.returncode)
    require(seen == images, (images-seen, seen-images))
    require((frequencies[0],frequencies[1],frequencies[2]) == (80,568,2235), frequencies)
    print(frequencies)


if __name__ == '__main__':
    check(sys.argv[1])
