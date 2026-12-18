"""Cronología de LS 201 en el claro de Isla Mono."""
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, message_clock, require


def climb():
    cpu, records, run, word, _ = message_clock()
    script = records[21, 'LS_0201'][2][7:]
    cpu.mem_write(0x40000, script)
    pose = 0

    def load(uc, *_):
        cpu.mem_write(DS+0x7704, pack('<HH', 0, 0x4000))
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(uc, *_):
        nonlocal pose
        pc = word(0x6f5a)-1
        # Registrar las órdenes de traje y pose sin cargar los gráficos.
        if pc in (9, 0x69):
            require(script[pc:pc+5] == bytes([0x13, 2, 1, 74 if pc == 9 else 6, 255]), pc)
            pose = 0
            end = pc+5
        elif script[pc] == 0x11:
            require(script[pc+1] == 2, pc)
            pose = script[pc+2]
            end = pc+3
        else:
            return
        cpu.mem_write(DS+0x6f5a, pack('<H', end))
        uc.reg_write(UC_X86_REG_IP, 0x652a)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(DS+0x6052, bytes(20))
    for addr in (0x6053, 0x60b7):
        cpu.mem_write(DS+addr, bytes([2]))
    for addr, value in ((0x60cc, 201), (0x6006, 6), (0x6008, 0), (0x7756, 6), (0x4dd0, 0)):
        cpu.mem_write(DS+addr, pack('<H', value))
    for cycle in range(40):
        run(0x649c, 0x64d7)
        yield cycle, pose, word(0x2082)
        if not pose:
            return


def compare(exe):
    rows = subprocess.check_output([exe, '--trepa'], text=True).splitlines()
    require(len(rows) == 33, len(rows))
    for expected, line in zip(climb(), rows, strict=True):
        require(expected == tuple(map(int, line.split())), (expected, line))
    print('OK 32 ciclos de LS 201 y vuelta al traje 6')


if __name__ == '__main__':
    compare(sys.argv[1])
