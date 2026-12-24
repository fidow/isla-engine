"""Sala 2. Cruzar cada marcha de LS 200 y diez retornos de LS 202 con DOS."""
from itertools import product
from struct import pack
import subprocess
import sys
from bloques import index_disks
from marcha import ROOT, prepare, order, require
from sonda_cuevas import project


def cases():
    points = list(product(range(149, 154), range(124, 129)))
    for start, goal, face in product(points, points, range(4)):
        yield start, goal, face
    origins = [(141, 128), (150, 126), (151, 126), (157, 122), (175, 116),
               (151, 96), (121, 126), (181, 126), (169, 132), (148, 132)]
    for start, face in product(origins, range(4)):
        yield start, (151, 126), face


def original():
    disks = index_disks(ROOT/'MONKEY')
    en = disks[2, 'EN'][2][6:]
    loop = disks[2, 'LS_0200'][2][7:]
    center = disks[2, 'LS_0202'][2][7:]
    h = bytes.fromhex
    require(disks[20, 'LS_0202'][2][7+0xca:7+0xd0] == h('01 02 8d00 8000'), 'salida de playa')
    require(en[0x5b:0x65] == h('13 02 01 49 04 01 01 12 02 ff'), 'traje 73, paso 1, ancho 2')
    require(en[0x6f:0x72] == h('0a ca ff'), 'inicio de LS 202')
    require(en[0xf3:0x107] == h('1a00400900 3081004080 460040 4400400c00f1ff'), 'zonas 9 a 12')
    require(center == h('1e0297007e00 ae0102 2ac8019700017e00ff a0'), 'centro 151,126')
    require(loop[:0x2b] == h('ac024081004006160000040201020003ff ac034081014006160000040201020003ff'
                              '7e0202400340 ae0102'), 'sorteos y espera del actor 2')
    require(disks[10, 'SC_0001'][2][6+0x760:6+0x765] == h('1a13000600'), 'reloj de seis unidades')

    # Se reutiliza el primer actor de la sonda de marcha con los límites de EN.
    vm = prepare(151, 126, 1, 2, 0)
    cpu = vm.cpu
    for addr in (0x4fc2, 0x4ffe):
        cpu.mem_write(vm.DS+addr, pack('<H', 1))
    for area in range(9, 13):
        cpu.mem_write(0x42001+20*area+17, b'\x80')
    registers = cpu.context_save()
    data = bytes(cpu.mem_read(vm.DS, 0x8000))
    for start, goal, facing in cases():
        cpu.context_restore(registers)
        cpu.mem_write(vm.DS, data)
        x, y, zone = project(vm, *start)
        require((x, y) == start and zone <= 8, (start, zone))
        for addr in (0x4f55, 0x3109, 0x3123):
            cpu.mem_write(vm.DS+addr, bytes([zone]))
        for addr, value in ((0x3d1c, x), (0x3d90, y)):
            cpu.mem_write(vm.DS+addr, pack('<H', value))
        cpu.mem_write(vm.DS+0x4e25, bytes([facing]))
        yield [frame[:3] for frame in order(vm, *goal)]


def compare(program):
    rows = subprocess.check_output([program, '--mapa-mono'], text=True).splitlines()
    totals = [0, 0]
    for i, (params, expected, row) in enumerate(zip(cases(), original(), rows, strict=True)):
        native = list(zip(*[iter(map(int, row.split()))]*3, strict=True))
        require(native == expected, (params, native, expected))
        totals[i >= 2500] += len(native)
    require(totals == [7460, 1220], totals)
    print('LS 200, 2500 órdenes y 7460 ciclos. LS 202, 40 órdenes y 1220 ciclos. Posición y orientación coincidentes.')


if __name__ == '__main__':
    compare(sys.argv[1])
