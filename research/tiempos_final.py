"""Mide guiones de la cuarta parte con el planificador y la marcha de la edición VGA."""
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_DI
from marcha import prepare, order, begin_order, advance
from sonda_cuevas import project
from profundidad import table, Original
from reloj_mirador import DS, ROOT, message_clock, require


class Clock:
    """Ranuras y esperas originales. Los recursos se precargan en memoria."""
    def __init__(self):
        self.cpu, self.records, self.run, self.word, _ = message_clock(draw=True)
        self.segments = {}
        self.time = 0
        self.events = []
        self.cpu.mem_write(DS+0x6052, bytes(20))
        self.byte(0x44e3, 0)
        self.byte(0x4e00, 200)
        self.write(0x7756, 6)
        self.write(0x7732, 1)
        self.write(0x7740, 13)
        self.run(0xe4a, 0xe62)
        self.cpu.hook_add(UC_HOOK_CODE, self.load, begin=0x65b8, end=0x65b8)
        self.cpu.hook_add(UC_HOOK_CODE, self.dispatch, begin=0x6526, end=0x6526)

    def write(self, addr, value):
        self.cpu.mem_write(DS+addr, pack('<H', value & 0xffff))

    def byte(self, addr, value):
        self.cpu.mem_write(DS+addr, bytes([value]))

    def add(self, room, script, slot=0, pc=0):
        local = script>=200
        code = self.records[room, f"{'LS' if local else 'SC'}_{script:04}"][2][7 if local else 6:]
        segment = 0x4000+len(self.segments)*0x200
        require(len(code)<8192 and segment<0x5000, script)
        self.segments[script]=segment
        self.cpu.mem_write(segment*16,code)
        if slot:
            self.byte(0x6052+slot,2)
            self.byte(0x60b6+slot,2)
            self.write(0x60ca+2*slot,script)
            self.write(0x6002+4*slot,pc)
            self.write(0x6004+4*slot,0)

    def number(self):
        return self.word(0x60ca+2*(self.word(0x6000)&255))

    def load(self, cpu, *_):
        self.write(0x7704,0)
        self.write(0x7706,self.segments[self.number()])
        cpu.reg_write(UC_X86_REG_IP,0x65a6)

    def jump(self,pc):
        self.write(0x6f5a,pc)
        self.cpu.reg_write(UC_X86_REG_IP,0x652a)

    def dispatch(self,cpu,*_):
        slot=self.word(0x6000)&255
        n=self.number()
        pc=self.word(0x6f5a)-1
        self.events.append((self.time,n,pc))
        self.on_instruction(n,pc,0x6240+34*slot)

    def step(self):
        if self.time:
            self.write(0x2ed0,24)
            self.run(0x3e8,0x423)
        self.run(0x649c,0x64d7)
        self.time+=1

    def finished(self):
        return not any(self.cpu.mem_read(DS+0x6052,20))


# Saltos sobre cambios de traje, animación, texto o efectos que no alteran las esperas.
def times(room, script, start, end, skip):
    c=Clock()
    c.add(room,script,1,start)
    def visit(n,pc,base):
        if pc==end:
            c.jump(8191)
        elif pc in skip:
            c.jump(skip[pc])
    c.on_instruction=visit
    c.cpu.mem_write(0x40000+8191,b'\x80')
    for _ in range(250):
        c.step()
        if c.events[-1][2]==8191:
            return {pc:t for t,n,pc in c.events}
    raise AssertionError(c.events[-5:])


def trace(room,x,y,tx,ty,face,zone,direct=False,speed=(8,2)):
    o=prepare(x,y,face,room,zone,direct)
    c=o.cpu
    for addr,v in zip((0x4fc2,0x4ffe),speed): c.mem_write(o.DS+addr,pack('<H',v))
    if room==78:
        c.mem_write(0x43006,table(Original(),(255,144,100,101)))
        c.mem_write(o.DS+0x6fb2,pack('<HH',0,0x4300))
        c.mem_write(o.DS+0x38c4,pack('<H',32768))
    if speed==(16,4):
        from capas_marcha import costume
        paint=costume(o,105,face)
        c.mem_write(o.DS+0x6159,b'\x08')
        return order(o,tx,ty,paint,arrival=0)
    return order(o,tx,ty)



