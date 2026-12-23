"""Transiciones 5C 03. Despacho, escritura de VGA y lecturas del reloj."""
from collections import Counter
import re
from struct import pack
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_SP
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_READ
from bloques import index_disks, require, root
from pasos import Original


def selectors():
    records=index_disks(root/'MONKEY')
    totals=Counter()
    for path in (root/'src/salas').rglob('*.sc'):
        code=path.read_text('latin1')
        for pc,n in re.findall(r'([A-F0-9]+): oldRoomEffect-set\((-?\d+)\);',code):
            room=int(next(p.name[3:] for p in path.parents if p.name.startswith('LF_')))
            offset=int(pc,16)+(7 if path.stem.startswith('LS_') else 0 if path.stem.startswith('OC_') else 6)
            value=int(n)&65535
            raw=records[room,path.stem][2]
            require(raw[offset:offset+4]==pack('<BBH',0x5c,3,value),(room,path.stem,pc))
            totals[value]+=1
    require(totals=={0x8181:30,0x8180:9,0x0101:2},totals)
    print('5C 03', {f'{n:04X}':v for n,v in totals.items()})


def capture(style,height,source=None):
    vm=Original()
    cpu,ds=vm.cpu,vm.DS
    cpu.mem_map(0x50000,0x10000)
    cpu.mem_map(0xa0000,0x10000)
    def w(off,a):
        cpu.mem_write(ds+off,pack('<H',a))
    # Escribir el índice 1 sobre 0 para observar la cobertura en A000.
    for off,a in ((0x768b,19),(0x3b98,0),(0x3b9c,height),(0x3b9e,320*height),
                  (0x6f6e,0),(0x6f70,0x5000),(0x5966,0x4604),(0x5968,0xf55),(0x2ed0,0)):
        w(off,a)
    cpu.mem_write(ds+0x3ba1,b'\0')
    cpu.mem_write(ds+0x3ba3,bytes(80))
    cpu.mem_write(ds+0x44e3,b'\0')
    cpu.mem_write(0x50006,bytes([1])*64000 if source is None else source)
    def setup():
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.mem_write(0x3f000,pack('<HHH',0x7000,0,0))
    setup()
    vm.run(0xe4a,0x7000)
    setup()
    captures=[]
    timers=[]
    def snap(cpu,addr,size,user):
        # Emular el avance de los pulsos solo en la espera activa.
        captures.append(cpu.mem_read(0xa0000,64000))
    def timer(cpu,kind,addr,size,value,user):
        timers.append(addr)
        if style==1:
            w(0x2ed0,len(timers))
    pc=0xe870 if style==1 else 0xec06
    if source is None:
        cpu.hook_add(UC_HOOK_CODE,snap,begin=pc,end=pc)
    cpu.hook_add(UC_HOOK_MEM_READ,timer,begin=ds+0x2ed0,end=ds+0x2ed1)
    vm.run(0xe74e if style==1 else 0xeafe,0x7000 if style==1 else 0xec71,limit=900000)
    if source is not None:
        require(style==128 and not timers,(style,len(timers)))
        return bytes(cpu.mem_read(0xa0000,320*height))
    require(len(timers)==(13*4 if style==1 else 0),(style,len(timers)))
    require(len(captures)==(13 if style==1 else 50),(style,len(captures)))
    require(sum(captures[-1])==320*height,(style,height))
    print(f'{style:02X}',height,'líneas',len(captures),'pasadas',len(timers),'lecturas de 2ED0')
    return captures


def compare(exe):
    selectors()
    actual=iter(subprocess.check_output([exe]).splitlines())
    for height in (144,200):
        frames=capture(1,height)
        for t in range(6):
            expected=frames[min(8*t//3,12)]
            for opening in (0,1):
                require(next(actual)==bytes(p+48 for p in expected),(height,t,opening))
        for i,expected in enumerate(capture(128,height)):
            require(next(actual)==bytes(p+48 for p in expected),(height,i))
    require(next(actual,None) is None,'líneas extra')
    print('124 máscaras coincidentes de 320 × 200')


if __name__=='__main__':
    compare(sys.argv[1])
