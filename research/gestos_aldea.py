"""Gestos de los habitantes del poblado, LS 215."""
import subprocess
import sys
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from bloques import require
from reloj_mirador import DS, message_clock


def trace(cycles):
    cpu, records, run, word, _ = message_clock()

    def write(addr, value):
        cpu.mem_write(DS+addr, pack('<H', value))

    def load(uc, *_):
        write(0x7704, 0)
        write(0x7706, 0x4000)
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    run(0xe4a, 0xe62)
    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.mem_write(DS+0x6052, bytes(20))
    cpu.mem_write(0x40000, records[25, 'LS_0215'][2][7:])
    for addr in (0x6053, 0x60b7):
        cpu.mem_write(DS+addr, b'\x02')
    write(0x60cc, 215)
    write(0x6006, 0)
    write(0x6008, 0)
    write(0x7756, 6)
    for cycle in range(cycles):
        if cycle:
            write(0x2ed0, 24)
            run(0x3e8, 0x423)
        run(0x649c, 0x64d7)
        state = tuple(int.from_bytes(cpu.mem_read(DS+a, 4), 'little') for a in (0x544c, 0x5564))
        require(word(0x6006) == 0x5a, ('LS 215', cycle))
        yield cycle, word(0x6262), word(0x6266), word(0x606a), *state


def compare(exe):
    data = subprocess.check_output([exe, '--gestos-aldea'], text=True)
    observed = [tuple(map(int, row.split())) for row in data.splitlines()]
    require(len(observed) == 1200, len(observed))
    for expected, result in zip(trace(1200), observed, strict=True):
        require(expected == result, (expected, result))
    print('OK 1200 ciclos de LS 215, actor, pose, espera y ambos registros de azar')


if __name__ == '__main__':
    compare(sys.argv[1])