def arc(start,end,actor=1):
    """SC 131 y B81C. Se omiten el sorteo de pose y las operaciones de salida gráfica."""
    c=Clock()
    c.add(78,131,1,0x98)
    c.byte(0x4f78,85)
    c.byte(0x5be7+actor,85)
    c.byte(0x5be7+12,85)
    for a,(x,y) in ((actor,start),(12,end)):
        c.write(0x3d1a+2*a,x)
        c.write(0x3d8e+2*a,y)
    for i,value in enumerate((actor,*start,*end,5)):
        c.write(0x6262+2*i,value)
    c.write(0x38c2+2*actor,5)
    c.write(0x4fc0+2*actor,8)
    c.write(0x4ffc+2*actor,8)
    c.byte(0x228e+actor,0x28)
    c.byte(0x4e24+actor,2)
    for i,base in enumerate((0x1d86,0x6158,0x7250,0x44d6,0x728e),1):c.byte(base+actor,i)
    c.write(0x2fce,0x5100)
    c.write(0x5100,0)
    c.write(0x5102,0x4200)
    bx=next((ROOT/'src/salas').glob('*/LE/LF_0085/RO/BX'))
    c.cpu.mem_write(0x42000,bx.read_bytes()[6:])
    c.cpu.mem_write(0x40000+8191,b'\x80')
    def visit(n,pc,base):
        if pc==0x173:c.jump(8191)
        elif pc==0xb4:c.jump(0xd5)
        elif pc in (0x140,0x147):c.jump(0x14b)
    c.on_instruction=visit
    out=[]
    for i in range(128):
        c.step()
        if c.events[-1][2]==8191:return out
        c.byte(0x2e92,actor)
        c.run(0xb81c,0xb83d)
        out.append((c.word(0x3d1a+2*actor),c.word(0x3d8e+2*actor),c.word(0x38c2+2*actor)))
    raise AssertionError((start,end))

def chase():
    """Orden real de las esperas del padre. Cada hijo cede por su duración medida."""
    c=Clock()
    c.add(78,130,1,0x25)
    c.add(78,131)
    c.add(78,144)
    c.cpu.mem_write(0x40000+8191,b'\x80')
    stations={870:(206,147),872:(70,126)}
    periods={}
    sequence=[]
    def visit(n,pc,base):
        if n==130:
            if pc in (0x25,0x28,0x52,0x72,0x81,0x9d,0xbd,0xcd,0xe9):
                sequence.append((pc,c.time))
            if pc in (0x72,0xbd):c.jump({0x72:0x81,0xbd:0xcd}[pc])
            if pc==0xe9:c.jump(8191)
        elif n==131:
            if pc==0:
                def point(offset):
                    x,y=c.word(base+offset),c.word(base+offset+2)
                    return (x,y) if y else stations[x]
                periods[n]=c.time+len(arc(point(2),point(6)))
            if pc in (0,0xe9):
                c.jump(0xe8 if c.time<periods[n] else 0x17a)
        elif n==144:
            if pc==0:periods[n]=c.time+40
            if pc in (0,0x63):c.jump(0x62 if c.time<periods[n] else 0x6d)
    c.on_instruction=visit
    for _ in range(310):
        c.step()
        if c.events[-1][2]==8191:return sequence
    raise AssertionError(c.events[-8:])



def coins(number, first):
    """SC 2 y 122. La orden de marcha recibe los bytes de OC y se simula el registro del actor."""
    c=Clock()
    item=c.records[59,f'OC_{number:04d}'][2]
    targets=[int.from_bytes(item[i:i+2],'little') for i in (13,15)]
    face=item[17] & 3
    vm=prepare(297,106,0,59,7)
    require(project(vm,297,106)==(297,106,7),number)
    x,y,zone=project(vm,*targets)
    begin_order(vm,x,y,face)
    initial=vm.cpu.mem_read(DS+0x4dcf,1)[0]
    route=advance(vm)
    c.add(10,2,first,0x2d9)
    c.add(78,122,3-first,1)
    c.byte(0x4f78,59)
    c.byte(0x5be8,59)
    c.write(0x6240+34*first+6,1)
    c.write(0x6240+34*first+8,number)
    c.cpu.mem_write(0x40000+8191,b'\x80')
    c.cpu.mem_write(0x42000+8191,b'\x80')
    seen=[]
    def visit(n,pc,base):
        if n==2 and pc==0x2d9:
            c.byte(0x4dcf,initial)
            c.jump(0x2de)
        if n==2 and pc==0x2e2 or n==122 and pc==0x0b:
            seen.append((n,c.time))
            c.jump(8191)
    c.on_instruction=visit
    for _ in range(13):
        c.step()
        if seen:return seen,route
        c.byte(0x4dcf,route[min(c.time-1,len(route)-1)][4])
    raise AssertionError(c.events[-8:])

