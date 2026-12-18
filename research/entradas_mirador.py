"""Entradas al mirador por el barranco y el mapa."""
import json,sys,subprocess
from struct import pack
from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_SP, UC_X86_REG_DI
from capas_marcha import costume
from marcha import Original, ROOT, require, prepare, advance
from profundidad import table

room = json.loads((ROOT/'game/rooms/0038.json').read_bytes())
scale = table(Original(),room['scaling'][0])

def enter(entry,tx,ty,face):
    obj = next(o for o in room['objects'] if o['id']==entry)
    vm=prepare(0,0,face,38,255)
    cpu=vm.cpu
    costume(vm,1,face)
    def word(address,value):
        cpu.mem_write(vm.DS+address,pack('<H',value))
    def byte(address,value):
        cpu.mem_write(vm.DS+address,bytes([value]))
    def read(address):
        return cpu.mem_read(vm.DS+address,1)[0]
    cpu.mem_write(0x43006,scale)
    cpu.mem_write(vm.DS+0x6fb2,pack('<HH',0,0x4300))
    word(0x7732,1)
    word(0x2268,0)
    byte(0x6233,1)
    byte(0x2ecf,1)
    byte(0x40df,obj['facing'])
    word(0x3fc8,obj['approach'][0])
    word(0x4054,obj['approach'][1])
    cpu.reg_write(UC_X86_REG_BP,0xf000)
    cpu.reg_write(UC_X86_REG_SP,0xeff6)
    cpu.mem_write(0x3effa,pack('<HHH',ty,entry,face))
    cpu.reg_write(UC_X86_REG_DI,tx)
    # Tras resolver el índice local del objeto, con el protagonista visible.
    vm.run(0x7bba,0x7c29,limit=50000)
    start=(vm.read(0x3d1a),vm.read(0x3d8e),read(0x4e25),read(0x4f55))
    # Se omite la llamada de seguimiento de cámara. DI conserva el destino.
    vm.run(0x7c34,0x7c52,limit=50000)
    return [start]+[f[:4] for f in advance(vm)]

def check(exe):
    result=subprocess.check_output([exe,'--entradas'],text=True)
    for line,(source,door,entry,tx,ty) in zip(result.splitlines(),(
            (33,435,494,244,106),(85,868,496,228,141)),strict=True):
        script=next((ROOT/'src/salas').glob(f'*/LE/LF_{source:04}/RO/OC_{door:04}.sc'))
        require(f'loadRoomWithEgo({entry},38,{tx},{ty});' in script.read_text('latin1'),door)
        values=list(map(int,line.split()))
        actual=list(zip(values[::3],values[1::3],values[2::3],strict=True))
        for face in range(4):
            expected=[sample[:3] for sample in enter(entry,tx,ty,face)]
            require(actual==expected,(door,face,actual,expected))
        print(door,entry,actual[0],actual[-1],len(actual)-1,'ciclos y cuatro orientaciones previas')

if __name__=='__main__':
    check(sys.argv[1])
