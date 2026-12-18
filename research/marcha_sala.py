"""Contrasta recorridos completos entre áreas con distinta escala."""
import json
from struct import pack
import subprocess
import sys
from marcha import Original, ROOT, require, walk, order
from profundidad import table
from capas_marcha import costume


def cases(room,interrupt):
    scales = [table(Original(), row) if row[1]!=row[3] else None for row in room['scaling']]

    def setup(vm):
        nonlocal actor, draw
        paint = costume(vm,1,face)
        cpu = vm.cpu
        cpu.mem_write(vm.DS+0x3123,bytes([zone]))
        for i,scale in enumerate(scales):
            if scale:
                segment = 0x4300+i*0x10
                cpu.mem_write(segment*16+6,scale)
                cpu.mem_write(vm.DS+0x6fb2+i*4,pack('<HH',0,segment))
        cpu.mem_write(vm.DS+0x38c4,pack('<H',room['areas'][zone]['scale']))
        if interrupt:
            draw = paint
            actor = vm

            def snapshot():
                # El dibujo original avanza el índice que se conserva al redirigir.
                paint()
                return cpu.context_save(), bytes(cpu.mem_read(vm.DS,65536))
            return snapshot

        return paint

    actor = draw = None
    if interrupt:
        for x,y,zone,face,tx,ty in [(9,76,0,1,990,113),(990,113,12,0,9,76)]:
            frames = walk(x,tx,face,y,ty,setup=setup,room=33,zone=zone)
            for cycle,(px,py,_,_,_,snapshot) in enumerate(frames[:-1],1):
                state,data = snapshot
                for u,v in [(tx,ty),(px,py),(x,y),(48,124),(782,132)]:
                    actor.cpu.context_restore(state)
                    actor.cpu.mem_write(actor.DS,data)
                    result = order(actor,u,v,draw)
                    expected = [(a,b,f,int(bool(m)),cells) for a,b,f,_,m,(_,cells) in result]
                    for offset in range(3):
                        yield (x,y,zone,face,tx,ty,cycle*3+offset,u,v),expected
        return

    for x,y,zone,face,tx,ty in routes():
        frames = walk(x,tx,face,y,ty,setup=setup,room=33,zone=zone)
        if x in (9,566):
            print((x,y),'a',(tx,ty),len(frames),'ciclos, llegada',frames[-1][:2])
        yield (x,y,zone,face,tx,ty,0),[(a,b,f,int(bool(m)),cells) for a,b,f,_,m,(_,cells) in frames]


def routes():
    starts = [(15,76,0),(22,80,1),(24,87,2),(36,95,3),(45,103,4),(45,118,5),
              (100,128,6),(268,132,7),(346,133,8),(715,132,9),(800,126,10),
              (850,118,11),(990,113,12)]
    for x,y,zone in starts+[(9,76,0),(566,132,8)]:
        targets = [(tx,ty) for tx,ty,_ in starts if (tx,ty)!=(x,y)]
        targets.extend([(48,124),(149,131),(334,131),(612,132),(782,132),(782,130),(812,120),(900,115)])
        if x==9:
            targets = [(346,133),(307,133)]
        if x==566:
            targets = [(782,130)]
        for tx,ty in targets:
            yield x,y,zone,2,tx,ty


def compare(exe,interrupt=False):
    room = json.loads((ROOT/'game/rooms/0033.json').read_bytes())
    expected = list(cases(room,interrupt))
    rows = (key for key,_ in expected)
    data = ''.join(' '.join(map(str,row))+'\n' for row in rows)
    out = subprocess.check_output([exe],input=data,text=True)
    errors = []
    count = 0
    for (key,frames),line in zip(expected,out.splitlines(),strict=True):
        values = iter(map(int,line.split()))
        actual = []
        for x in values:
            frame = (x,next(values),next(values),next(values))
            cells = []
            for layer in values:
                if layer==-1:
                    break
                cells.append((layer,next(values)))
            else:
                raise ValueError((key,'ciclo incompleto'))
            count += len(cells)
            frame += (tuple(cells),)
            actual.append(frame)
        if frames!=actual:
            n = next((i for i,(a,b) in enumerate(zip(frames,actual)) if a!=b),min(len(frames),len(actual)))
            errors.append((key,n,frames[n:n+1],actual[n:n+1],len(frames),len(actual)))
    print(len(expected),'rutas,',sum(len(frames) for _,frames in expected),'ciclos,',len(errors),'diferencias')
    print(count,'celdas')
    require(not errors,errors[:6])


if __name__=='__main__':
    compare(sys.argv[1], '--desvio' in sys.argv)
