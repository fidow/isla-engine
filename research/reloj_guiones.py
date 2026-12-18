"""Ensayo aislado del contador de espera de la edición DOS española."""
from struct import pack, unpack_from
from unicorn import Uc, UC_HOOK_CODE, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_SS,
                              UC_X86_REG_SP, UC_X86_REG_IP, UC_X86_REG_AX)
from analizar import ROOT, unpack
from bloques import index_disks, require

DS = 0x197b0
BASE = 0x40000

def verify():
    image,meta=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    records=index_disks(ROOT/'MONKEY')
    duel=records[88,'SC_0097'][2][6:]
    h=bytes.fromhex
    require(meta['entry']==0x14b78 and unpack_from('<H',image,0x14b86)[0]*16==DS,'segmento')
    # PIT. Tres variantes incrementan por pulso y AdLib una vez cada dos.
    for pc,divisor in [(0x11467,5041),(0x11bc4,5041),(0x1380c,5041),(0x129b6,2521)]:
        require(image[pc:pc+13]==h('b0 b6 e643 b8')+pack('<H',divisor)+h('e640 8ac4 e640'),hex(pc))
    for pc in (0x114b1,0x11c39,0x1389c,0x12d56):
        require(image[pc:pc+5]==h('26 ff06 d02e'),hex(pc))
    require(image[0x12d47:0x12d52]==h('fe0e a503 7513 c606 a503 02'),'división de AdLib')
    require(image[0x3e8:0x3f0]==h('8b3e d02e d1ef d1ef'),'cuatro pulsos')
    require(image[0x3fa:0x400]==h('393e 5677 77e8'),'Var 19')
    require(image[0x46a:0x46f]==h('900e e82d60'),'despacho posterior al reloj')
    require(image[0x6ca4:0x6cbb]==h('56 be0100 eb01 46 83fe14 7d0c 80bc526000 75f3 8bc6 5e cb'),'primera ranura libre')
    require(records[10,'SC_0001'][2][6+0x760:6+0x765]==h('1a13000600'),'ritmo habitual')
    require(duel[:10]==h('9a02401300 1a13000a00'),'ritmo SC 97')
    require(duel[0x14a:0x153]==h('2e1e0000 9a13000240'),'espera antes de restaurar')
    pier=records[83,'SC_0062'][2][6:]
    require(pier[0x46:0x4a]==h('2e780000'),'espera SC 62')
    for start,count in [(0xbb,2),(0x11f,1),(0x1a1,5),(0x1bb,4),(0x1c3,25)]:
        require(pier[start:start+count]==bytes([0x80])*count,hex(start))
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,image)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    def run(start,stop):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=5000)
        require(cpu.reg_read(UC_X86_REG_IP)==stop,(hex(start),hex(cpu.reg_read(UC_X86_REG_IP))))
    def read(offset,n=2):
        return int.from_bytes(cpu.mem_read(DS+offset,n),'little')
    def word(offset,value):
        cpu.mem_write(DS+offset,pack('<H',value))
    child=records[88,'SC_0098'][2][6:]
    def slot(i,number):
        cpu.mem_write(DS+0x6052+i,b'\x02')
        cpu.mem_write(DS+0x60b6+i,b'\x02')
        word(0x60ca+2*i,number)
    # Los guiones ya están en memoria. Sustituir solo el acceso al recurso.
    def load_script(cpu,addr,size,user):
        i=read(0x6000,1)
        word(0x7704,0)
        word(0x7706,(BASE>>4)+0x200*i)
        cpu.reg_write(UC_X86_REG_IP,0x65a6) # retf
    cpu.hook_add(UC_HOOK_CODE,load_script,begin=0x65b8,end=0x65b8)
    cpu.mem_write(DS+0x6052,bytes(20))
    hits=[]
    # El manejador ha leído el índice. Registrar sin acceder a la tarjeta.
    def sound(cpu,addr,size,user):
        hits.append((tick,cpu.reg_read(UC_X86_REG_AX)))
        cpu.reg_write(UC_X86_REG_IP,0x8147)
    cpu.hook_add(UC_HOOK_CODE,sound,begin=0x813f,end=0x813f)
    cpu.mem_write(DS+0x44e3,b'\x00')
    def install(i,number,s,pc):
        slot(i,number)
        cpu.mem_write(BASE+i*8192,s)
        word(0x6002+4*i,pc)
        word(0x6004+4*i,0)
        cpu.mem_write(DS+0x6066+4*i,bytes(4))

    def countdown(i,units,interval):
        state=0x6052+i
        counter=0x6066+4*i
        require(read(state,1)==1 and read(counter,4)==units,('inicio',units))
        word(0x7756,interval)
        observed=[units]
        for n in range(1,64):
            # Intervalo exacto, sin ralentización ni avance rápido.
            word(0x2ed0,interval*4)
            run(0x3e8,0x423)
            observed.append(read(counter,4))
            if read(state,1)==2:break
        require(observed==list(range(units,-1,-interval))+[0] and read(state,1)==2,observed)
        print('delay',units,'intervalo',interval,'ciclos',n,'contador',observed)

    # El primer ciclo incluye la espera de SC 97 por el último intercambio y la primera
    # llamada de sonido de SC 98. Se omite la preparación de poses.
    for parent,actor in [(1,2),(2,1)]:
        cpu.mem_write(DS+0x6052,bytes(20))
        hits.clear()
        install(parent,97,duel,0x140)
        install(actor,98,child,0x20d)
        cpu.mem_write(DS+0x544c,pack('<I',0xa943de35))
        cpu.mem_write(DS+0x5564,pack('<I',0x37a9ed27))
        for tick in range(9):
            run(0x649c,0x64d7)
            if read(0x6052+parent,1)==1:break
        require(tick==(7 if parent<actor else 6) and read(0x6052+actor,1)==0,'orden')
        require(hits==list(enumerate((38,41,41,38,40,40))),hits)
        print('SC 97 y 98 en ranuras',parent,actor,'sonidos',hits,'espera desde ciclo',tick)
        countdown(parent,30,10)

    cpu.mem_write(DS+0x6052,bytes(20))
    install(1,62,pier,0x46)
    run(0x649c,0x64d7)
    countdown(1,120,6)

    lesson=records[43,'SC_0057'][2][6:]
    require(lesson[0x10ac:0x10b1]==bytes([0x80])*5,'desenvainar')
    for pc in (0x10db,0x10fb,0x11ca,0x11e0,0x13ef,0x1469,0x14b1):
        extra=int(pc==0x14b1)
        end=pc+10+extra
        for parent,actor in [(1,2),(2,1)]:
            cpu.mem_write(DS+0x6052,bytes(20))
            hits.clear()
            # Detener el padre al alcanzar la instrucción siguiente.
            install(parent,57,lesson[:end]+bytes([0x80]),pc)
            install(actor,98,child,0x20d)
            for tick in range(10):
                run(0x649c,0x64d7)
                if read(0x6002+4*parent)==end+1:break
            require(tick==(7 if parent<actor else 6)+extra,(hex(pc),tick))
            require([t for t,s in hits]==list(range(6)) and all(38<=s<=41 for t,s in hits),hits)
            print('SC 57',hex(pc),'ranuras',parent,actor,'ciclos',tick)

if __name__=='__main__':verify()
