"""Cuarto del capitán. Comparación de sala, planos y transferencia final a A000.

Usa el RO de LF 7 y las rutinas VGA de la copia local. Se ejecutan las
órdenes del cofre en aislamiento, sin actores, cursor, panel ni audio.
"""
from collections import Counter
import subprocess
import sys
from struct import pack
from unicorn.x86_const import UC_X86_REG_SP
from bloques import require
from objetos_sueltos import Room,script


def blit(vm, corner=False):
    """E4C6 invalida franjas y EE1E presenta la página de la sala en A000."""
    def call(pc,*args):
        vm.cpu.reg_write(UC_X86_REG_SP,0xf000)
        vm.cpu.mem_write(0x3f000,pack('<'+'H'*(2+len(args)),0x7000,0,*args))
        vm._run(pc,0x7000,900000)

    if not corner:
        for off,value in ((0x768b,19),(0x3b98,0),(0x3b9c,144),(0x3b9e,320*144),
                          (0x5966,0x4604),(0x5968,0xf55)):
            vm.put(off,value)
        vm.cpu.mem_write(vm.ds+0x3ba1,b'\0')
        vm.cpu.mem_write(vm.ds+0x3ba3,bytes(80))
        vm.cpu.mem_write(vm.ds+0x44e3,b'\0')
        call(0xe4a,0)
        call(0xe4c6,0,0,319,0,144,0)
    else:
        vm.cpu.mem_write(vm.ds+0x3ba3,bytes([144])*40+bytes(40))
        call(0xe4c6,0,8,15,8,16,0)
        require(vm.byte(0x3ba4)==8 and vm.byte(0x3bcc)==16, 'filas de la segunda franja')
    call(0xee1e,0)
    return bytes(vm.cpu.mem_read(0xa0000,320*144))


def reload_cabin(vm):
    fresh=Room(7)
    for obj in vm.ids:
        for address,size in ((0x456a+obj,1),(0x228a+3*obj,3)):
            start=vm.ds+address
            fresh.cpu.mem_write(start,bytes(vm.cpu.mem_read(start,size)))
    fresh._run(0x3256,0x3560,250000)
    return fresh


