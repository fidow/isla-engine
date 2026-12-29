"""Entorno de las sondas de isla. Ejecuta planificador, relojes y marcha de la copia local."""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_SP
from marcha import prepare
from marcha_pueblo import disks
from sonda_cuevas import project
from seleccion_dos import SeleccionDOS

class Scene:
    def __init__(self, room, scripts, locked=()):
        self.vm = vm = prepare(0,0,1,room,0)
        self.cpu, self.ds = vm.cpu, vm.DS
        self.room = room
        self.word(0x7740,13)
        self.run(0x981,0x98d)
        self.run(0xe4a,0xe62)
        for addr, value in [(0x7738,room),(0x7732,1),(0x7756,6)]:
            self.word(addr,value)
        self.byte(0x4e00,200)
        for area in locked:
            self.cpu.mem_write(0x42001+20*area+17,b'\x80')
        self.cpu.mem_write(self.ds+0x6052,bytes(20))
        self.byte(0x44e3,0)
        self.script = {}
        for seg,(n,code) in zip((0x4000,0x4100,0x4400,0x4500,0x4600,0x4700,0x4800),scripts.items()):
            self.script[n] = seg
            self.cpu.mem_write(seg*16,code)
        self.cpu.hook_add(UC_HOOK_CODE,self.load,begin=0x65b8,end=0x65b8)
    def byte(self,addr,x): self.cpu.mem_write(self.ds+addr,bytes([x]))
    def word(self,addr,x): self.cpu.mem_write(self.ds+addr,pack('<H',x&65535))
    def read(self,addr,n=2): return int.from_bytes(self.cpu.mem_read(self.ds+addr,n),'little')
    def run(self,start,end):
        self.cpu.reg_write(UC_X86_REG_SP,0xf000)
        self.vm.run(start,end,limit=250000)
    def actor(self,n,start,face,speed=(1,1),width=2):
        self.byte(0x5be7+n,self.room)
        self.byte(0x2e92,n)
        x,y,zone = project(self.vm,*start)
        for addr in [0x4f54,0x3108,0x3122]:
            self.byte(addr+n,zone)
        for addr, value in [(0x3d1a,x),(0x3d8e,y),(0x38c2,255),(0x4fe2,width),
                            (0x4fc0,speed[0]),(0x4ffc,speed[1])]:
            self.word(addr+2*n,value)
        self.byte(0x4e24+n,face)
        for i,base in enumerate((0x1d86,0x6158,0x7250,0x44d6,0x728e),1):
            self.byte(base+n,i)
    def pose(self,n):
        return self.read(0x3d1a+2*n), self.read(0x3d8e+2*n), self.read(0x4e24+n,1), self.read(0x4dce+n,1)
    def slot(self,i,n,pc=0):
        self.byte(0x6052+i,2)
        self.byte(0x60b6+i,2)
        self.word(0x60ca+2*i,n)
        self.word(0x6002+4*i,pc)
        self.word(0x6004+4*i,0)
    def load(self,cpu,*_):
        slot = self.read(0x6000,1)
        n = self.read(0x60ca+2*slot)
        self.word(0x7704,0)
        self.word(0x7706,self.script[n])
        cpu.reg_write(UC_X86_REG_IP,0x65a6)
    def active(self):
        return {self.read(0x60ca+2*i):(i,hex(self.read(0x6002+4*i)),self.read(0x6066+4*i,4))
                for i in range(1,6) if self.read(0x6052+i,1)}
    def step(self):
        self.word(0x2ed0,24)
        self.run(0x3e8,0x423)
        self.run(0x649c,0x64d7)
        self.run(0xb81c,0xb83d)
    def draw(self):
        self.cpu.mem_write(0x3f000,pack('<HHH',0x7000,0,1))
        self.run(0xe64,0x7000)
    def rng(self):
        return self.read(0x544c,4),self.read(0x5564,4)


def load_objects(s,room):
    selection=SeleccionDOS(room)
    n=len(selection.ids)
    for off,size in [(0x3eac,1),(0x4126,2*n),(0x446d,n),(0x3fc8,2*n),(0x4054,2*n),(0x40df,n)]:
        s.cpu.mem_write(s.ds+off,bytes(selection.cpu.mem_read(selection.ds+off,size)))
    for num in selection.ids:
        for off,size in [(0x228a+3*num,3),(0x456a+num,1)]:
            s.cpu.mem_write(s.ds+off,bytes(selection.cpu.mem_read(selection.ds+off,size)))
