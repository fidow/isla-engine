"""Compara el escalado de celdas con el dibujante VGA de la copia de referencia."""
import re
from struct import pack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_DS,UC_X86_REG_CS,UC_X86_REG_IP,
                              UC_X86_REG_SP,UC_X86_REG_SS)
from analizar import ROOT,unpack
from bloques import require

DS=0x197b0
def renderer():
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x60000)
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    cpu.mem_write(0,code)
    # Omitir el registro del rectángulo sucio. Se mantiene la escritura VGA en memoria.
    cpu.mem_write(0xe4c6,bytes([0xcb]))
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,DS>>4)
    def word(address,value):
        cpu.mem_write(DS+address,pack('<H',value))
    word(0x3b9c,144)
    word(0x6f70,0x4000)
    word(0x6f90,0x5000)
    word(0x6f2a,5760)
    cpu.mem_write(DS+0x7720,bytes(range(16)))
    def draw(raw,scale,flip,x=160,y=72,mask=None):
        cpu.mem_write(0x30000,raw)
        cpu.mem_write(0x40006,bytes(320*144))
        cpu.mem_write(0x50006+5760,mask or bytes(5760))
        word(0x7708,int(mask is not None))
        word(0x555c,0)
        word(0x555e,0x3000)
        word(0x6230,x)
        word(0x64e8,y)
        word(0x4f44,0)
        word(0x4f4c,0)
        word(0x2284,scale)
        word(0x2e90,scale)
        word(0x6f26,int(not flip))
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(0xddfc,0xe2fa,count=3000000)
        require(cpu.reg_read(UC_X86_REG_IP) in (0xe2fa,0xe0d9),hex(cpu.reg_read(UC_X86_REG_IP)))
        return bytes(cpu.mem_read(0x40006,320*144))
    return draw

def measurements():
    draw=renderer()
    # Celda sintética con transparencias y múltiples colores por columna.
    pixels=bytes((((7*x+3*y)%16)<<4)|1 for x in range(10) for y in range(11))
    mask=bytearray(5760)
    for y in range(144):
        for x in range(320):
            if (x+3*y)%7==0:mask[y*40+x//8]|=128>>(x%8)
    for dx,dy in ((-5,-8),(6,3)):
        raw=pack('<HHhhhh',10,11,dx,dy,0,0)+pixels
        for flip in (False,True):
            for plane in (None,bytes(mask)):
                digest=2166136261
                for scale in range(1,256):
                    frame=draw(raw,scale,flip,mask=plane)
                    for match in re.finditer(rb'[^\x00]',frame):
                        digest=((digest^match.start())*16777619)&0xffffffff
                        digest=((digest^frame[match.start()])*16777619)&0xffffffff
                    digest=((digest^scale)*16777619)&0xffffffff
                yield f'{digest:08x}'

def sprites():
    from vestuario import extract
    draw=renderer()
    path=ROOT/'src/salas/DISK_0005/LE/LF_0048/CO_0036'
    data=path.read_bytes()
    palette,cells,_,_=extract(path)
    for flip in (False,True):
        digest=2166136261
        for offset in cells:
            for scale in (40,50,119,160,237,255):
                frame=draw(data[offset:],scale,flip)
                for match in re.finditer(rb'[^\x00]',frame):
                    digest=((digest^match.start())*16777619)&0xffffffff
                    digest=((digest^(palette[frame[match.start()]] or 256))*16777619)&0xffffffff
                digest=((digest^scale)*16777619)&0xffffffff
        yield f'{digest:08x}'

if __name__=='__main__':
    import sys,subprocess
    hashes=list(measurements())+list(sprites())
    print(*hashes)
    if len(sys.argv)>1:
        result=subprocess.check_output([sys.argv[1],'--polea'],text=True).splitlines()
        require(hashes==result,result)
        print('Coinciden 2040 dibujos sintéticos y 120 dibujos del traje 36.')
