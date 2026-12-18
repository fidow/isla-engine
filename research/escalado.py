"""Compara el escalado de celdas con el dibujante VGA de la copia de referencia."""
import re
from struct import pack
from unicorn import UC_HOOK_CODE, Uc, UC_ARCH_X86, UC_MODE_16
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
    for target in (0xe0d9,0xe1d5):
        cpu.hook_add(UC_HOOK_CODE,lambda cpu,*_:cpu.emu_stop(),begin=target,end=target)
    def word(address,value):
        cpu.mem_write(DS+address,pack('<H',value&65535))
    word(0x3b9c,144)
    word(0x6f70,0x4000)
    word(0x6f90,0x5000)
    word(0x6f2a,5760)
    word(0x6f2c,11520)
    cpu.mem_write(DS+0x7720,bytes(range(16)))
    def draw(raw,scale,flip,x=160,y=72,mask=None,text=None,second=False):
        cpu.mem_write(0x30000,raw)
        cpu.mem_write(0x40006,bytes(320*144))
        cpu.mem_write(0x50006,text or bytes(5760))
        word(0x6f58,int(text is not None))
        # Un plano opaco no seleccionado permite detectar una unión incorrecta.
        if second:cpu.mem_write(0x50006+5760,bytes([255])*5760)
        depth=2 if second else 1
        cpu.mem_write(0x50006+5760*depth,mask or bytes(5760))
        word(0x7708,depth if mask is not None else 0)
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
        require(cpu.reg_read(UC_X86_REG_IP) in (0xe2fa,0xe0d9,0xe1d5),hex(cpu.reg_read(UC_X86_REG_IP)))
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

def edges():
    draw=renderer()
    # La máscara de texto y los planos de profundidad usan mapas distintos.
    planes=[bytearray(5760),bytearray(5760)]
    for y in range(144):
        for x in range(320):
            for plane,hidden in zip(planes,((x+3*y)%7==0,(x+5*y)%11==0)):
                if hidden:plane[y*40+x//8]|=128>>(x%8)
    raw=pack('<HHhhhh',10,11,-5,-8,0,0)+bytes(((((7*x+3*y)%16)<<4)|1)
                                              for x in range(10) for y in range(11))
    for flip in (False,True):
        for depth in (False,True):
            for text in (False,True):
                digest=2166136261
                for x,y in [(-2,72),(0,72),(1,72),(3,72),(5,72),(315,72),(316,72),
                            (318,72),(319,72),(320,72),(321,72),(160,-1),(160,0),(160,2),
                            (160,7),(160,143),(160,144),(160,146),(2,2),(318,142)]:
                    for scale in (1,40,70,119,150,170,198,219,254,255):
                        frame=draw(raw,scale,flip,x,y,bytes(planes[0]) if depth else None,
                                   bytes(planes[1]) if text else None,second=True)
                        for match in re.finditer(rb'[^\x00]',frame):
                            digest=((digest^match.start())*16777619)&0xffffffff
                            digest=((digest^frame[match.start()])*16777619)&0xffffffff
                        digest=((digest^scale)*16777619)&0xffffffff
                yield f'{digest:08x}'

def sprites(edges=False):
    origins=((0,55),(2,55),(317,55),(319,55),(160,-37),(160,96)) if edges else ((160,72),)
    from vestuario import extract
    draw=renderer()
    path=ROOT/'src/salas/DISK_0005/LE/LF_0048/CO_0036'
    data=path.read_bytes()
    palette,cells,_,_=extract(path)
    for flip in (False,True):
        digest=2166136261
        for offset in cells:
            for x,y in origins:
                for scale in (40,50,119,160,237,255):
                    frame=draw(data[offset:],scale,flip,x,y)
                    for match in re.finditer(rb'[^\x00]',frame):
                        digest=((digest^match.start())*16777619)&0xffffffff
                        digest=((digest^(palette[frame[match.start()]] or 256))*16777619)&0xffffffff
                    digest=((digest^scale)*16777619)&0xffffffff
        yield f'{digest:08x}'

if __name__=='__main__':
    import sys,subprocess
    hashes=list(measurements())+list(edges())+list(sprites())+list(sprites(True))
    print(*hashes)
    if len(sys.argv)>1:
        result=subprocess.check_output([sys.argv[1],'--polea'],text=True).splitlines()
        require(hashes==result,result)
        print('Coinciden 2040 dibujos interiores, 1600 recortes y 840 dibujos del traje 36.')
