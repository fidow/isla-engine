"""Océano VGA. Camarote, alarma y llave desde OC 801 con la carga de LF 72.

Ejecutar con auditoria_final_barco.cpp compilado. La entrada de la
orden se fija en LS 202. Se omiten el ratón, la E/S, el repintado y las
operaciones de inventario de pickupObject, manteniendo su instante.
"""
import subprocess
import sys

from auditoria_final_camara import Scene
from contraste_final_navegante import actor, costume, DS, require, bit


# El 80 distingue el segundo orden de Uso en la sonda de Isla.
ORDERS = {8:(8,800,759), 80:(8,759,800), 10:(10,754,0), 11:(11,759,0)}


class Ship(Scene):
    def __init__(self, key):
        super().__init__(actors=True,exits=True,objects=True)
        self.on_deck = False
        self.changes = []
        self.segments[801] = 0x4000
        self.byte(0x6053,2)
        self.byte(0x60b7,1)
        self.write(0x60cc,801)
        self.write(0x6006,0x41)
        self.write(0x6008,0)
        self.cpu.mem_write(0x40000,self.records[77,'OC_0801'][2])
        self.add(10,2)
        self.add(72,202)
        self.common()
        for n in (7,18,19):
            self.bank(10,n)
        for n in (69,73,74):
            self.bank(77,n)
        for n in (200,201):
            self.bank(72,n)
        self.preload(72)
        # Al regresar por 754, su guion y EX 72 aún deben estar residentes.
        self.cpu.mem_write(0x60000,bytes(self.cpu.mem_read(0x50000,0x10000)))
        self.segments[754] = 0x6000
        actor(self,0,0,1)
        self.byte(0x3d35,51)
        for suit,addr in ((51,0x4c00),(56,0x4d00),(53,0x4e00),(54,0x7000),(32,0x7500)):
            self.cpu.mem_write(16*addr,costume(suit))
            self.write(0x5200+4*suit,0)
            self.write(0x5202+4*suit,addr)
        self.byte(0x5be8,77)
        self.write(0x3d1c,93)
        self.write(0x3d90,116)
        self.write(0x2fce,0x8000)
        self.start_view(77,480)
        self.segments[999] = 0x9e00
        self.cpu.mem_write(0x9e001,self.records[77,'EX'][2][6:])
        self.write(0x4f7a,1)
        self.write(0x4f7c,0)
        for var,value in ((30,7),(33,2),(35,18),(36,19),(163,2),(351,0)):
            self.write(0x7730+2*var,value)
        self.byte(0x456a+754,15)
        self.byte(0x456a+801,31)
        self.byte(0x456a+759,1 if key else 15)
        self.write(0x4fc2,8)
        self.write(0x4ffe,2)
        bit(self,357)

    def read(self, addr):
        return self.cpu.mem_read(DS+addr,1)[0]

    def trigger(self, order):
        # LS 202 toma el control en EN 72 y encadena SC 2 si no se usa el imán.
        require(self.read(0x6053)==0 and self.word(0x7730+2*33)==202, self.time)
        self.byte(0x6053,2)
        self.byte(0x60b7,2)
        self.write(0x60cc,202)
        self.write(0x6006,0)
        self.write(0x6008,0)
        for i,value in enumerate(ORDERS[order]):
            self.write(0x6262+2*i,value)

    def camera(self):
        center = self.word(0x21dc)&~7
        outside = not self.word(0x7752)<=center<=self.word(0x7754)
        self.run(0x1570,0x15a6 if outside else 0x16fe)
        return self.word(0x21dc),8*self.word(0x394a)

    def visit(self, n, pc, _):
        if n in (74,69) and pc==6:
            self.changes.append((self.time,n,self.read(0x3d35)))
        if n==754 and not self.on_deck:
            self.on_deck = True
            self.segments[999] = 0x6000
            self.preload(77)
            for script in (204,205):
                self.bank(77,script)
            self.cpu.mem_write(16*self.segments[201],self.records[77,'LS_0201'][2][7:])
        if self.on_deck:
            # Omitir sonido y rótulo de la otra puerta y las animaciones de fondo.
            if n==998:
                return {0x27:0x64,0x6d:0x70}.get(pc)
            if n==201 and pc==0x3c:
                return 0x6f
        else:
            if n==999 and pc==4:
                return 7  # stopSound en EX 77
            if n==202 and pc==0x95:
                return 0x98  # dejar a Isla la comprobación de inventario y recarga

    def capture(self, order, idle):
        out = []
        glow = 0
        for t in range(50):
            if t==idle:
                self.trigger(order)
            self.step()
            center,edge = self.camera()
            require((center,edge)==(160,0), (center,edge))
            frozen = any(self.read(0x6052+j)==130 and self.word(0x60ca+2*j)==73
                         for j in range(1,20))
            for pc,pose in ((0x2e,0),(0x17,6),(0xa,7)):
                if (t,73,pc) in self.trace:
                    glow = pose
            moving = self.read(0x4dcf)!=0
            out.append((self.word(0x7738),self.word(0x3d1c),self.word(0x3d90),
                        self.read(0x4e25),int(moving),edge,int(frozen),glow))
            if (t,201,0xd) in self.trace or (t,202,0x95) in self.trace or self.on_deck:
                break
            if moving:
                self.byte(0x2e92,1)
                self.run(0xb81c,0xb83d)
        require(t<49 and self.on_deck==(order==10), self.trace[-8:])
        changes = [(0,74,1),(0,69,51)]
        if order==10:
            changes += [(t,74,1),(t,69,51)]
            require(self.word(0x7730+2*33)==2 and self.word(0x7730+2*101)==72,
                    'EX 72 debe restaurar SC 2 y conservar la sala de origen')
        elif order==11:
            require((t,201,0x1e) in self.trace, 'alarma')
        else:
            require((t,202,0x95) in self.trace and (t,202,0x9b) in self.trace,'llave')
        require(self.changes==changes, self.changes)
        return out


def check(exe):
    cases = [(key,order,idle) for key,order in ((1,10),(0,10),(0,11),(0,8),(0,80))
             for idle in range(1,11)]
    commands = ''.join(f'{key} {order} {3*idle}\n' for key,order,idle in cases)
    reports = subprocess.check_output([exe],input=commands,text=True).split('-\n')
    require(reports.pop()=='' and len(reports)==len(cases), 'número de recorridos')
    total = 0
    for (key,order,idle),report in zip(cases,reports):
        reference = Ship(key).capture(order,idle)
        game = [tuple(map(int,row.split())) for row in report.splitlines()]
        for t,(actual,original) in enumerate(zip(game,reference)):
            require(actual==original,(key,order,idle,t,'Isla',actual,'VGA',original))
        require(len(game)==len(reference),(key,order,idle,len(game),len(reference)))
        if idle==10:
            print('Llave',key,'orden',order,'ciclos',len(reference)-idle-1,
                  'estado final',reference[-1])
        total += len(reference)
    print(len(cases),'recorridos y',total,'muestras iguales en sala, pies, rumbo, marcha,')
    print('cámara, congelación de SC 73 y pose del brillo, incluidas las órdenes durante la entrada')


if __name__ == '__main__':
    check(sys.argv[1])
