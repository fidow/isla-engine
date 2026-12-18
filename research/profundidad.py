"""Compara tablas SA y marcha con escala variable con la edición DOS."""
from struct import iter_unpack, pack
import json
import subprocess
import sys
from pasos import Original, ROOT, require, UC_X86_REG_BP, UC_X86_REG_IP



def table(vm, row):
    a, y0, b, y1 = row
    require(y0 != y1, row)
    # DD3A reserva 200 bytes. Entregar el destino y ejecutar el bucle completo.
    vm.cpu.reg_write(UC_X86_REG_BP, 0xf000)
    vm.cpu.mem_write(0x3effc, pack('<HH', 6, 0x4200))
    vm.cpu.mem_write(0x3f008, pack('<hhhh', y0, a, y1, b))
    vm.cpu.emu_start(0xdd5d, 0xdda1, count=8000)
    require(vm.cpu.reg_read(UC_X86_REG_IP) == 0xdda1, 'fin de tabla')
    return bytes(vm.cpu.mem_read(0x42006, 200))


def tables(vm, exe):
    sys.path.insert(0, str(ROOT/'editor'))
    from caminos import walk_frames
    rows = []
    for path in sorted((ROOT/'src/salas').glob('*/LE/*/RO/SA')):
        key = path.parent.parent.name[3:]
        room = json.loads((ROOT/f'game/rooms/{key}.json').read_bytes())
        raw = list(iter_unpack('<hhhh', path.read_bytes()[6:]))
        require([list(row) for row in raw] == room['scaling'], key)
        for i, row in enumerate(raw):
            if row[1] == row[3]:
                # DD63 no rellena la tabla. Tampoco se utiliza en las zonas.
                require(all(area['scale'] != 32768+i for area in room['areas']), (key, i))
            else:
                rows.append((key, i, row))
    request = ''.join('%d %d %d %d\n' % row for _, _, row in rows)
    lines = subprocess.check_output([exe, '--escalas'], input=request, text=True).splitlines()
    for (key, i, row), line in zip(rows, lines, strict=True):
        expected = table(vm, row)
        actual = bytes(map(int, line.split()))
        # Una zona vertical aislada permite consultar las 200 alturas del editor.
        area = dict(corners=[[0,0],[1,0],[1,199],[0,199]], scale=32768, flags=0)
        sample = dict(areas=[area], scaling=[row])
        editor = bytes(f[3] for f in walk_frames(sample, [[0,0],[0,199]], 1, 1))
        require(actual == expected == editor, (key, i, row))
    print(len(rows), 'tablas y', 200*len(rows), 'alturas iguales en DOS, motor y editor')
    return next(row for key, i, row in rows if key == '0038' and i == 0)


def motion(vm, row):
    from marcha import walk, order
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_SP
    from struct import unpack
    scale = table(vm, row)
    goals = []

    def setup(actor):
        nonlocal vm
        vm = actor
        cpu = vm.cpu
        # BX ocupa 42000. Mantener SA en otro segmento durante las cuatro órdenes.
        cpu.mem_write(0x43006, scale)
        cpu.mem_write(vm.DS+0x6fb2, pack('<HH', 0, 0x4300))
        cpu.mem_write(vm.DS+0x38c4, pack('<H', 32768))

        def target(cpu, address, size, data):
            sp = cpu.reg_read(UC_X86_REG_SP)
            goals.append(unpack('<hh', cpu.mem_read(0x30004+sp, 4)))

        cpu.hook_add(UC_HOOK_CODE, target, begin=0xc0be, end=0xc0be)
        return lambda: goals[-1]

    point = (320, 72)
    # LS 203. El destino de cada objeto se entrega sin proyectar.
    for i, (x, y) in enumerate(((257,92),(141,98),(244,106),(263,164))):
        goals.clear()
        if i == 0:
            samples = walk(point[0], x, 2, point[1], y, setup=setup, room=38, zone=4)
        else:
            samples = order(vm, x, y, lambda: goals[-1])
        frames = []
        goal = goals[0]
        for px, py, _, zone, _, next_goal in samples:
            frames.extend([(*point, *goal)]*3)
            point, goal = (px, py), next_goal
        require(zone == (4,0,2,3)[i], (i, zone))
        print('LS 203', goals, len(samples), 'ciclos, zona', zone)
        yield frames


if __name__ == '__main__':
    vm = Original()
    row = tables(vm, sys.argv[1])
    output = subprocess.check_output([sys.argv[1], '--pasos'], text=True)
    data = [tuple(map(int, line.split())) for line in output.splitlines()]
    require(data[-1][1:] == (256,166,0,0), 'escaleras')
    groups = []
    for t, *frame in data[:-1]:
        if not groups or t != previous+1:
            groups.append([])
        groups[-1].append(tuple(frame))
        previous = t
    for actual, expected in zip(groups, motion(vm, row), strict=True):
        for i, (a, b) in enumerate(zip(actual, expected, strict=True)):
            require(a == b, (i, a, b))
    print(len(groups), 'recorridos y', len(data)-1, 'pasos de 30 Hz idénticos')
