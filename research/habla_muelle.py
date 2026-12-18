"""Intercala las acciones de hablar y callar con la marcha en la sala 83."""
import sys
from struct import pack
from unicorn.x86_const import UC_X86_REG_SP
from capas_marcha import costume,walk,compare,samples
def speech(o,n,face,start,stop):
    paint=costume(o,n,face)
    c=o.cpu
    def action(pose):
        c.mem_write(o.DS+0x2e92,b'\x01')
        c.reg_write(UC_X86_REG_SP,0xf000)
        d=c.mem_read(o.DS+0x4e25,1)[0]
        c.mem_write(0x3f004,pack('<H',pose*4+d))
        c.mem_write(0x3f000,pack('<HH',0xfffe,0))
        o.run(0xd80a,0xfffe)
    if start==0:action(4)
    t=0
    def frame():
        nonlocal t
        t+=1
        if t==start:action(4)
        if t==stop:action(5)
        return paint()
    return frame

def reference(row):
    x,y,tx,ty,face,direct,number,start,stop=row
    frames=walk(x,tx,face,y,ty,direct,lambda o:speech(o,number,face,start,stop))
    return [(frame[:3],frame[5][1]) for frame in frames]

def trials():
    for row in samples():
        for start,stop in [(0,99),(1,99),(2,99),(3,5),(0,3)]:
            yield (*row,start,stop)

if __name__=='__main__':compare(sys.argv[1],'--habla-muelle',trials,reference)
