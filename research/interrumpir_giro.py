"""Interrumpe giros del mirador en los tres pasos del ciclo de movimiento."""
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from capas_marcha import costume
from marcha import Original, order, require, walk
from profundidad import table


def cases():
    scale = table(Original(), (255,124,241,106))
    vm = None
    def setup(actor):
        nonlocal vm
        vm = actor
        cpu = vm.cpu
        costume(vm,1,face)
        cpu.mem_write(vm.DS+0x3123,bytes([zone]))
        cpu.mem_write(0x43006,scale)
        cpu.mem_write(vm.DS+0x6fb2,pack('<HH',0,0x4300))
        cpu.mem_write(vm.DS+0x38c4,pack('<H',32768))
        def capture(cpu,address,size,data):
            if cpu.mem_read(vm.DS+0x4dcf,1)[0]==4:
                snapshots.append((clock[0],cpu.context_save(),bytes(cpu.mem_read(vm.DS,65536))))
            clock[0]+=1
        hooks.append(cpu.hook_add(UC_HOOK_CODE,capture,begin=0xb81c,end=0xb81c))

    for face in range(4):
        for x,y,zone,tx,ty in [(154,106,0,154,106),(244,106,2,244,106),
                               (160,106,0,154,106),(309,74,4,154,106),
                               (225,108,2,244,106),(244,106,2,256,166)]:
            for arrival in range(4):
                hooks, snapshots, clock = [], [], [0]
                walk(x,tx,face,y,ty,room=38,zone=zone,setup=setup,arrival=arrival)
                vm.cpu.hook_del(hooks[0])
                for cycle,state,data in snapshots:
                    for u,v in [(tx,ty),(160,106),(244,106),(309,74)]:
                        for facing in range(-1,4):
                            vm.cpu.context_restore(state)
                            vm.cpu.mem_write(vm.DS,data)
                            result = order(vm,u,v,arrival=facing & 255)
                            frames = [(a,b,f,int(bool(m))) for a,b,f,_,m in result]
                            # Las órdenes se entregan antes del próximo ciclo de DOS.
                            for offset in range(3):
                                yield (x,y,face,tx,ty,arrival,3*cycle+offset,u,v,facing),frames


def check(exe):
    rows = list(cases())
    data = ''.join(' '.join(map(str,row))+'\n' for row,_ in rows)
    out = subprocess.check_output([exe,'--interrumpir-giro'],input=data,text=True)
    errors = []
    for (row,expected), line in zip(rows,out.splitlines(),strict=True):
        values = list(map(int,line.split()))
        actual = list(zip(*(values[i::4] for i in range(4)),strict=True))
        if actual != expected:
            errors.append((row,actual[:3],expected[:3]))
    print(len(rows)//3,'órdenes,',len(rows),'casos,',sum(len(path) for _,path in rows),
          'ciclos comparados,',len(errors),'diferencias')
    require(not errors, errors[:5])


if __name__ == '__main__':
    check(sys.argv[1])
