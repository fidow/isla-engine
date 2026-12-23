"""Ejecuta la marcha, LS 202 del muelle y la entrada de la calle alta junto a las rutas de C++."""
from functools import lru_cache
import json
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_SP
from bloques import index_disks, require
from marcha import ROOT, prepare, begin_order
from profundidad import table
from pasos import Original
from marcha_sala import routes
from capas_marcha import prepare_costume

@lru_cache(None)
def floor(room):
    scene = json.loads((ROOT / f'game/rooms/{room:04d}.json').read_bytes())
    return scene, [table(Original(), row) if row[1] != row[3] else None for row in scene['scaling']]

@lru_cache(None)
def disks():
    return index_disks(ROOT / 'MONKEY')

def machine(room,x,y,zone,face):
    scene,scales=floor(room)
    vm=prepare(x,y,face,room,zone)
    prepare_costume(vm,1,face)
    c,ds=vm.cpu,vm.DS

    def w(offset,value):
        c.mem_write(ds+offset,pack('<H',value))

    def load(cpu,addr,size,user):
        w(0x7704,0)
        w(0x7706,0x4000)
        cpu.reg_write(UC_X86_REG_IP,0x65a6)
    c.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    c.mem_write(ds+0x3123,bytes([zone]))
    for i,scale in enumerate(scales):
        if scale:
            segment=0x4300+i*0x10
            c.mem_write(segment*16+6,scale)
            c.mem_write(ds+0x6fb2+i*4,pack('<HH',0,segment))
    w(0x38c4,scene['areas'][zone]['scale'])
    w(0x7732,1) # VAR_EGO
    c.mem_write(ds+0x6052,bytes(20))
    c.mem_write(ds+0x44e3,b'\0')
    def dispatch():
        c.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(0x649c,0x64d7,limit=50000)
    if room==33:
        require(disks()[33,'EN'][2][6+0x56:6+0x59]==bytes.fromhex('2acaff'),'EN 33')
        c.mem_write(0x40000,disks()[33,'LS_0202'][2][7:])
        c.mem_write(ds+0x6053,b'\x02')
        c.mem_write(ds+0x60b7,b'\x02')
        w(0x60cc,202)
        w(0x6006,0)
        w(0x6008,0)
        dispatch()
        require(vm.read(0x6004)==1,'cesión LS 202')
    if room==34:
        c.mem_write(0x40000,disks()[34,'EN'][2][6:])
        c.mem_write(ds+0x6f5a,pack('<HH',0x27,0x4000))
        c.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(0x64fe,0x652a,limit=50000)
        require((vm.read(0x4fc0),vm.read(0x4ffc))==(16,8),'EN 34')
    return vm,dispatch

def frames(room,x,y,zone,face,tx,ty,speed=None):
    vm,dispatch=machine(room,x,y,zone,face)
    c,ds=vm.cpu,vm.DS
    if speed:
        for at,v in zip((0x4fc0,0x4ffc),speed):
            c.mem_write(ds+at+2,pack('<H',v))
    begin_order(vm,tx,ty)
    result=[]
    for i in range(512):
        if room==33 and not speed:dispatch()
        c.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(0xb81c,0xb83d,limit=50000)
        def byte(off):return c.mem_read(ds+off,1)[0]
        result.append((vm.read(0x3d1a),vm.read(0x3d8e),byte(0x4e25),byte(0x4f55),
                       int(bool(byte(0x4dcf))),vm.read(0x4fc0),vm.read(0x4ffc)))
        if not result[-1][4]:return result
    raise AssertionError((room,x,y,tx,ty))

def paths():
    for path in routes():
        yield 33,*path
    yield 33,346,133,8,1,9,76
    yield 33,715,132,9,1,1020,113
    yield 33,1020,113,12,0,715,132
    origins=[(83,47,0),(103,54,1),(119,64,2),(142,78,3),(229,98,4),(413,110,5),
             (463,79,6),(497,113,7),(601,89,8),(767,130,9),(544,101,10),(671,120,11),
             (160,96,12),(123,90,13)]
    for x,y,zone in origins:
        for tx,ty,_ in origins:
            if (x,y)!=(tx,ty):yield 34,x,y,zone,2,tx,ty
    yield 34,229,98,4,1,397,108
    yield 34,233,98,4,1,397,108

def compare(exe):
    cases=list(paths())
    data=''.join(' '.join(map(str,row))+'\n' for row in cases)
    rows=subprocess.check_output([exe],input=data,text=True).splitlines()
    results={}
    failures=[]
    for case,row in zip(cases,rows,strict=True):
        expected=frames(*case)
        it=iter(map(int,row.split()))
        actual=list(zip(*([it]*7),strict=True))
        if actual!=expected:
            n=next((i for i,(a,b) in enumerate(zip(expected,actual)) if a!=b),min(len(expected),len(actual)))
            failures.append((case,n,expected[n:n+1],actual[n:n+1],len(expected),len(actual)))
        group=results.setdefault(case[0],[0,0])
        group[0]+=1
        group[1]+=len(expected)
        if case[1:3] in ((9,76),(346,133),(229,98),(413,110)) and case[-2:] in ((346,133),(9,76),(397,108),(229,98)):
            print(case,len(expected),'ciclos')
    print('Sala y [rutas, ciclos]',results,'desajustes',len(failures))
    require(not failures,failures[:8])

if __name__=='__main__':
    compare(sys.argv[1])
