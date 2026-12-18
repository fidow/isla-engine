"""Marcha hasta la manija y descenso de la puerta en LS 205 de la sala 37."""
import json
from struct import pack, unpack_from
import subprocess
import sys

from marcha import Original, ROOT, prepare, order, require
from profundidad import table
from reloj_mirador import DS, message_clock


def verify(program):
    cpu, records, run, word, _ = message_clock()
    code = records[37, 'LS_0205'][2][7:]
    obj = records[37, 'OC_0483'][2]
    require(code[0x7b:0x84] == bytes.fromhex('36 08 e301 ae 01 08 62 ca'), 'manija')
    require(code[0x96:0x99] == bytes.fromhex('1c 07 80'), 'sonido de la manija')
    require(code[0xaa:0xad] == bytes.fromhex('1c 07 80'), 'sonido de la puerta')
    cpu.mem_write(0x40000, code)
    pc = 0x9f
    heights = []
    for _ in range(150):
        if pc == 0xb7:
            break
        if pc == 0xaa:
            # Registrar la posición del actor 5 y omitir el sonido y la cesión.
            heights.append(word(0x3d8e+10))
            pc = 0xad
        else:
            # Restituir la ranura del guion tras colocar al actor sin sala cargada.
            cpu.mem_write(DS+0x6000, bytes(1))
            cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
            run(0x64fe, 0x652a)
            pc = word(0x6f5a)
    require(pc == 0xb7 and heights == list(range(76, 101)), heights)

    room = json.loads((ROOT/'game/rooms/0037.json').read_text('utf8'))
    scale = table(Original(), room['scaling'][0])
    start = unpack_from('<hh', code, 0x51)
    pause = unpack_from('<hh', code, 0x57)
    handle = unpack_from('<hh', obj, 13)
    require((start, pause, handle) == ((137, 140), (275, 130), (299, 130)), 'posiciones')
    vm = prepare(*start, 1, 37, 5)
    vm.cpu.mem_write(vm.DS+0x3123, bytes([5]))
    vm.cpu.mem_write(0x43006, scale)
    vm.cpu.mem_write(vm.DS+0x6fb2, pack('<HH', 0, 0x4300))
    vm.cpu.mem_write(vm.DS+0x38c4, pack('<H', 32768))
    steps = order(vm, *pause)
    require(len(steps) == 18, steps)
    steps += order(vm, *handle, arrival=obj[17] & 3)
    require(len(steps) == 22, steps)
    result = subprocess.check_output([program, '--manija'], text=True)
    for cycle, (sample, line) in enumerate(zip(steps, result.splitlines(), strict=True)):
        require(sample[:3] == tuple(map(int, line.split())), (cycle, sample, line))
    print('OK 22 ciclos de marcha y 25 alturas de la puerta de la jaula')


if __name__ == '__main__':
    verify(sys.argv[1])
