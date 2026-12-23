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
    return before+both


if __name__=='__main__':
    expected=compare()
    if len(sys.argv)>1:
        trace=subprocess.check_output([sys.argv[1],'--camarote'])
        actual=tuple(bytes(map(int,line.split())) for line in trace.splitlines())
        require(actual==expected, 'fondo y dos planos del camarote en Isla Engine')
        print('Isla Engine · 2 estados de 46 080 índices y 2 × 5 760 bytes de planos coincidentes')