def camera(room,width,x,left):
    """Punto de partida explícito para no atribuir un paneo de carga a la rutina de seguimiento."""
    vm=Original()
    def w(addr,v):vm.cpu.mem_write(DS+addr,pack('<H',v))
    def read(addr):return int.from_bytes(vm.cpu.mem_read(DS+addr,2),'little')
    vm.run(0x981,0x98d)
    for addr,v in [(0x7752,160),(0x7764,0),(0x7766,0),(0x4f74,width//8),(0x7754,width-160),(0x4f78,room),(0x5be8,room),(0x3d1c,x),(0x394a,left//8),(0x21dc,160+left),(0x3950,160+left)]:w(addr,v)
    vm.cpu.mem_write(0x3f004,pack('<H',1))
    vm.cpu.reg_write(UC_X86_REG_SP,0xf000)
    vm.run(0x865e,0x86ea)
    before=read(0x21dc),read(0x3950),read(0x394a)*8
    vm.cpu.reg_write(UC_X86_REG_SP,0xf000)
    vm.run(0x1570,0x16fe)
    return before,(read(0x21dc),read(0x3950),read(0x394a)*8)

def captions():
    """SC 130 no cede al imprimir. A422 cuenta los glifos y 0423 descuenta el reloj."""
    cpu,records,run,word,glyphs=message_clock()
    for pc in (0x72,0xbd):
        data=records[78,'SC_0130'][2][6+pc:]
        label=data[11:].split(b'\0')[0]
        glyphs.clear()
        cpu.mem_write(DS+0x3e92,pack('<H',160))
        cpu.mem_write(DS+0x3246,b'\1')
        cpu.mem_write(DS+0x6156,b'\0')
        cpu.mem_write(DS+0x2fd2,label+b'\0\0')
        run(0xa422,0xa4f2)
        require(glyphs==label,(pc,label,glyphs))
        for n in range(1,33):
            cpu.reg_write(UC_X86_REG_DI,6)
            run(0x423,0x42f)
            if not word(0x5978):
                yield (len(label),n*3)
                break
        else:raise AssertionError(label)


def expected():
    # Las órdenes en la iglesia conservan la escala SA en cada zancada.
    for step in trace(78,-25,143,145,142,1,0):
        yield step[:2]
    # La traza lee la capa preparada al final del ciclo. El cuadro VGA
    # de ese ciclo muestra aún la anterior. Véase auditoria_final_boda.py.
    shown = -1
    for x,y,_,_,moving,(_,layers) in trace(78,341,143,-25,143,2,0,False,(16,4)):
        for _ in range(3):
            yield x,y,shown if moving else -1
        shown = layers[0][1]
    turn=order(prepare(172,101,3,78,0,True),172,101,arrival=2)
    require(len(turn)==3 and [frame[2] for frame in turn]==[0,2,2],turn)
    for i,step in enumerate(trace(78,145,142,145,110,3,0)[:10]):
        yield *step[:2],turn[min(i,len(turn)-1)][2]
    hero=trace(45,140,160,110,132,3,1,True)
    groom=trace(45,184,105,178,132,2,1)
    for a,b in zip(hero,groom,strict=True):
        yield *a[:2],*b[:2]
    street=times(35,213,0x19,0x6f,{0x19:0x1d,0x28:0x2c,0x30:0x34,0x3c:0x40,0x44:0x48,0x4e:0x51,0x5a:0x61,0x65:0x69})
    ls=Clock().records[35,'LS_0213'][2][7:]
    for pc in (0x19,0x28,0x30,0x3c,0x44,0x5d,0x65):
        require(ls[pc:pc+3]==bytes.fromhex('91 01 00'),pc)
        yield street[pc if pc!=0x5d else 0x5a],ls[pc+3]
    yield street[0x4e]*3,street[0x5a]*3,street[0x6f]*3,times(78,202,0,4,{})[4]*3
    points=[(206,147),(274,107),(70,126)]
    pairs=[(a,b) for a in points for b in points]+[((70,126),(179,19)),((179,19),(260,73)),((260,73),(206,147))]
    total=0
    for a,b in pairs:
        route=arc(a,b)
        total+=len(route)
        yield from route
    print(len(pairs),"trayectos del mapa,",total,"ciclos de posición y escala")
    stamps=dict(chase())
    yield tuple(stamps[pc]*3 for pc in (0x52,0x72,0x9d,0xbd,0xe9))
    ready=times(78,123,5,0x1f,{5:8,0xa:0xd,0x11:0x14,0x18:0x1b})
    launch=times(78,124,0x1c,0x7f,{0x1c:0x1f,0x24:0x37,0x3c:0x49,0x5d:0x6b,0x76:0x7d})
    drop=times(78,132,0x17,0x60,{0x27:0x2e,0x39:0x3d,0x41:0x45,0x50:0x54})
    yield ready[0x1f]*3, launch[0x7f]*3, *(3*drop[pc] for pc in (0x39,0x41,0x50,0x60))
    yield from captions()
    for room,width,x,left in ((59,640,297,120),(43,320,186,0),(32,344,190,0),(83,320,185,0)):
        yield (camera(room,width,x,left)[1][2],)
    # auditoria_final_camara.py comprueba el origen de carga, distinto de este caso artificial.
    require(camera(32,344,190,24)[1][2]==24,"otro borde inicial del callejón")
    for first in (1,2):
        got,route=coins(926,first)
        require(got==[(2,0)] and route[0][:2]==(297,106),got)
        got,route=coins(927,first)
        require(got==[(122,first-1)] and len(route)==11 and route[-1][:2]==(232,111),got)
    print("OC 926 y 927 en ambas asignaciones de ranuras, SC 122 interrumpe al empezar o al ciclo siguiente")


if __name__=="__main__":
    result=subprocess.check_output([sys.argv[1],"--cuarta-parte"],text=True).splitlines()
    for i,(ref,line) in enumerate(zip(expected(),result,strict=True),1):
        actual=tuple(map(int,line.split()))
        require(actual==ref,(i,"DOS",ref,"motor",actual))
    print("OK",len(result),"muestras de iglesia, calle, vuelos, reloj de reacción y reintentos")
