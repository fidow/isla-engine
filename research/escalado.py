"""Compara el escalado de celdas con el dibujante VGA de la copia de referencia."""
import re
from struct import pack
from unicorn import UC_HOOK_CODE, Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_DS,UC_X86_REG_CS,UC_X86_REG_IP,
                              UC_X86_REG_SP,UC_X86_REG_SS)
from analizar import ROOT,unpack
from bloques import require

DS=0x197b0

def check_background(cpu,word,run,lights):
    # Comprobar la escritura de una franja VGA de ocho columnas (4891).
    # Las tres filas incluyen un byte de máscara vacío, uno mixto y uno lleno.
    word(0x227e,3)
    word(0x5104,0)
    word(0x5106,0x3600)
    word(0x2002,0)
    word(0x2004,0x4000)
    word(0x4f50,0)
    word(0x4f52,0x3700)
    for text in (False,True):
        word(0x6f58,int(text))
        cpu.mem_write(0x40000,bytes([99])*65536)
        expected=bytearray([99])*65536
        for y,mask in enumerate((0,0x96,255)):
            cpu.mem_write(0x37000+40*y,bytes([mask]))
            row=bytes(range(1+y*8,9+y*8))
            cpu.mem_write(0x36000+320*y,row)
            for x,color in enumerate(row):
                if not text or not (mask & (128>>x)):
                    expected[320*y+x]=color if lights&2 else 0
        if text and not lights&2:
            # 1438A suma DX entero con el resto de la máscara en DH.
            # Registrar la anomalía de la fila 96h solo en la sonda de DOS.
            for x,dest in zip((1,2,4,7),(0x2d41,0x8542,0x9544,0xd547)):
                expected[320+x]=99
                expected[dest]=0
        stop=(0x48ab if text else 0x48a4) if lights&2 else (0x48bf if text else 0x48b8)
        run(0x4891,stop)
        require(cpu.mem_read(0x40000,65536)==expected,('fondo',lights,text))

def renderer(lights=None, costume=None, overrides=None):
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
    if lights is not None:
        # Ejecutar la orden 70 con sus tres operandos y preparar la paleta del actor 1.
        def run(start,stop):
            cpu.reg_write(UC_X86_REG_CS,0)
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            cpu.emu_start(start,stop,count=5000)
            require(cpu.reg_read(UC_X86_REG_IP)==stop,hex(start))
        word(0x729b,0x70)
        word(0x6f5a,0)
        word(0x6f5c,0x3900)
        cpu.mem_write(0x39000,bytes([lights,0,0]))
        run(0x8b34,0x8b7d)
        require(cpu.mem_read(DS+0x7742,2)==pack('<H',lights),'luces')
        check_background(cpu,word,run,lights)
        word(0x2e92,1)
        word(0x3d35,36)
        word(0x5278,0x5200)
        word(0x5200+36*4,0)
        word(0x5202+36*4,0x3800)
        cpu.mem_write(0x38000,costume)
        cpu.mem_write(DS+0x557a,overrides)
        run(0xbcae,0xbd0a)
        expected=bytes(c if c!=255 else costume[8+i] for i,c in enumerate(overrides))
        require(cpu.mem_read(DS+0x7720,16)==expected,('paleta',lights))
    empty=bytes([254 if lights is not None else 0])*(320*144)
    def draw(raw,scale,flip,x=160,y=72,mask=None,text=None,second=False,offset=(0,0)):
        cpu.mem_write(0x30000,raw)
        cpu.mem_write(0x40006,empty)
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
        word(0x4f44,offset[0])
        word(0x4f4c,offset[1])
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

def lighting():
    from vestuario import extract
    path=ROOT/'src/salas/DISK_0005/LE/LF_0048/CO_0036'
    data=path.read_bytes()
    palette,cells,_,_=extract(path)
    require(254 not in palette,'el marcador del fondo debe quedar libre')
    for custom in (False,True):
        overrides=bytearray([255])*16
        if custom:overrides[1],overrides[12]=12,1
        for lights in range(16):
            draw=renderer(lights,data,bytes(overrides))
            digest=2166136261
            for offset in cells:
                for flip in (False,True):
                    for scale in (119,255):
                        frame=draw(data[offset:],scale,flip)
                        for match in re.finditer(rb'[^\xfe]',frame):
                            digest=((digest^match.start())*16777619)&0xffffffff
                            digest=((digest^(frame[match.start()] or 256))*16777619)&0xffffffff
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
    hashes=list(measurements())+list(edges())+list(lighting())+list(sprites())+list(sprites(True))
    print(*hashes)
    if len(sys.argv)>1:
        result=subprocess.check_output([sys.argv[1],'--polea'],text=True).splitlines()
        require(hashes==result,result)
        print('Coinciden 2040 dibujos interiores, 1600 recortes, 1280 pruebas de luz y 840 dibujos del traje 36.')