def pickup_timing():
    """Cronometra OC 83 desde el primer texto. Intercepta las salidas a inventario y traje."""
    from cartelas_pueblo import clean, frame
    from reloj_pueblo import Clock, DS

    code=script(7,'OC_0083')
    require(code[0x8b:0x90]==bytes.fromhex('40 01 02 00 ff'), 'secuencia en modo 2')
    require(code[0xb2:0xb9]==bytes.fromhex('1a 13 82 01 00 ae 02'), 'bit 531 y espera')
    v=clean()
    frame(v,2)
    v.w(0x7762,255)
    v.w(0x1ff6,1)
    v.run(0xa4e,0xa54)

    class Chest(Clock):
        newest=0
        pose=3
        def dispatch(self,uc,*args):
            pc=self.word(0x6f5a)-1
            if pc in (0x90,0xc5):
                require(code[pc:pc+2]==b'\xd8\x0f',('protagonista',pc))
                v.w(0x536c,43)
                v.w(0x4ec2,0xffff)
                raw=code[pc+2:code.index(0,pc+2)]
                _,units,_=v.draw(raw,156,43,15,center=True)
                self.w(0x5978,units)
                self.cpu.mem_write(DS+0x4ddd,b'\1')
                self.w(0x7736,255)
            elif pc==0xb7:
                return  # Ejecutar la espera de mensaje del original.
            elif pc in (0xaf,0xdf):
                require(code[pc]==0x50,('recogida',pc))
                self.newest=int.from_bytes(code[pc+1:pc+3],'little')
            elif pc in (0xb9,0xc1):
                require(code[pc:pc+3]==b'\x91\x01\0',('gesto',pc))
                self.pose=code[pc+3]
            super().dispatch(uc,*args)

        def sample(self):
            return self.tick*3,self.newest,self.pose,3*((self.word(0x5978)+5)//6)

    c=Chest(7,'OC_0083',0x90)
    require(c.scripts[83]==code,'OC 83')
    c.end={(83,0xe2)}
    events=[]
    while not c.done and c.tick<100:
        c.cycle()
        events.append(c.sample())
    # El segundo mensaje sigue viéndose tras endCutscene. Solo avanza su contador.
    while c.word(0x5978) and c.tick<100:
        c.tick+=1
        c.w(0x2ed0,24)
        c.run(0x3e8,0x42f)
        events.append(c.sample())
    require([c.at(83,pc) for pc in (0xaf,0xb9,0xbd,0xc1,0xc5,0xdf,0xe2)]==
            [[0],[25],[25],[29],[29],[29],[29]],'momentos del baúl')
    require(len(events)==52 and events[0]==(0,91,3,72) and events[29]==(87,904,3,66)
            and events[-1]==(153,904,3,0),'frases y entrega')
    print('OC 83 · papel en 0 · gesto 11 en 75 · canela y reposo en 87 · fin de texto en 153')
    return events


def compare():
    vm=Room(7)
    require(vm.pos(91)==vm.pos(904)==(8,8), 'posición')
    # Armario abierto y baúl sacado del hueco. Los demás objetos se dejan
    # en su estado inicial para reproducir la misma composición en ambos.
    for obj,state in ((85,0x1f),(86,0x1f),(87,0x10)):
        vm.cpu.mem_write(vm.ds+0x456a+obj,bytes([state]))
    for name,pc in [('OC_0087',0x6d),('OC_0083',0x3f),('OC_0083',0x43)]:
        require(vm.dispatch(script(7,name),pc)==pc+4, (name,pc))
    before=vm.draw()
    orders=[85,86,87,84]
    require(vm.orders==orders and blit(vm)==before[0], 'baúl abierto')
    vm.pickup('OC_0083',0xaf,91)
    paper=vm.draw()
    require(vm.orders==[91]+orders and blit(vm,True)==paper[0], 'recogida del papel')
    vm.pickup('OC_0083',0xdf,904)
    both=vm.draw()
    require(vm.orders==[904,91]+orders and blit(vm)==both[0], 'recogida de la canela')
    require(paper==both and both[1:]==before[1:], 'superposición y planos')
    diff={i for i,(a,b) in enumerate(zip(before[0],both[0])) if a!=b}
    require(diff=={320*y+x for y in range(8,16) for x in range(8,16)}, 'zona afectada')
    require(Counter(before[0][i] for i in diff)=={126:61,92:3}, 'esquina del fondo')
    require({both[0][i] for i in diff}=={69} and vm.colors[207:210]==bytes([19,7,0]), 'color')
    fresh=reload_cabin(vm)
    require(fresh.draw()==both and blit(fresh)==both[0], 'volver con ambas piezas')
    require(vm.dispatch(script(14,'OC_0179'),0xb7)==0xbb and vm.state(91)==0x10,
            'quema del papel')
    fresh=reload_cabin(vm)
    require(fresh.draw()==both and blit(fresh)==both[0], 'volver tras quemar el papel')
    print('LF 7 · OI 91 y 904 · 64 píxeles de índice 69 en A000 · dos planos intactos')
    return before+paper+both


if __name__=='__main__':
    expected=compare()
    timing=pickup_timing()
    if len(sys.argv)>1:
        trace=subprocess.check_output([sys.argv[1],'--botin'],text=True)
        actual=[tuple(map(int,line.split())) for line in trace.splitlines()]
        require(actual==timing,'momento de las dos recogidas, gesto y texto')
        print('Isla Engine · 52 muestras de OC 83 coincidentes')
        trace=subprocess.check_output([sys.argv[1],'--camarote'])
        actual=tuple(bytes(map(int,line.split())) for line in trace.splitlines())
        require(actual==expected, 'fondo y dos planos del camarote en Isla Engine')
        print('Isla Engine · 3 estados de 46 080 índices y 2 × 5 760 bytes de planos coincidentes')
