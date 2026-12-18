"""Desplazamientos de SC 57, dibujo y disparos de la capa 7 del traje 107."""
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from capas_marcha import costume
from marcha import walk, require


def reference():
    for start, target, ticks in [(200, 210, 2), (210, 400, 24)]:
        steps = walk(start, target, 0, 123, 123, room=60, zone=1)
        require(len(steps) == ticks and steps[-1][:2] == (target, 123), (start, steps))
        for t, frame in enumerate(steps, 1):
            require(frame[0] == min(target, start+t*2040//256), (start, t, frame))

    hits = []
    def setup(vm):
        paint = costume(vm, 107, 1)
        cycle = 0

        def mark(c, address, size, data):
            hits.append(cycle+1)

        vm.cpu.hook_add(UC_HOOK_CODE, mark, begin=0xdc95, end=0xdc95)
        def sample():
            nonlocal cycle
            result = paint()
            cycle += 1
            return result
        return sample

    steps = walk(400, 194, 1, 123, 123, setup=setup, room=60, zone=1)
    require(len(steps) == 26 and steps[-1][:2] == (194, 123), 'destino')
    require(hits == [3,5,7,11,13,15,19,21,23], hits)
    print('DOS confirmó los tres tramos y las nueve marcas de las ruedas')
    for t, (x, y, facing, area, moving, (_, layers)) in enumerate(steps, 1):
        require(area == 1, (t, area))
        yield x, y, facing, int(t in hits), layers


def compare(exe):
    output = subprocess.check_output([exe, '--ruedas'], text=True)
    total = 0
    for t, (expected, line) in enumerate(zip(reference(), output.splitlines(), strict=True), 1):
        x, y, facing, hit, *raw = map(int, line.split())
        layers = tuple(zip(raw[::2], raw[1::2], strict=True))
        require((x, y, hit) == (expected[0], expected[1], expected[3]), (t, line, expected))
        # Tras la llegada el motor sustituye al caminante por el rival de la clase.
        if t < 26:
            require(facing == expected[2], (t, facing, expected[2]))
        require(layers == expected[4], (t, layers, expected[4]))
        total += len(layers)
    print('Coinciden 26 posiciones, las marcas de sonido y', total, 'celdas')


if __name__ == '__main__':
    compare(sys.argv[1])
