"""Enfrenta el historial C++ a SC 2 y al arranque explícito de SC 13 en DOS."""
from itertools import permutations
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, message_clock
from bloques import require

cpu, records, run, word, _ = message_clock()
cpu.mem_write(0x40000, records[10, 'SC_0002'][2][6:])
cpu.mem_write(0x41000, records[10, 'SC_0013'][2][6:])
cpu.mem_write(DS+0x6052, bytes(20))
run(0xe4a, 0xe62)


def write(addr, value):
    cpu.mem_write(DS+addr, pack('<H', value))


def load(c, addr, size, data):
    # La ranura 1 contiene el guion precargado, sin acceso al disco.
    write(0x7704, 0)
    write(0x7706, 0x4100)
    c.reg_write(UC_X86_REG_IP, 0x65a6)


cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
write(0x7756, 6)
for n in (102, 103, 104):
    write(0x7730+2*n, 0)


single = False


def boundary(c, addr, size, data):
    if single:
        c.emu_stop()


# El planificador también pasa por 652A. Detener solo el despacho aislado.
cpu.hook_add(UC_HOOK_CODE, boundary, begin=0x652a, end=0x652a)


def submit(a, b):
    global single
    single = True
    # Ranura 0 para el inicio de SC 2. Parar al decidir SC 3 o continuar.
    cpu.mem_write(DS+0x6000, b'\0')
    write(0x6240, 8)
    write(0x6242, a)
    write(0x6244, b)
    cpu.mem_write(DS+0x6f5a, pack('<HH', 0, 0x4000))
    for _ in range(12):
        run(0x64fe, 0x652a)
        pc = word(0x6f5a)
        if pc in (0x22, 0x3a):
            single = False
            return int(pc == 0x22)
    raise AssertionError((a, b, pc))


def state(rejected):
    values = [word(0x7730+2*n) for n in (102, 103, 104)]
    seeds = [int.from_bytes(cpu.mem_read(DS+a, 4), 'little') for a in (0x544c, 0x5564)]
    return (*values, rejected, *seeds)


def exercise():
    for a, b in permutations((333, 410, 497, 630, 683, 889, 890), 2):
        yield 'o 0 0'
        for _ in range(5):
            yield f'o {a} {b}'
            a, b = b, a
    for _ in range(5):
        yield 'o 0 0'
    yield 'o 333 497'
    yield 'o 497 333'
    for _ in range(22):
        yield 't'
    yield 's'
    for i in range(32):
        for _ in range(10):
            yield 't'
        yield 'o 333 497'
        yield 'o 497 333'
        yield 't'


ops = list(exercise())
output = subprocess.check_output([sys.argv[1], '--trace'], input='\n'.join(ops)+'\n', text=True)
cycles = resets = 0
for i, (op, line) in enumerate(zip(ops, output.splitlines(), strict=True)):
    rejected = 0
    if op == 's':
        cpu.mem_write(DS+0x6053, b'\x02')
        cpu.mem_write(DS+0x60b7, b'\x02')
        write(0x60cc, 13)
        cpu.mem_write(DS+0x6006, bytes(4))
        run(0x649c, 0x64d7)
        require(word(0x606a) == 60 and word(0x6006) == 4, 'inicio de SC 13')
    elif op == 't':
        before = state(0)
        write(0x2ed0, 24)
        run(0x3e8, 0x423)
        run(0x649c, 0x64d7)
        cycles += 1
        if before[4:] != state(0)[4:]:
            resets += 1
            require(before[0] and not state(0)[0] and word(0x606a) == 60, 'reinicio')
            require(word(0x6262) <= 10, 'sorteo local')
    else:
        rejected = submit(*map(int, op.split()[1:]))
    actual = tuple(map(int, line.split()))
    require(actual == state(rejected), (i, op, actual, state(rejected)))
require(resets == 32, resets)
print(len(ops), 'estados idénticos,', cycles, 'ciclos y', resets, 'reinicios explícitos')
