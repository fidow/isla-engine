"""Mide los dos trayectos del traje 36 con el código DOS. Solo investigación."""
from struct import iter_unpack, pack, unpack_from
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_IP,
                              UC_X86_REG_SP, UC_X86_REG_SS)
from analizar import ROOT, unpack
from bloques import children, index_disks, read_block, require, transform

DS=0x197b0
BASE=0x40000

def crossing(reverse):
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    script=index_disks(ROOT/'MONKEY')[48,'LS_0203'][2][7:]
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,code)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    def word(offset,value):
        cpu.mem_write(DS+offset,pack('<H',value))
    def read(offset,n=2):
        return int.from_bytes(cpu.mem_read(DS+offset,n),'little')
    def run(start,stop,expected=None):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=50000)
        actual=cpu.reg_read(UC_X86_REG_IP)
        require(actual==(expected or stop),(hex(start),hex(actual)))
    def load(cpu,addr,size,user):
        word(0x7704,0)
        word(0x7706,BASE>>4)
        cpu.reg_write(UC_X86_REG_IP,0x65a6)
    cpu.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    disk=(ROOT/'MONKEY/DISK05.LEC').read_bytes().translate(transform)
    _,fo=read_block(disk,6)
    _,lf=read_block(disk,dict(iter_unpack('<BI',fo[7:]))[48])
    _,ro=read_block(lf,8)
    blocks={tag:data for _,tag,data in children(ro,6)}
    cpu.mem_write(0x42000,blocks[b'BX'][6:])
    word(0x2fce,0x5100)
    word(0x5100,0)
    word(0x5102,0x4200)
    word(0x4f78,48)
    word(0x5be8,48)
    # Tabla SA. Entrar justo después de la reserva de memoria de DD3A.
    a,low,b,high=unpack_from('<4H',blocks[b'SA'],6)
    from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_AX, UC_X86_REG_DX
    cpu.reg_write(UC_X86_REG_BP,0xe000)
    cpu.reg_write(UC_X86_REG_AX,6)
    cpu.reg_write(UC_X86_REG_DX,0x4400)
    cpu.mem_write(0x3e008,pack('<4H',low,a,high,b))
    run(0xdd57,0xdda1)
    word(0x6fb4,0x4400)
    word(0x7732,1)
    # Locales de las ramas de LS 203 y banderas del cable.
    coords=(153,43,248,21) if reverse else (248,21,153,43)
    for i,v in enumerate(coords):word(0x6264+i*2,v)
    for i in range(10,16):cpu.mem_write(0x42000+1+i*20+17,bytes([6 if reverse else 5]))
    word(0x6270,250 if reverse else 251)
    # No cargar imágenes del traje. Saltar la llamada de sonido en 00D7.
    cpu.mem_write(0xd80a,bytes([0xcb]))
    cpu.mem_write(BASE,script)
    cpu.mem_write(DS+0x6052,bytes(20))
    cpu.mem_write(DS+0x6053,bytes([2]))
    cpu.mem_write(DS+0x60b7,bytes([2]))
    word(0x60cc,203)
    word(0x6006,0xc2)
    word(0x6008,0)
    cpu.mem_write(DS+0x606a,bytes(4))
    def reached(cpu,addr,size,user):
        if read(0x6f5a) in (0xd7,0xe4):cpu.emu_stop()
    cpu.hook_add(UC_HOOK_CODE,reached,begin=0x64fe,end=0x64fe)
    run(0x649c,0x64d7,0x64fe)
    require(read(0x6f5a)==0xd7 and (read(0x4fc2),read(0x4ffe))==(16,4),'velocidad')
    word(0x6006,0xd9)
    cpu.mem_write(DS+0x6053,bytes([2]))
    cpu.mem_write(DS+0x60b7,bytes([2]))
    run(0x649c,0x64d7)
    samples=[]
    for cycle in range(100):
        require(read(0x6006)==0xe0,'WaitForActor')
        run(0xb81c,0xb83d)
        x,y,zone=read(0x3d1c),read(0x3d90),read(0x4f55,1)
        scale=read(0x38c4)
        if scale==32768:scale=cpu.mem_read(0x44006+y,1)[0]
        samples.append((x,y,zone,scale))
        done=not read(0x4dcf,1)
        run(0x649c,0x64d7,0x64fe if done else None)
        if done:
            require(read(0x6f5a)==0xe4 and (x,y)==coords[2:],'fin del cruce')
            return samples
    raise AssertionError('No se llegó al extremo')

if __name__=='__main__':
    import re
    test=(ROOT/'tests/pueblo.cpp').read_text('utf8')
    data=test.split('// research/cable.py,')[1].split('};')[0]
    expected=[tuple(map(int,row)) for row in re.findall(r'\{(\d+),(\d+),(\d+),(\d+)\}',data)]
    require(len(expected)==75,'muestras del ensayo nativo')
    for reverse in (False,True):
        rows=crossing(reverse)
        require(rows==(expected[35:] if reverse else expected[:35]),'diferencia en el trayecto')
        print('Vuelta' if reverse else 'Ida',len(rows),rows[-1])
