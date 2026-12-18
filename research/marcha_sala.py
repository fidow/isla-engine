"""Contrasta recorridos completos entre áreas con distinta escala."""
import json
from struct import pack
import subprocess
import sys
from marcha import Original, ROOT, require, walk
from profundidad import table
from capas_marcha import costume


def cases(room):
    scales = [table(Original(), row) if row[1]!=row[3] else None for row in room['scaling']]
    starts = [(15,76,0),(22,80,1),(24,87,2),(36,95,3),(45,103,4),(45,118,5),
              (100,128,6),(268,132,7),(346,133,8),(715,132,9),(800,126,10),
              (850,118,11),(990,113,12)]
    for x,y,zone in starts+[(9,76,0),(566,132,8)]:
        targets = [(tx,ty) for tx,ty,_ in starts if (tx,ty)!=(x,y)]
        if x==9:
            targets = [(346,133),(307,133)]
        if x==566:
            targets = [(782,130)]
        for tx,ty in targets:
            face = 2
            def setup(vm):
                costume(vm,1,face)
                cpu = vm.cpu
                cpu.mem_write(vm.DS+0x3123,bytes([zone]))
                for i,scale in enumerate(scales):
                    if scale:
                        segment = 0x4300+i*0x10
                        cpu.mem_write(segment*16+6,scale)
                        cpu.mem_write(vm.DS+0x6fb2+i*4,pack('<HH',0,segment))
                cpu.mem_write(vm.DS+0x38c4,pack('<H',room['areas'][zone]['scale']))
            frames = walk(x,tx,face,y,ty,setup=setup,room=33,zone=zone)
            if x in (9,566):
                print((x,y),'a',(tx,ty),len(frames),'ciclos, llegada',frames[-1][:2])
            yield (x,y,zone,face,tx,ty),[(a,b,f,int(bool(m))) for a,b,f,_,m in frames]


def compare(exe):
    room = json.loads((ROOT/'game/rooms/0033.json').read_bytes())
    rows = [[len(room['areas']),len(room['scaling'])],*room['scaling']]
    for area,routes in zip(room['areas'],room['routes'],strict=True):
        rows.append([area['scale'],area['flags'],len(routes)])
        rows.extend(area['corners'])
        rows.extend(routes)
    expected = list(cases(room))
    rows.extend(key for key,_ in expected)
    data = ''.join(' '.join(map(str,row))+'\n' for row in rows)
    out = subprocess.check_output([exe],input=data,text=True)
    errors = []
    for (key,frames),line in zip(expected,out.splitlines(),strict=True):
        values = iter(map(int,line.split()))
        actual = list(zip(*[values]*4,strict=True))
        if frames!=actual:
            n = next(i for i,(a,b) in enumerate(zip(frames,actual)) if a!=b)
            errors.append((key,n,frames[n],actual[n],len(frames),len(actual)))
    print(len(expected),'rutas,',sum(len(frames) for _,frames in expected),'ciclos,',len(errors),'diferencias')
    require(not errors,errors[:6])


if __name__=='__main__':
    compare(sys.argv[1])
