"""SC 3. Reinicio de la orden y entrada durante las frases de rechazo."""
from collections import Counter
import json
import re
from struct import pack

from unicorn import UC_HOOK_CODE,UC_HOOK_INTR
from unicorn.x86_const import UC_X86_REG_AH,UC_X86_REG_AL,UC_X86_REG_DX,UC_X86_REG_SP

from analizar import ROOT
from bloques import children,require
from fuentes_comercio import Fonts,DS,source
from seleccion_dos import SeleccionDOS


class Orders(Fonts):
    def __init__(self):
        super().__init__()
        c=self.cpu
        c.mem_map(0xc0000,0x20000)
        # Cada texto de VerbOps recibe su propia reserva. La sonda base
        # usa un solo búfer porque dibuja una opción cada vez.
        self.buffer=0
        def allocate(cpu,*args):
            self.buffer+=1
            require(self.buffer<256,'búfer de verbos')
            cpu.reg_write(UC_X86_REG_DX,0xc000+0x10*self.buffer)
        c.hook_add(UC_HOOK_CODE,allocate,begin=0x9574,end=0x9574)
        self.draw=True
        c.mem_write(DS+0x769c,bytes(52))
        for start,end in ((0,0xed),(0x216,0x23a),(0x312,0x31f),(0x33a,0x33d)):
            self.op(10,'SC_0022',start,end)
        self.base=self.buffer
        self.title=list(c.mem_read(DS+0x769c,20)).index(100,1)
        self.controls=set()
        for room,pc,n in ((57,0x40,202),(72,0x41,202),(18,0x2f,203),(21,0x2a,205)):
            self.op(room,'EN',pc)
            require(self.var(33)==n,('control de sala',room))
            self.controls.add(n)
        for pc in (0x794,0x799,0x7ae):
            self.op(10,'SC_0001',pc)
        require((self.var(33),self.var(111))==(2,10),'control de SC 1')
        self.controls.add(self.var(33))
        self.write(0x4e00,200)
        self.put(0x44fa,0xd000)
        self.put(0x2ecc,0xd400)
        c.mem_write(DS+0xd000,bytes(800))
        for n in (3,4,11,12):
            self.resident(n,0x4000+n*0x80,self.blocks[10,f'SC_{n:04}'][2])
        c.mem_write(DS+0x4f78,bytes([37,37]))
        self.var(4,37)
        self.write(0x5be8,37)
        self.put(0x3d1c,170)
        self.put(0x3d90,129)
        self.write(0x3d35,0)
        self.write(0x4fde,1)
        self.write(0x622e,1)
        c.mem_write(0xd0000,SeleccionDOS(37).room)
        self.put(0x2fce,0xe000)
        c.mem_write(DS+0xe000+37*4,pack('<HH',0,0xd000))
        self.run(0x3256,0x3560)
        directory=next(b for _,k,b in children((ROOT/'MONKEY/000.LFL').read_bytes(),0) if k==b'0O')
        for i in range(1000):
            c.mem_write(DS+0x228a+3*i,directory[8+4*i:11+4*i])
            c.mem_write(DS+0x456a+i,directory[11+4*i:12+4*i])
        self.letters={1:bytearray(),2:bytearray()}
        self.trace=[]
        def glyph(cpu,*args):
            face=self.byte(0x563f)
            self.letters[face].append(self.byte(cpu.reg_read(UC_X86_REG_SP)+4))
        c.hook_add(UC_HOOK_CODE,glyph,begin=0xacaa,end=0xacaa)
        def capture(cpu,*args):
            slot=self.byte(0x6000)
            n=self.word(0x60ca+2*slot)
            pc=self.word(0x6f5a)-7
            if n==3 and pc==0x129:
                require(self.letters[2] and any(cpu.mem_read(0xa0006,5760)),'texto antes de STOP')
            active=tuple(self.word(0x60ca+2*i) for i in range(1,20) if self.byte(0x6052+i))
            self.trace.append((n,pc,self.byte(0x5470),active,
                               tuple(self.var(i) for i in (107,108,109,110,180)),
                               self.word(0x5978),self.word(0x21da)))
        c.hook_add(UC_HOOK_CODE,capture,begin=0x6526,end=0x6526)
        # La consulta DOS al vaciar el teclado no encuentra teclas pendientes.
        def interrupt(cpu,n,*args):
            require(n==0x21 and cpu.reg_read(UC_X86_REG_AH)==11,n)
            cpu.reg_write(UC_X86_REG_AL,0)
        c.hook_add(UC_HOOK_INTR,interrupt)
        self.book=json.loads((ROOT/'game/dialogues/respuestas.json').read_bytes())

    def resident(self,n,seg,raw):
        self.put(0xd002+4*n,seg)
        self.cpu.mem_write(16*seg,raw)

    def write(self,addr,value):
        self.cpu.mem_write(DS+addr,bytes([value]))

    def var(self,k,value=None):
        if value is not None:self.put(0x7730+2*k,value)
        return self.word(0x7730+2*k)

    def clear(self):
        for v in self.letters.values():v.clear()
        self.trace.clear()

    def prepare(self,verb=1,control=2,alt=0):
        self.buffer=self.base
        self.clear()
        self.cpu.mem_write(DS+0x6000,bytes(0x200))
        self.write(0x6000,255)
        # Mantener una orden activa. En el puente y la isla, además, el
        # guion local que recibe la orden puede coexistir con SC 2.
        for slot,n in enumerate([2] if control==2 else [2,control],1):
            self.write(0x6052+slot,2)
            self.write(0x60b6+slot,2)
            self.put(0x60ca+2*slot,n)
        self.write(0x5470,1)
        self.put(0x21da,0x8000)
        self.var(3,0)
        self.put(0x5978,0)
        for k,v in [(107,verb),(108,482),(109,486),(110,132),(180,486),(357,alt),(33,control)]:
            self.var(k,v)
        self.put(0x4ec2,65535)
        self.cpu.mem_write(0x90006,bytes([254])*46080)
        self.cpu.mem_write(0xa0006,bytes(5760))

    def call(self,n,a=0,b=0):
        self.cpu.mem_write(DS+0xde00,pack('<16H',a,b,*([0]*14)))
        self.cpu.mem_write(DS+0xf000,pack('<6H',0x4444,0,n,0,0,0xde00))
        self.run(0x6bae,0x4444)

    def check(self,verb=1,param=0,control=2,alt=0,transfer=None):
        self.prepare(verb,control,alt)
        if transfer:
            # Una única llamada del disco con terminador, en una ranura
            # auxiliar. No se fuerza el destino ni la secuencia de SC 3.
            self.resident(99,0x4900,bytes(6)+transfer+b'\0')
            self.call(99,param,param)
        else:self.call(3,param)
        expected=param or verb
        key='parrot' if 18<=expected<=29 else {
            1:'open',6:'move',7:'move',9:'look',11:'take',79:'reach'}.get(expected,'other')
        text=self.book[key][0].encode('cp850')
        actual=bytes(self.cpu.mem_read(DS+0x2fd2,len(text)))
        require(actual.replace(b'\r',b' ')==text and self.letters[2]==actual.replace(b'\r',b''),key)
        clock=60+3*len(self.letters[2])
        require(self.word(0x5978)==clock and self.var(3)==255,'reloj')
        require(any(self.cpu.mem_read(0xa0006,5760)),'máscara de voz')
        at=next(i for i,row in enumerate(self.trace) if row[:2]==(3,0x129))
        path=[row for row in self.trace[at:] if row[0]!=99]
        require(path[0][2]==1 and path[0][6]==0x8000 and path[0][5]==clock,'antes de STOP')
        require(path[1][2]==255 and control not in path[1][3] and path[1][6]==0,'después de STOP')
        if control!=2:
            require(2 in path[1][3] and 2 not in path[3][3],'stopScript(2)')
        start=[(3,0x129),(3,0x12b)]+([(3,0x132)] if control!=2 else [])+[(3,0x134)]
        end=[(3,0x137)]+[(12,i) for i in [0,0x12,0x35,0x4b]+([0x52] if alt else [])+[0x57]]+[(3,0x13a)]
        require([row[:2] for row in path]==start+[(11,i) for i in range(0,26,5)]+end,'llamadas anidadas')
        old=(verb,482,486,132,486)
        new=(self.var(111),0,0,0,65535)
        states=[new[:i]+old[i:] for i in range(6)]
        require([row[4] for row in path]==[old]*len(start)+states+[new]*len(end),'reinicio')
        require(all(row[5]==clock for row in path),'el reloj de voz no avanzó')
        require(self.letters[1]==(b'Ir a' if new[0]==10 else b'Flotar')*(alt+1),'título')
        require(self.byte(0x3dc6+self.title)==3+alt,'color del título')
        return clock

    def event(self,key,x,y,args):
        self.clear()
        self.put(0x3eaa,y)
        self.put(0x3d74,x)
        self.var(20,x)
        self.var(21,y)
        self.put(0x21da,key)
        self.cpu.mem_write(DS+0xf000,pack('<HH',0x4444,0))
        self.run(0xa8c0,0x4444)
        require(tuple(self.word(k) for k in (0x3d4c,0x3d4e,0x3d50))==args,'entrada')
        require(self.trace[0][:2]==(4,0),'SC 4')
        require(self.var(3)==255 and self.word(0x5978)==self.clock,'mensaje activo')
        return self.letters[1]

    def clicks(self):
        for verb in (1,2,6,7,9,11,18,79):
            self.clock=self.check(verb)
            require(self.event(0x8000,104,165,(1,9,1))==b'Mirar' and self.var(107)==9,'clic en Mirar')
            require(self.event(ord('o'),104,165,(1,1,1))==b'Abrir' and self.var(107)==1,'tecla o')
            require(self.event(ord('w'),104,165,(1,10,1))==b'Ir a' and self.var(107)==10,'tecla w')
            self.event(0x8000,15,15,(2,0,1))
            require((4,0x47b) in [row[:2] for row in self.trace],'marcha')
        print('SC 4 recibe los 32 eventos sin avanzar el reloj de SC 3')

    def titles(self):
        for alt in (0,1):
            for verb,first,second,link,text in (
                (3,482,486,132,b'Dar tirador de soga a puerta'),
                (8,482,486,130,b'Usar tirador de soga con puerta'),
                (1,486,0,0,b'Abrir puerta'),
                (10,0,0,0,b'Ir a'),
                (100,0,0,0,b'')):
                self.prepare(verb,alt=alt)
                self.var(108,first)
                self.var(109,second)
                self.var(110,link)
                self.call(12)
                require(self.letters[1]==text*(1+alt),(verb,alt,self.letters[1]))
                require(self.byte(0x3dc6+self.title)==(3 if verb==100 else 3+alt),'color')
        # Cambiar del despacho anidado a una instrucción con parada en 652A.
        self.cpu.ctl_flush_tb()
        self.op(42,'LS_0205',0xba)
        self.op(42,'LS_0205',0x15b)
        self.cpu.ctl_flush_tb()
        require(self.var(111)==1,'Flotar')
        self.check(79)
        print('SC 12, cinco títulos en dos paletas y retorno a Flotar tras LS 205')


