"""Reanuda la marcha original en cada ciclo para ensayar una segunda orden."""
from struct import pack
import subprocess
import sys
from marcha import Original, order, require, walk
from profundidad import table


def cases():
    scale = table(Original(), (255,124,241,106))
    def setup(actor):
        nonlocal vm
        vm = actor
        cpu = vm.cpu
        cpu.mem_write(0x43006, scale)
        cpu.mem_write(vm.DS+0x6fb2, pack('<HH', 0, 0x4300))
        cpu.mem_write(vm.DS+0x38c4, pack('<H', 32768))
        return lambda: (cpu.context_save(), bytes(cpu.mem_read(vm.DS, 65536)))

    vm = None
    for face in range(4):
        for x,y,area,tx,ty in [(160,106,0,309,74),(309,74,4,160,106),
                                (244,106,2,271,81),(250,99,1,160,106),
                                (225,108,2,239,134),(309,74,4,257,92),
                                (160,106,0,198,106),(244,106,2,239,134),
                                (309,74,4,198,106),(160,106,0,261,90)]:
            frames = walk(x,tx,face,y,ty,room=38,zone=area,setup=setup)
            for cycle,(px,py,_,_,_,snapshot) in enumerate(frames[:-1],1):
                state, data = snapshot
                for u,v in [(tx,ty),(px,py),(x,y),(175,106),(254,95),(271,81),(239,134),
                              (tx,ty-1),(243,106),(258,91),(199,106),(233,115)]:
                    vm.cpu.context_restore(state)
                    vm.cpu.mem_write(vm.DS, data)
                    result = order(vm,u,v)
                    frames_after = [f[:3] for f in result]
                    for offset in range(3):
                        yield (x,y,face,tx,ty,cycle,u,v,offset), frames_after


def check(exe):
    rows = list(cases())
    data = ''.join(' '.join(map(str,row))+'\n' for row,_ in rows)
    output = subprocess.check_output([exe,'--desvio'],input=data,text=True)
    errors = []
    for (row,expected), line in zip(rows,output.splitlines(),strict=True):
        values = list(map(int,line.split()))
        actual = list(zip(values[::3],values[1::3],values[2::3],strict=True))
        if actual != expected:
            i = next((i for i,(a,b) in enumerate(zip(actual,expected)) if a!=b),
                     min(len(actual),len(expected)))
            errors.append((row,i,actual[i:i+1],expected[i:i+1]))
    print(len(rows)//3,'órdenes,',len(rows),'casos,',sum(len(path) for _,path in rows),'ciclos,',len(errors),'diferencias')
    require(not errors, errors[:6])


if __name__ == '__main__':
    check(sys.argv[1])
