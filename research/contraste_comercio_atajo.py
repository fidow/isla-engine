"""Contrasta OC 994 y los dos regresos de LS 203 con HousePath ciclo a ciclo.

Desde la raíz, compilar contraste_comercio_atajo.cpp con C++20 e incluir los
directorios de la raíz y de recursos.hpp. Pasar su ejecutable a esta sonda.
Solo usa la copia local. No requiere instalar el juego en el motor.
"""
import subprocess
import sys

from bloques import index_disks, root, require
from capas_marcha import prepare_costume
from marcha import prepare, advance
from ritmo_melee import Scheduler


def pose(machine):
    return tuple(machine.number(offset, size) for offset, size in (
        (0x3d1c, 2), (0x3d90, 2), (0x4e25, 1), (0x4f55, 1)))


def original(disk, direction, x, y, facing):
    # Partimos del cruce 866 en la zona 18, con el traje de viaje 3.
    vm = prepare(x, y, facing, 85, 18)
    prepare_costume(vm, 3, facing)
    vm.cpu.mem_write(vm.DS + 0x3123, bytes([18]))
    machine = Scheduler()
    cpu = machine.cpu
    cpu.mem_write(vm.DS, bytes(vm.cpu.mem_read(vm.DS, 65536)))
    # El planificador necesita el segmento 4200, mover BX a 4800.
    cpu.mem_write(0x48000, bytes(vm.cpu.mem_read(0x42000, 4096)))
    cpu.mem_write(0x46000, bytes(vm.cpu.mem_read(0x46000, 8192)))
    machine.word(0x5102, 0x4800)

    def blocked():
        return tuple(cpu.mem_read(0x48000 + 18 + 20*i, 1)[0] for i in (43, 44, 45))

    machine.run(disk[85, 'EN'][2][6:], 0x61, 0x6d)
    require(blocked() == (128,)*3, ('cierre EN', blocked()))
    if direction == 1:
        code = disk[85, 'OC_0994'][2]
        start, wait, source = 0x2b, 0x45, 0
    else:
        code = disk[85, 'LS_0203'][2][7:]
        start, wait, source = 2, 0x35, 61 if direction == 2 else 64
    delay = machine.run(code, start, wait, local={0: source})
    require(delay == (0 if direction == 1 else 1), ('espera', delay))
    require(blocked() == (0,)*3, ('apertura', blocked()))
    require((machine.number(0x4fc2), machine.number(0x4ffe)) == (2, 2), 'velocidad')
    frames = [pose(machine)] * delay
    frames.extend(frame[:4] for frame in advance(machine.vm))
    if direction != 1:
        machine.run(code, wait, 0x45)
        require(blocked() == (128,)*3, ('cierre LS 203', blocked()))
    return frames


def compare(program):
    disk = index_disks(root/'MONKEY')
    cases = [(route, 72, 86, face) for route in (1, 2, 3) for face in range(4)]
    lines = ''.join(' '.join(map(str, row)) + '\n' for row in cases)
    output = subprocess.check_output([program], input=lines, text=True).splitlines()
    for case, line in zip(cases, output, strict=True):
        expected = original(disk, *case)
        values = iter(map(int, line.split()))
        actual = list(zip(values, values, values, values, strict=True))
        require(actual == expected, (case, actual, expected))
        print(case, len(expected), 'ciclos', expected[0], '→', expected[-1])


if __name__ == '__main__':
    compare(sys.argv[1])
