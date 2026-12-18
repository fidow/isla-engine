"""LS 206 de la casa de Meathook junto con SC 60 o LS 202."""
import subprocess
import sys
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from bloques import require
from reloj_mirador import DS, message_clock


def trace(menu):
    cpu, records, run, word, _ = message_clock()

    def write(addr, value):
        cpu.mem_write(DS+addr, pack('<H', value))

    def load(machine, address, size, data):
        slot = machine.mem_read(DS+0x6000, 1)[0]
        write(0x7704, 0)
        write(0x7706, 0x4000 + 0x200*slot)
        machine.reg_write(UC_X86_REG_IP, 0x65a6)

    run(0xe4a, 0xe62)
    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.mem_write(DS+0x6052, bytes(20))
    for slot, number, start in ((1, 206, 0), (2, 60 if menu else 202, menu)):
        code = records[37, 'SC_0060'][2][6:] if number == 60 else records[37, f'LS_{number:04}'][2][7:]
        cpu.mem_write(0x40000+8192*slot, code)
        cpu.mem_write(DS+0x6052+slot, b'\x02')
        cpu.mem_write(DS+0x60b6+slot, b'\x02')
        write(0x60ca+2*slot, number)
        write(0x6002+4*slot, start)
        write(0x6004+4*slot, 0)
        cpu.mem_write(DS+0x6066+4*slot, bytes(4))
    write(0x7730+193*2, 0)
    write(0x7756, 6)
    for cycle in range(120):
        if cycle:
            write(0x2ed0, 24)
            run(0x3e8, 0x423)
        run(0x649c, 0x64d7)
        state = tuple(int.from_bytes(cpu.mem_read(DS+a, 4), 'little') for a in (0x544c, 0x5564))
        # Local[0] de LS 206 ya incluye la base 491.
        image, pc = word(0x6240+34), word(0x600a)
        require(word(0x6006) == 0x1d and 491 <= image <= 493, (cycle, image))
        if menu:
            require(pc == menu+5, (cycle, menu, pc))
            bird = 0
        else:
            require(pc in (0x17, 0x1f, 0x20, 0x21), (cycle, pc))
            bird = 490 if pc == 0x17 else 486
        yield image, bird, *state


def compare(program):
    data = subprocess.check_output([program, '--reloj-meathook'], text=True)
    rows = [tuple(map(int, line.split())) for line in data.splitlines()]
    require(len(rows) == 240, len(rows))
    for menu in (0, 0x06ca, 0x0a09, 0x0e73, 0x0fa1, 0x10f8, 0x123a):
        samples = rows[120:] if menu else rows[:120]
        for cycle, (expected, observed) in enumerate(zip(trace(menu), samples, strict=True)):
            require(expected == observed, (menu, cycle, expected, observed))
    print('OK 840 ciclos de LS 206 junto con LS 202 o los seis menús de SC 60')


if __name__ == '__main__':
    compare(sys.argv[1])
