"""Estado AD 28 e isSoundRunning real en la misma máquina de SC 105.

No sintetiza audio ni lee ninguna partitura. Se registran exclusivamente
la actividad del efecto, la petición del tema y las posiciones del guion.
"""
from collections import Counter
import argparse
from functools import lru_cache
from pathlib import Path
import subprocess

from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.x86_const import (UC_X86_REG_DI, UC_X86_REG_IP, UC_X86_REG_CS, UC_X86_REG_DS,
                               UC_X86_REG_ES, UC_X86_REG_SS, UC_X86_REG_SP, UC_X86_REG_AX,
                               UC_X86_REG_BX, UC_X86_REG_CX, UC_X86_REG_DX, UC_X86_REG_BP,
                               UC_X86_REG_SI, UC_X86_REG_EFLAGS)
from struct import pack
from audio_ad import BASE, CS, ad, resources
from tiempos_final import Clock, require, DS


@lru_cache(None)
def effect():
    return ad(resources()[28])


def scene(start=0, phase=4):
    vm = Clock()
    vm.add(14, 105, 1, 0x34)
    vm.write(0x32d2, 1)
    vm.write(0x7730+51*2, 1)
    vm.write(0x7730+94*2, 115)
    vm.write(0x2ed0, start//2)
    cpu = vm.cpu
    # El contador de guion y el del efecto dividen la misma IRQ por dos
    # y por cuatro. start fija cuántas IRQ van del ciclo actual al pedir 28.
    game = cpu.context_save()
    for reg in (UC_X86_REG_AX, UC_X86_REG_BX, UC_X86_REG_CX, UC_X86_REG_DX,
                UC_X86_REG_BP, UC_X86_REG_SI, UC_X86_REG_EFLAGS):
        cpu.reg_write(reg, 0)
    segment = 0x4400
    data = effect()
    cpu.mem_write(segment*16, pack('<I2s', len(data)+6, b'AD')+data)
    cpu.reg_write(UC_X86_REG_SS, 0x3000)
    cpu.reg_write(UC_X86_REG_DS, BASE//16)
    cpu.reg_write(UC_X86_REG_ES, segment)
    cpu.reg_write(UC_X86_REG_DI, 4*28)
    for rel, n in ((0x162, DS//16), (0x168, 28), (0x3a1, 1),
                   (0x3a3, 1), (0x3a5, 2-start%2), (0x172, phase)):
        cpu.mem_write(BASE+rel, pack('<H', n))
    vm.write(0x656c+4*28, 0)
    vm.write(0x656e+4*28, segment)
    irq = 0
    writes, reads, sounds, marks = [], [], [], {}

    def change(c, _, address, size, value, user):
        writes.append((irq, value))

    def play(c, *_):
        sounds.append((3*vm.time, c.reg_read(UC_X86_REG_AX)))

    cpu.hook_add(UC_HOOK_MEM_WRITE, change, begin=DS+0x5b34, end=DS+0x5b34)
    cpu.hook_add(UC_HOOK_CODE, play, begin=0x8148, end=0x8148)
    cpu.mem_write(0x8148, b'\xcb')
    cpu.mem_write(0x40000+8191, b'\x80')

    def driver(first, last):
        cpu.reg_write(UC_X86_REG_CS, CS)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.emu_start(first, last, count=50000)
        require(cpu.reg_read(UC_X86_REG_IP)+16*CS == last, hex(first))

    # 8148 registra las llamadas. Aquí se inicia AD 28 antes de la
    # primera IRQ, según la preparación de audio_ad.trace. No iniciar 115.
    driver(0x12b52, 0x12c2a)
    # Omitir el aviso ajeno al contador tras INC DS:2ED0.
    cpu.hook_add(UC_HOOK_CODE, lambda c, *_: c.reg_write(UC_X86_REG_IP, 0x12d60-16*CS),
                 begin=0x12d5b, end=0x12d5b)
    sound = cpu.context_save()
    cpu.context_restore(game)
    # Se omiten marcha y dibujo, ya medidos por reloj_barco. SC 105
    # conserva sus ocho cesiones, la consulta real de 00CF y las demoras.
    skip = {0x36: 0x5c, 0x5d: 0x74, 0x75: 0x8c, 0x8d: 0xa4, 0xa5: 0xb0,
            0xb1: 0xb6, 0xb7: 0xbc, 0xbd: 0xc2, 0xcb: 0xce, 0xe8: 0x109, 0x10d: 8191}

    def visit(number, pc, _):
        if pc == 0xd3:
            reads.append((3*vm.time, irq, vm.word(0x7730)))
        if pc in (0xd8, 0xe1, 0xe8, 0x10d):
            marks[pc] = 3*vm.time
        if pc in skip:
            vm.jump(skip[pc])

    vm.on_instruction = visit
    vm.run(0x649c, 0x64d7)
    vm.time += 1
    while 0x10d not in marks:
        game = cpu.context_save()
        cpu.context_restore(sound)
        while vm.word(0x2ed0) < 24:
            irq += 1
            require(irq < 4500, 'ciclo de IRQ')
            driver(0x12d47, 0x12d60)
            driver(0x131bc, 0x1320d)
        sound = cpu.context_save()
        cpu.context_restore(game)
        vm.run(0x3e8, 0x423)
        vm.run(0x649c, 0x64d7)
        vm.time += 1
    return writes, reads, sounds, marks


def verify(exe):
    native = tuple(map(int, subprocess.check_output([exe.resolve(), '--vapor'], text=True).split()))
    counts = Counter()
    for phase in range(1, 5):
        edge = 0
        for start in range(48):
            writes, reads, sounds, marks = scene(start, phase)
            require(writes == [(0, 1), (1428+phase, 0)], ('estado de 28', start, phase, writes))
            require(all(irq == t*16-start and active == int(irq < writes[-1][0])
                        for t, irq, active in reads), ('consulta', start, phase))
            require(reads[0][0] == 27 and reads[-1][2] == 0, 'extremos de consulta')
            free = reads[-1][0]
            actual = tuple(marks[k] for k in (0xd8, 0xe1, 0xe8, 0x10d))
            require(actual == (free, free+18, free+81, free+144), actual)
            require(sounds == [(0, 28), (free+18, 115)], sounds)
            counts[actual] += 1
            if free == 90:
                edge = start
        print(f'Fase {phase} · fin en IRQ {1428+phase} · ciclo 30 hasta desfase {edge}, '
              f'ciclo 31 desde {edge+1}')
    require(set(counts) == {(90, 108, 171, 234), (93, 111, 174, 237)}, counts)
    require(any(native == row[1:] for row in counts), ('motor', native))
    print('Casos preparados', dict(counts), '· motor', native)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    verify(parser.parse_args().exe)
