"""Comprueba la salida VGA de LS 200 y cronometra los guiones del cable."""
from struct import pack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS,
                              UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_SS)
from analizar import ROOT, unpack
from bloques import index_disks, require

DS=0x197b0
BASE=0x40000

def verify():
    code,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    records=index_disks(ROOT/'MONKEY')
    script=records[48,'LS_0200'][2][7:]
    init=records[10,'SC_0001'][2][6:]
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,code)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    def word(offset,value):
        cpu.mem_write(DS+offset,pack('<H',value))
    def read(offset,n=2):
        return int.from_bytes(cpu.mem_read(DS+offset,n),'little')
    def run(start,stop):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=30000)
        require(cpu.reg_read(UC_X86_REG_IP)==stop,(hex(start),hex(cpu.reg_read(UC_X86_REG_IP))))
    # La ranura 1 apunta al bloque extraído, sin pasar por la carga de disco.
    def load(cpu,addr,size,user):
        word(0x7704,0)
        word(0x7706,BASE>>4)
        cpu.reg_write(UC_X86_REG_IP,0x65a6)
    cpu.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    def install(data,pc,number):
        cpu.mem_write(BASE,data)
        cpu.mem_write(DS+0x6052,bytes(20))
        cpu.mem_write(DS+0x6053,bytes([2]))
        cpu.mem_write(DS+0x60b7,bytes([2]))
        word(0x60cc,number)
        word(0x6006,pc)
        word(0x6008,0)
        cpu.mem_write(DS+0x606a,bytes(4))
        word(0x2098,0)
    word(0x7792,19)
    cpu.mem_write(DS+0x44e3,bytes([0]))
    require(init[0x760:0x765]==bytes.fromhex('1a13000600'),'ritmo habitual')
    interval=int.from_bytes(init[0x763:0x765],'little')
    word(0x7756,interval)
    # El bucle de espera vuelve a 03E8 si faltan pulsos. Probar ambos lados
    # del límite sin hacer depender la medida de la velocidad del anfitrión.
    for pulses in range(25):
        word(0x2ed0,pulses)
        cpu.emu_start(0x3e8,0x400,count=64)
        require((cpu.reg_read(UC_X86_REG_IP)==0x400)==(pulses==24),pulses)
    run(0xf322,0xf339)
    def dispatch():
        word(0x2ed0,interval*4)
        run(0x3e8,0x423)
        run(0x649c,0x64d7)

    # En el arranque VGA, LS 200 termina sin solicitar un cambio de paleta.
    install(script,0,200)
    dispatch()
    require(not (read(0x2098,1)&2) and read(0x6053,1)==0,'salida VGA')

    # F8 permite ensayar en la paleta VGA la secuencia omitida en partida.
    # Entrar en su primera orden de paleta y leer las 256 correspondencias
    # internas antes de que el controlador las envíe a la pantalla.
    install(script,0x1c,200)
    changes=[]
    for cycle in range(32):
        dispatch()
        require(read(0x6006)==[0x35,0x36,0x43,0x44][cycle%4],cycle)
        if read(0x2098,1)&2:
            changes.append(cycle)
            word(0x2098,0)
        expected = list(range(256))
        expected[10],expected[13] = (12,14) if cycle%4<2 else (14,12)
        require(cpu.mem_read(DS+0x36b2,512)==pack('<256H',*expected),cycle)
    require(changes==list(range(0,32,2)),changes)
    print('LS 200, salida VGA y diagnóstico.',len(changes),'cambios en 32 ciclos, pasos por fase:',(changes[1]-changes[0])*interval//2)

    # Parar en la siguiente orden, antes de tocar al actor o cargar recursos.
    def reached(cpu,addr,size,user):
        if read(0x6f5a)==end:cpu.emu_stop()
    cpu.hook_add(UC_HOOK_CODE,reached,begin=0x64fe,end=0x64fe)
    for number,start,end,cycles in [(200,0x34,0x36,2),(203,0xbe,0xc2,11),(203,0xef,0xf4,5),
                                   (204,0x71,0x79,8),(204,0xaa,0xab,1),(204,0xce,0xcf,1),
                                   (205,0x6f,0x70,1),(205,0x94,0x9c,8),(0,0x98,0x9a,2)]:
        data=records[48,f'LS_{number:04}'][2][7:] if number else records[48,'EN'][2][6:]
        install(data,start,number or 10002)
        for cycle in range(20):
            word(0x2ed0,interval*4)
            run(0x3e8,0x423)
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            cpu.emu_start(0x649c,0x64d7,count=30000)
            if cpu.reg_read(UC_X86_REG_IP)==0x64fe:break
            require(cpu.reg_read(UC_X86_REG_IP)==0x64d7,'despacho')
        require(cycle==cycles,(number,hex(start),cycle))
        print(number or 'EN',hex(start),cycle,'ciclos,',cycle*interval//2,'pasos')

if __name__=='__main__':verify()
