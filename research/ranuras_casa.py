"""Asignación de ranuras al abrir la jaula de la sala 37 y entrar en la 50."""
from itertools import permutations
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP,UC_X86_REG_SP

from analizar import ROOT
from bloques import children,require
from cursor_dos import Panel
from reloj_mirador import DS
from seleccion_dos import SeleccionDOS

class Slots(Panel):
    def __init__(self):
        super().__init__()
        cpu=self.cpu
        room=SeleccionDOS(37).room
        cpu.mem_map(0x50000,0x10000)
        cpu.mem_write(0x50000,room)
        cpu.mem_write(DS+0x4f78,bytes([37,37]))
        self.put(0x2fce,0xe000)
        cpu.mem_write(DS+0xe000+37*4,pack('<HH',0,0x5000))
        self.run(0x3256,0x3560)
        data=(ROOT/'MONKEY/000.LFL').read_bytes()
        count=next(b for _,k,b in children(data,0) if k==b'0S')[6]
        cpu.mem_write(DS+0x4e00,bytes([count]))
        # Marcar los guiones globales como residentes para no acceder al disco.
        self.put(0x44fa,0xd000)
        self.put(0x2ecc,0xd400)
        cpu.mem_write(DS+0xd000,bytes([1])*(4*count))
        room50=SeleccionDOS(50).room
        self.put(0x4f7e,room50.index(self.blocks[50,'EN'][2])+6)
        self.put(0x4f80,0)
        self.calls=[]

        # En 69C8 ya se asignaron número, estado, ranura y argumentos.
        # Interrumpir la ejecución anidada y despachar solo los tramos
        # que cambian las ranuras. Las instrucciones usan la copia local.
        def hold(cpu,*args):
            sp=cpu.reg_read(UC_X86_REG_SP)
            slot=self.word(sp+4)
            self.calls.append((slot,self.word(0x60ca+2*slot)))
            cpu.reg_write(UC_X86_REG_IP,0x65a6)
        cpu.hook_add(UC_HOOK_CODE,hold,begin=0x69c8,end=0x69c8)
        self.clear()

    def clear(self):
        self.cpu.mem_write(DS+0x6000,bytes(0x200))
        self.use(255)
        self.calls.clear()

    def use(self,slot):
        self.cpu.mem_write(DS+0x6000,bytes([slot]))

    def start(self,n,flag=0):
        self.cpu.mem_write(DS+0xf000,pack('<6H',0x4444,0,n,flag,0,0))
        self.run(0x6bae,0x4444)
        slot,num=self.calls[-1]
        require(num==n,self.calls)
        return slot

    def runsc(self,room,name,pc):
        self.current=None
        return self.script(room,name,pc)

    def enter(self):
        self.run(0x3700,0x374d)
        return self.calls[-1][0]

    def end(self,slot):
        self.use(slot)
        self.run(0x7282,0x72ec)

    def setup(self,retained,holes,order):
        self.clear()
        # Simular otras ranuras en uso y otras recién liberadas, sin
        # ejecutar los guiones que representan esa ocupación previa.
        for i in range(retained):
            self.start(100+i)
        temporary=[self.start(110+i) for i in range(holes)]
        active={n:self.start(n,int(n==206)) for n in order}
        self.use(active[201])
        self.runsc(37,'LS_0201',0x13)
        self.runsc(37,'LS_0201',0x5cf)
        for k in temporary:
            self.end(k)
        # SC 2 en 039A llama a OC 486, abrir. Este llama a SC 49.
        sentence=self.start(2)
        self.use(sentence)
        self.put(0x6240+34*sentence,1)
        self.put(0x6242+34*sentence,486)
        require(self.runsc(10,'SC_0002',0x39a)==0x3a6,'startObject')
        obj,num=self.calls[-1]
        require(num==486 and self.word(0x6002+4*obj)==self.word(0x34ba)+0x50,'OC 486')
        self.use(obj)
        require(self.runsc(37,'OC_0486',0x50)==0x59,'clase de apertura')
        self.runsc(37,'OC_0486',0x59)
        parent,num=self.calls[-1]
        require(num==49,'SC 49')
        self.use(parent)
        self.runsc(37,'SC_0049',0)
        freeze=self.start(18)
        self.use(freeze)
        self.runsc(10,'SC_0018',0x52)
        self.end(freeze)
        self.use(parent)
        # loadRoom llama a 679C desde 2D3C. El cargador abre el bloque
        # EN en 3700. SC 17 termina antes de la llamada a LS 200.
        self.run(0x679c,0x67f8)
        state=self.cpu.mem_read(DS+0x6052,20)
        require(state[parent]==2 and not any(state[i] for i in (active[201],active[206],obj)),
                "limpieza de ranuras locales")
        entry=self.enter()
        self.use(entry)
        self.runsc(50,'EN',0x1a)
        panel,num=self.calls[-1]
        require(num==17 and self.word(0x6240+34*panel)==1,'SC 17')
        self.use(panel)
        self.runsc(10,'SC_0017',0x99)
        self.end(panel)
        self.use(entry)
        self.runsc(50,'EN',0x26)
        child,num=self.calls[-1]
        require(num==200,'LS 200')
        return sentence,obj,parent,entry,child


def measure():
    game=Slots()
    base=(23,206,201)
    usual=game.setup(0,0,base)
    other=game.setup(0,3,base)
    require(usual==(4,5,6,2,1) and other==(1,2,3,2,4),(usual,other))
    counts=[0,0]
    for retained in range(10):
        for holes in range(4):
            for order in permutations(base):
                _,_,parent,_,child=game.setup(retained,holes,order)
                require((child<parent)==(holes<3),(retained,holes,order,parent,child))
                counts[child>parent]+=1
    print('SC 2, OC 486, SC 49, EN 50 y LS 200',usual,'con tres huecos',other)
    print('Ocupaciones ensayadas. LS 200 antes',counts[0],'después',counts[1])
    return (usual[2],usual[4]),(other[2],other[4])


if __name__=='__main__':
    measure()
