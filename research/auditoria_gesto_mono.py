"""Compara el traje 6, la mano y el final del rechazo en LF 21."""
import re
import subprocess
import sys
from auditoria_escena_isla import Scene
from marcha_pueblo import disks
from capas_marcha import atlas
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP,UC_X86_REG_BX,UC_X86_REG_SS
from bloques import require

def give(item,fed,side=0,pause=0):
    scripts={n:disks()[21,f'LS_{n:04}'][2][7:] for n in (200,201,202,203,204)}
    scripts[43]=disks()[21,'SC_0043'][2][6:]
    s=Scene(21,scripts)
    s.actor(1,(178+side*72,106),1-side,(8,2),24)
    s.actor(2,(214,106),side,(8,2),24)
    s.cpu.mem_map(0x50000,0x48000)
    s.word(0x5278,0x5200)
    s.cpu.mem_write(s.ds+0x6910,bytes([255])*128)
    for num,seg in [(6,0x7000),(74,0x7400),(1,0x8000)]:
        raw,_=atlas(num)
        require(254 not in raw[8:24],num)
        s.cpu.mem_write(seg*16,raw)
        s.cpu.mem_write(s.ds+0x5200+num*4,pack('<HH',0,seg))
    s.byte(0x3d35,1)
    s.byte(0x3d36,6)
    s.word(0x7730+144*2,fed)
    s.cpu.mem_write(0xe4c6,b'\xcb')
    for offset,value in [(0x3b9c,144),(0x6f70,0x5000),(0x6f90,0x6000),(0x6f2a,5760),(0x7742,11)]:
        s.word(offset,value)
    s.cpu.mem_write(s.ds+0x557a,bytes([255])*32)
    blank=bytes([254])*(320*144)
    cells=[]
    def record(c,*_):
        num=s.read(0x3d34+s.read(0x2e92,1),1)
        offset=s.read(0x555c)
        cells.append((s.read(0x3247,1),atlas(num)[1][offset][0]))
    s.cpu.hook_add(UC_HOOK_CODE,record,begin=0xde47,end=0xde47)
    # Se omite la llamada de interfaz de LS 204, la impresión de rechazo
    # y el cambio de dueño/corte de LS 203. Tras el rechazo continúa
    # el sorteo de LS 200 y se incluyen seis ciclos del giro siguiente.
    def dispatch(cpu,*_):
        slot=s.read(0x6000,1)
        n=s.read(0x60ca+2*slot)
        pc=s.read(0x6f5a)-1
        skip={(204,0x61):0xbc,(202,0x6b):0x8c,(203,0):10,(203,0x4b):0x4c}.get((n,pc))
        if skip:
            s.word(0x6f5a,skip)
            cpu.reg_write(UC_X86_REG_IP,0x652a)
    s.cpu.hook_add(UC_HOOK_CODE,dispatch,begin=0x6526,end=0x6526)
    if fed:s.slot(5,43)
    for n in (1,2):
        s.byte(0x2e92,n)
        for action in (1,3):
            s.cpu.mem_write(0x3f004,pack('<H',4*action+s.read(0x4e24+n,1)))
            s.run(0xd80a,0xd928)
    if not fed:s.slot(3,204,0x5e)
    for i in range(-pause-1,10 if item==317 else 36):
        if i==0:
            s.slot(3,202,0x10)
            s.word(0x6240+34*3,item)
        s.step()
        s.cpu.mem_write(0x50006,blank)
        now=[]
        for n in (2,1):
            s.byte(0x2e92,n)
            s.byte(0x7712+n,1)
            cells.clear()
            s.cpu.reg_write(UC_X86_REG_BX,n)
            s.cpu.reg_write(UC_X86_REG_SS,s.ds>>4)
            s.run(0xb8d1,0xb96f)
            s.cpu.reg_write(UC_X86_REG_SS,0x3000)
            now.append((s.pose(n),s.read(0x7672+n,1),cells[:], bytes(s.cpu.mem_read(0x50006,len(blank)))))
        yield i,now,s.active(),s.rng()

def compare(exe):
    cases=[(item,fed,side,pause) for item in (273,317) for fed in (0,1)
           for side in (0,1) for pause in (0,3,7,18,26)]
    rows=iter(subprocess.check_output([exe],input=''.join(' '.join(map(str,c))+'\n' for c in cases),
                                      text=True).splitlines())
    count=pixels=0
    for case in cases:
        for i,actors,_,_ in give(*case):
            if i<0:continue
            mob,hero=actors
            line=iter(map(int,next(rows).split()))
            poses=next(line),next(line)
            require(poses==(mob[1],hero[1]),(case,i,poses,mob[:3],hero[:3]))
            result=dict(zip(line,line,strict=True))
            data=hero[-1]
            expected={m.start():data[m.start()] for m in re.finditer(rb'[^\xfe]',data)}
            if result!=expected:
                diff=[(p%320,p//320,expected.get(p),result.get(p)) for p in set(expected)|set(result)
                      if expected.get(p)!=result.get(p)]
                raise AssertionError((case,i,mob[:3],hero[:3],len(diff),diff[:5]))
            count+=1
            pixels+=len(result)
    require(next(rows,None) is None,'fin de las entregas')
    print(f'LS 202–204. {len(cases)} variantes, {count} cuadros y {pixels} píxeles de los dos actores.')


if __name__=="__main__":
    compare(sys.argv[1])