def calls(p):
    forms={
        'startScript(3,[])':('0a03ff',0),
        'startScript(3,[79])':('0a03014f00ff',79),
        'startScript(3,[8])':('0a03010800ff',8),
        'startScript(3,[1])':('0a03010100ff',1),
        'startScript(3,[Local[1]])':('0a03810140ff',11),
        'chainScript(3,[Local[0]])':('4203810040ff',18)}
    found=Counter()
    for path in (ROOT/'src/salas').rglob('*.sc'):
        script=path.read_text('latin1')
        for match in re.finditer(r'^([0-9A-F]+): ((?:start|chain)Script\(3,.*?\));',script,re.M):
            room=int(next(q[3:] for q in path.parts if q.startswith('LF_')))
            pc=int(match[1],16)
            raw=source(p.blocks,room,path.stem)
            code,param=forms[match[2]]
            instr=raw[pc:pc+len(code)//2]
            require(instr.hex()==code,(path,pc))
            p.check(9,param,transfer=instr)
            found[match[2]]+=1
    require([found[k] for k in forms]==[40,13,3,1,1,6],found)
    print(sum(found.values()),'llamadas literales, por forma',dict(found))


def main():
    p=Orders()
    durations={}
    for verb in [1,2,3,4,5,6,7,8,9,11,13,*range(18,30),79]:
        for control in sorted(p.controls):
            for alt in (0,1):
                for arg in (0,verb):
                    clock=p.check(verb if not arg else 10,arg,control,alt)
                    require(clock==durations.setdefault(verb,clock),'reloj según la ruta')
    print(16*len(durations),'rechazos, unidades iniciales por verbo',durations)
    calls(p)
    p.clicks()
    p.titles()


if __name__=='__main__':
    main()
