"""Contrasta los giros al llegar y las órdenes sin desplazamiento."""
from struct import pack
import json
import subprocess
import sys
from capas_marcha import costume
from marcha import Original, ROOT, require, walk
from profundidad import table
from unicorn.x86_const import UC_X86_REG_SP


def cases():
    room = json.loads((ROOT/'game/rooms/0038.json').read_bytes())
    scale = table(Original(), room['scaling'][0])
    objects = [obj for obj in room['objects'] if obj['id'] in (494,496,498)]
    require(len(objects)==3, 'objetos del mirador')
    def setup(vm):
        costume(vm,1,face)
        cpu = vm.cpu
        cpu.mem_write(vm.DS+0x3123,bytes([zone]))
        cpu.mem_write(0x43006,scale)
        cpu.mem_write(vm.DS+0x6fb2,pack('<HH',0,0x4300))
        cpu.mem_write(vm.DS+0x38c4,pack('<H',32768))
        if obj:
            cpu.mem_write(vm.DS+0x40df,bytes([obj['facing']]))
            cpu.mem_write(vm.DS+0x3fc8,pack('<h',tx))
            cpu.mem_write(vm.DS+0x4054,pack('<h',ty))
            cpu.mem_write(0x3f000,pack('<HHH',0x7000,0,1))
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            vm.run(0xac42,0x7000,limit=50000)
            require(cpu.mem_read(vm.DS+0x2283,1)[0]==arrival,'orientación')
            require((vm.read(0x563a),vm.read(0x59e2))==projected[obj['id']],obj['id'])

    projected = {494:(256,166),496:(312,73),498:(154,106)}
    for x,y,zone in [(154,106,0),(160,106,0),(250,99,1),(244,106,2),(309,74,4)]:
        targets = [(x,y,None),(x+1,y,None),(x-1,y,None),(239,134,None),(271,81,None)]
        targets.extend((*item['approach'],item) for item in objects)
        for tx,ty,obj in targets:
            for face in range(4):
                for arrival in ([obj['facing']] if obj else range(4)):
                    u,v = projected[obj['id']] if obj else (tx,ty)
                    frames = walk(x,u,face,y,v,setup=setup,room=38,zone=zone,arrival=arrival)
                    yield (x,y,face,tx,ty,arrival),[(a,b,f,int(bool(m))) for a,b,f,_,m in frames]


def check(exe):
    rows = list(cases())
    data = ''.join(' '.join(map(str,row))+'\n' for row,_ in rows)
    out = subprocess.check_output([exe,'--giro'],input=data,text=True)
    errors = []
    for (row,expected), line in zip(rows,out.splitlines(),strict=True):
        values = list(map(int,line.split()))
        actual = list(zip(*(values[i::4] for i in range(4)),strict=True))
        if actual != expected:
            errors.append((row,actual[-4:],expected[-4:]))
    print(len(rows),'órdenes,',sum(len(path) for _,path in rows),'ciclos,',len(errors),'diferencias')
    require(not errors, errors[:4])


if __name__ == '__main__':
    check(sys.argv[1])
