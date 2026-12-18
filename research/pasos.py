"""Compara el avance de tramos rectos y los destinos del muelle con DOS."""
import subprocess,sys
from struct import pack,unpack_from
from unicorn import Uc,UC_ARCH_X86,UC_MODE_16
from unicorn.x86_const import UC_X86_REG_BP,UC_X86_REG_SI,UC_X86_REG_DI
from unicorn.x86_const import UC_X86_REG_DS,UC_X86_REG_SS,UC_X86_REG_BX,UC_X86_REG_CS,UC_X86_REG_IP,UC_X86_REG_SP
from analizar import ROOT,unpack
from bloques import require

class Original:
    DS=0x197b0
    def __init__(self):
        code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
        c=self.cpu=Uc(UC_ARCH_X86,UC_MODE_16)
        c.mem_map(0,0x50000)
        c.mem_write(0,code)
        c.reg_write(UC_X86_REG_DS,self.DS>>4)
        c.reg_write(UC_X86_REG_SS,0x3000)
        c.mem_write(self.DS+0x2e92,b'\x01')
        c.reg_write(UC_X86_REG_BX,2)
        self.run(0xaa9,0xab5)
        require((self.read(0x4fc0),self.read(0x4ffc))==(8,2),'velocidad inicial')

    def read(self,base,fmt='h'):
        size=4 if fmt=='i' else 2
        return unpack_from('<'+fmt,self.cpu.mem_read(self.DS+base+size,size))[0]

    def run(self,start,end,limit=4000):
        c=self.cpu
        c.reg_write(UC_X86_REG_CS,0)
        c.emu_start(start,end,count=limit)
        require(c.reg_read(UC_X86_REG_CS)==0 and c.reg_read(UC_X86_REG_IP)==end,hex(start))

    def trace(self,x,y,tx,ty,scale=255,sx=8,sy=2):
        c=self.cpu
        for base,value in ((0x3d1a,x),(0x3d8e,y),(0x38c2,scale),(0x4fc0,sx),(0x4ffc,sy)):
            c.mem_write(self.DS+base+2,pack('<h',value))
        c.reg_write(UC_X86_REG_SP,0xf000)
        c.mem_write(0x3f004,pack('<hh',tx,ty))
        self.run(0xc0be,0xc224)
        yield self.read(0x3198,'i'),self.read(0x31cc,'i')
        for _ in range(2000):
            c.reg_write(UC_X86_REG_SP,0xf000)
            self.run(0xc22e,0xc261)
            self.run(0xc34b,0xc579)
            x,y=self.read(0x3d1a),self.read(0x3d8e)
            yield x,y,self.read(0x3200,'H'),self.read(0x321a,'H')
            if (x,y)==(tx,ty):return
        raise AssertionError((x,y,tx,ty))

def approaches():
    o=Original()
    c=o.cpu
    def w(addr,v):c.mem_write(o.DS+addr,pack('<H',v&65535))
    bx=(ROOT/'src/salas/DISK_0002/LE/LF_0083/RO/BX').read_bytes()
    c.mem_write(0x42000,bx[6:])
    w(0x2fce,0x5100)
    w(0x5100,0)
    w(0x5102,0x4200)
    w(0x4f78,83)
    w(0x5be8,83)
    w(0x3d1c,143)
    w(0x3d90,121)
    for actor,x,dist,target in [(3,168,15,158),(3,120,15,128),(4,345,25,168),(5,-25,25,118),(8,-25,50,93)]:
        w(0x3d1a+actor*2,x)
        w(0x3d8e+actor*2,120 if actor==5 else 121)
        c.reg_write(UC_X86_REG_SI,actor)
        c.reg_write(UC_X86_REG_DI,1)
        c.reg_write(UC_X86_REG_BP,0xe000)
        c.reg_write(UC_X86_REG_SP,0xd000)
        c.mem_write(0x3dffe,pack('<h',dist))
        o.run(0x8295,0x82e6)
        tx=unpack_from('<h',c.mem_read(o.DS+0x563c,2))[0]
        ty=unpack_from('<h',c.mem_read(o.DS+0x59e4,2))[0]
        require((tx,ty)==(target,121),(actor,x,dist,tx,ty))
        yield x,120 if actor==5 else 121,tx,ty,255,8,2

def routes():
    # BX de la sala 83 contiene tres tramos a altura 121 con escala fija.
    bx=(ROOT/'src/salas/DISK_0002/LE/LF_0083/RO/BX').read_bytes()
    require(bx[6]==3 and all(unpack_from('<H',bx,7+i*20+18)[0]==255 for i in range(3)),'escala')
    for x,tx in [(0,143),(158,80),(80,120),(128,-25)]:
        yield x,121,tx,121,255,8,2
    yield from approaches()
    for scale in (64,128,201,255):
        for sx,sy in ((8,2),(4,1),(12,4)):
            for dx in (-39,-16,-7,-1,0,1,7,16,39):
                for dy in (-13,-4,-1,0,1,4,13):
                    if dx or dy:yield 60,45,60+dx,45+dy,scale,sx,sy

def compare(exe):
    original=Original()
    cases=list(routes())
    data=''.join(' '.join(map(str,row))+'\n' for row in cases)
    output=subprocess.run([exe,'--pasos'],input=data,text=True,capture_output=True,check=True)
    total=0
    for case,line in zip(cases,output.stdout.splitlines(),strict=True):
        expected=list(original.trace(*case))
        values=list(map(int,line.split()))
        observed=[tuple(values[:2])]+[tuple(values[i:i+4]) for i in range(2,len(values),4)]
        for i,(a,b) in enumerate(zip(expected,observed,strict=True)):
            require(a==b,f'{case} ciclo {i}: DOS {a} motor {b}')
        total+=len(expected)-1
    print(len(cases),'tramos y',total,'pasos con posiciones y fracciones idénticas')

if __name__=='__main__':compare(sys.argv[1])
