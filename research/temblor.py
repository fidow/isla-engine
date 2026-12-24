"""LS 200 de sala 11. Comparar el registro VGA con imágenes nativas completas."""
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE, UC_HOOK_INSN
from unicorn.x86_const import (UC_X86_INS_OUT, UC_X86_REG_CS, UC_X86_REG_ES,
                              UC_X86_REG_SP, UC_X86_REG_IP)
from reloj_isla import Clock
from reloj_mirador import DS, message_clock, require


def original():
    duration = Clock().measure(11, 200, 0x102, 3)
    require(duration == 9, duration)
    cpu, records, run, word, _ = message_clock()
    cpu.mem_write(0x40000, records[11, 'LS_0200'][2][7:])
    cpu.mem_write(DS+0x768b, b'\x13')
    # Los cuatro controladores llaman al mismo manejador al avanzar el reloj.
    for irq, divisor, pc in ((0x11467, 5041, 0x114b1), (0x11bc4, 5041, 0x11c39),
                             (0x1380c, 5041, 0x1389c), (0x129b6, 2521, 0x12d56)):
        require(cpu.mem_read(irq+4, 3) == b'\xb8'+pack('<H', divisor), hex(irq))
        call = b'\x26\xff\x06\xd0\x2e\x90\x0e\xe8'+pack('<h', 0x10dde-pc-10)
        require(cpu.mem_read(pc, 10) == call, hex(pc))
    require(cpu.mem_read(0x12d47, 11) == bytes.fromhex('fe0e a503 7513 c606 a503 02'), 'AdLib /2')

    def command(pc):
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        require(word(0x6f5a) == pc+2, hex(pc))

    # Se omiten la lectura de entrada y el refresco posterior a la salida VGA.
    def skip(start, end):
        cpu.hook_add(UC_HOOK_CODE, lambda c, *_: c.reg_write(UC_X86_REG_IP, end-0x10000),
                     begin=start, end=start)

    skip(0x10e0a, 0x10e0f)
    skip(0x10e3b, 0x10ec5)
    ports = []
    cpu.hook_add(UC_HOOK_INSN, lambda c, p, s, v, u: ports.append((p, v)), None, 1, 0, UC_X86_INS_OUT)

    def pulses(count):
        cpu.reg_write(UC_X86_REG_CS, 0x1000)
        cpu.reg_write(UC_X86_REG_ES, DS >> 4)
        offsets = []
        for tick in range(1, count+1):
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            cpu.emu_start(0x114b1, 0x114bb, count=256)
            require(cpu.reg_read(UC_X86_REG_IP) == 0x14bb, tick)
            if tick % 8:
                require(not ports, (tick, ports))
                continue
            require(len(ports) == 2 and ports[0] == (0x3d4, 13) and ports[1][0] == 0x3d5, ports)
            rows, remainder = divmod(ports[1][1]*4, 320)
            require(not remainder, ports)
            offsets.append(rows)
            ports.clear()
        return offsets

    for start in range(8):
        cpu.mem_write(DS+0x1574, pack('<H', (start-1) & 7))
        cpu.mem_write(DS+0x157f, b'\0')
        command(0x100)
        offsets = pulses(8*duration)
        command(0x105)
        require(pulses(8*8) == [0]*8, 'reposo')
        yield offsets


if __name__ == '__main__':
    source = list(original())
    require(source[0] == [0, 1, 2, 1, 0, 2, 3, 1, 0], source)
    if len(sys.argv) > 1:
        data = subprocess.check_output([sys.argv[1], '--temblor'], text=True)
        measured = [list(map(int, row.split())) for row in data.splitlines()]
        require(measured == source, (measured, source))
        print('72 pantallas coinciden con la secuencia de desplazamientos VGA')
    print('VGA, una escritura cada ocho pulsos, nueve pasos de movimiento por fase', source[0])
