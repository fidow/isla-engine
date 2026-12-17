"""Comprobación aislada de dos rutinas de la edición DOS. No se inicia el juego."""
import sys
from struct import pack, unpack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_AX, UC_X86_REG_BP, UC_X86_REG_DS,
                              UC_X86_REG_SP, UC_X86_REG_SS, UC_X86_REG_IP)
from dispatch import inspect
from pathlib import Path

handlers, image = inspect()
assert handlers[0x27] == 0x91EE and handlers[0x16] == 0x7FDC
cpu = Uc(UC_ARCH_X86, UC_MODE_16)
cpu.mem_map(0, 0x50000)
cpu.mem_write(0, image)
cpu.reg_write(UC_X86_REG_DS, 0x197B)
cpu.reg_write(UC_X86_REG_SS, 0x3000)

# CreateString, después de reservar los bytes y escribir la cabecera de seis bytes.
# [bp-4] es el puntero al primer byte de datos y [bp-12] la longitud.
cpu.reg_write(UC_X86_REG_BP, 0x800)
cpu.mem_write(0x307FC, pack('<HH', 6, 0x4000))
cpu.mem_write(0x307F4, pack('<H', 200))
cpu.mem_write(0x40000, b'X'*207)
cpu.emu_start(0x9380, 0x939D, count=2000)
assert cpu.reg_read(UC_X86_REG_IP) == 0x939D
assert cpu.mem_read(0x40000,207) == b'X'*6 + bytes(200) + b'X'
assert image[0x92C9:0x92CD] == bytes.fromhex('26 88 47 06')
assert image[0x92FA:0x9302] == bytes.fromhex('83 c3 06 03 d8 26 8a 07')

folder = next((Path(__file__).resolve().parents[1]/'src/salas').rglob('LF_0088'))
def script(n):
    return (folder/f'SC_{n:04}.sc').read_text('latin1')
assert 'CreateString(29,200)' in script(87)
assert script(87).count('SetStringChar(29,') == 2
assert 'Var[100] = (1 * 3)' in script(87) and 'Var[100] = (17 * 3)' in script(87)
assert script(87).count('Local[0] > 16') == 2 and script(87).count('Var[100] += 3') == 2
assert 'Local[0] * 3' in script(84) and 'Local[4] > 3' in script(84)
assert 'Var[240] >= 17' in script(78)
assert '33 - 17' in script(80) and 'getRandomNr(Var[105])> + 17' in script(80)
table = cpu.mem_read(0x40006,200)
for first in (1,17):
    for i in range(16):
        table[3*(first+i)] = i+1
assert table[99:102] == bytes(3)
assert not any(answer in table[99:102] for answer in range(1,17))

# Ejecutar solo la siembra y el sorteo con un retorno lejano a una dirección centinela.
def call(offset, limit=0):
    cpu.reg_write(UC_X86_REG_SP,0xF000)
    cpu.mem_write(0x3F000,pack('<HHH',0x600,0,limit))
    cpu.emu_start(offset,0x600,count=1000)
    assert cpu.reg_read(UC_X86_REG_IP) == 0x600
    return cpu.reg_read(UC_X86_REG_AX)

def state():
    return tuple(unpack('<I',cpu.mem_read(0x197B0+addr,4))[0] for addr in (0x544C,0x5564))

def clock(word,steps):
    for _ in range(steps):
        tap = ((word >> 29) ^ (word >> 30)) & 1
        word = ((word << 1) | tap) & 0xFFFFFFFF
    return word

call(0xE4A)
a,b = state()
assert (a,b) == (0xA943DE35,0x37A9ED27)
draws = []
results = []
for i in range(512):
    limit = 16 if i<32 else i%37
    a,b = clock(a,8),clock(b,13)
    expected = (((a+b)&65535)*(limit+1)) >> 16
    value = call(0xE64,limit)
    assert (value,state()) == (expected,(a,b))
    results.append((value,a,b))
    if i<6:draws.append(value+17)
if len(sys.argv)>1:
    actual = [tuple(map(int,line.split())) for line in Path(sys.argv[1]).read_text('ascii').splitlines()]
    assert len(actual)==len(results)
    for i,(real,expected) in enumerate(zip(actual,results)):
        assert real==expected,(i,real,expected)
    print('Coinciden los 512 resultados y los dos registros de C++.')
assert draws == [19,30,33,17,26,28]
print('512 sorteos verificados. Ataques desde la semilla inicial:',draws)
print('Casillas 99 a 101:',list(table[99:102]),' Ninguna réplica ganadora.')
