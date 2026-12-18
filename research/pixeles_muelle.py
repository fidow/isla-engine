"""Contrasta los índices VGA visibles de Guybrush en cada paso del muelle."""
import re
import subprocess
import sys
from struct import pack, unpack_from
from unicorn.x86_const import UC_X86_REG_BX, UC_X86_REG_SP, UC_X86_REG_SS
from marcha import Original, ROOT, require, walk
from profundidad import table
from capas_marcha import atlas, prepare_costume
from mascaras import planes
from marcha_sala import routes

folder = next((ROOT/'src/salas').glob('*/LE/LF_0033/RO'))
bx = (folder/'BX').read_bytes()[6:]
sa = (folder/'SA').read_bytes()[6:]
scales = [table(Original(),unpack_from('<4h',sa,i*8)) for i in range(2)]
mask = next(planes((folder/'BM').read_bytes()[6:],1008,144))
require(254 not in atlas(1)[0][8:24], 'el índice de fondo debe quedar libre')
blank = bytes([254])*(320*144)


def reference(row):
    x,y,zone,face,tx,ty = row
    def setup(vm):
        cpu = vm.cpu
        cpu.mem_map(0x50000,0x20000)
        def word(addr,value):
            cpu.mem_write(vm.DS+addr,pack('<H',value))
        prepare_costume(vm,1,face)
        cpu.mem_write(vm.DS+0x3123,bytes([zone]))
        cpu.mem_write(vm.DS+0x1d77,bx[17+zone*20:18+zone*20])
        word(0x38c4,unpack_from('<H',bx,19+zone*20)[0])
        for i,scale in enumerate(scales):
            segment = 0x4300+i*0x10
            cpu.mem_write(segment*16+6,scale)
            cpu.mem_write(vm.DS+0x6fb2+i*4,pack('<HH',0,segment))
        # Solo omitir el registro de rectángulos pendientes de refresco.
        cpu.mem_write(0xe4c6,b'\xcb')
        word(0x3b9c,144)
        word(0x6f70,0x5000)
        word(0x6f90,0x6000)
        word(0x6f2a,5760)
        word(0x7742,11)
        cpu.mem_write(vm.DS+0x557a,bytes([255])*16)
        def paint():
            left = min(688,max(0,vm.read(0x3d1a)//8*8-160))
            word(0x394a,left//8)
            cpu.mem_write(0x50006+left,blank)
            cpu.mem_write(0x60006+5760+left//8,mask.crop((left,0,left+320,144)).tobytes())
            word(0x2e92,1)
            cpu.reg_write(UC_X86_REG_BX,1)
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            # El dibujante usa SS para acceder a las variables al cambiar DS al traje.
            cpu.reg_write(UC_X86_REG_SS,vm.DS>>4)
            vm.run(0xb8d1,0xb96f,limit=3000000)
            cpu.reg_write(UC_X86_REG_SS,0x3000)
            frame = bytes(cpu.mem_read(0x50006+left,len(blank)))
            visible = {m.start():frame[m.start()] for m in re.finditer(rb'[^\xfe]',frame)}
            return vm.read(0x2282),cpu.mem_read(vm.DS+0x7708,1)[0],visible
        return paint
    return walk(x,tx,face,y,ty,room=33,zone=zone,setup=setup)


def compare(exe):
    rows = [*routes(),(9,76,0,1,990,113),(990,113,12,0,9,76),
            (15,76,0,1,21,76),(22,80,1,0,21,76),(23,84,2,2,21,76),
            (45,103,4,0,47,97),(45,118,5,0,42,111),(146,131,6,1,150,131),
            (151,131,7,0,148,131),(782,134,9,3,782,131),(783,131,10,2,783,133),
            (787,133,9,3,787,131),(47,97,4,0,45,97),(42,111,5,3,43,109)]
    data = ''.join(' '.join(map(str,(*row,0)))+'\n' for row in rows)
    out = subprocess.check_output([exe,'--pixeles'],input=data,text=True)
    total = pixels = occluded = covered = 0
    errors = []
    for row,line in zip(rows,out.splitlines(),strict=True):
        values = iter(map(int,line.split()))
        for i,(x,y,face,zone,_,(scale,depth,expected)) in enumerate(reference(row),1):
            area,hidden,size,plane = [next(values) for _ in range(4)]
            actual = {}
            for pos in values:
                if pos==-1:break
                actual[pos] = next(values)
            else:raise ValueError((row,i))
            occluded += hidden
            covered += int(hidden>0)
            if actual!=expected or (zone,scale,depth)!=(area,size,plane):
                errors.append((row[0],i,x,y,zone,area,hidden,scale,size,depth,plane,len(expected),len(actual)))
            pixels += len(expected)
            total += 1
        require(next(values,None) is None,row)
    print(total,'ciclos',pixels,'píxeles visibles',len(errors),'diferencias')
    print(occluded,'píxeles ocultos en',covered,'ciclos')
    require(not errors,errors[:10])


if __name__=='__main__':
    compare(sys.argv[1])
