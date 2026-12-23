"""Contrasta SC 6, 7 y 11 y las entradas de las veinte variantes de LF 58.

Usa el BX de la copia local y la selección de zonas y desplazamientos de OC
cotejada por bosque.py. Se inicia la colocación tras resolver la puerta.
"""
import json
from struct import pack
from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_SP, UC_X86_REG_DI
from bloques import root,index_disks,require
from marcha import prepare,advance
from capas_marcha import prepare_costume
from ritmo_melee import Scheduler

source=json.loads((root/'game/rooms/0058.json').read_bytes())
woods=json.loads((root/'game/rooms/bosque.json').read_bytes())
disk=index_disks(root/'MONKEY')

def paths():
    for key,room in woods.items():
        rid=int(key)
        for ref in room['layers']:
            if ref['object'] in (666,668,669):
                if rid==209 and ref['object']==668:yield rid,ref,1
                else:yield rid,ref,1 if rid==207 and ref['object']==668 else 0

def pose(vm):
    return vm.read(0x3d1a),vm.read(0x3d8e),vm.cpu.mem_read(vm.DS+0x4e25,1)[0],vm.cpu.mem_read(vm.DS+0x4f55,1)[0]

def simulate(rid,layer,alt):
    room=woods[str(rid)]
    obj=next(o for o in source['objects'] if o['id']==layer['object'])
    x,y=[obj['approach'][i]+layer[c]-obj[c] for i,c in enumerate(('x','y'))]
    vm=prepare(0,0,0,58,255)
    cpu=vm.cpu
    prepare_costume(vm,1,0)
    active=set(room['areas'])
    if rid==207:active={5} if alt else {0,28}
    if rid==209 and not alt:active.discard(2)
    for i in range(len(source['areas'])):
        cpu.mem_write(0x42000+1+20*i+17,bytes([0 if i in active else 128]))
    for off,value in ((0x7732,1),(0x2268,0),(0x3fc8,x),(0x4054,y)):
        cpu.mem_write(vm.DS+off,pack('<H',value&65535))
    for off,value in ((0x4f55,255),(0x3109,255),(0x6233,1),(0x2ecf,1),(0x40df,obj['facing'])):
        cpu.mem_write(vm.DS+off,bytes([value]))
    cpu.reg_write(UC_X86_REG_BP,0xf000)
    cpu.reg_write(UC_X86_REG_SP,0xeff6)
    cpu.mem_write(0x3effa,pack('<hHH',-1,obj['id'],0))
    cpu.reg_write(UC_X86_REG_DI,65535)
    vm.run(0x7bba,0x7c29,limit=50000)
    start=pose(vm)
    # EN y los datos BX están en segmentos distintos. Mover temporalmente
    # la tabla de zonas deja el segmento 4200 libre para la ranura de guion.
    sched=Scheduler()
    sched.cpu.mem_write(sched.vm.DS,bytes(cpu.mem_read(vm.DS,65536)))
    sched.cpu.mem_write(0x46000,bytes(cpu.mem_read(0x42000,10000)))
    sched.word(0x5102,0x4600)
    sched.word(0x7730+113*2,obj['id'])
    en=disk[58,'EN'][2][6:]
    cycles=sched.run(en,0x979,len(en)-1)
    require(cycles==1,(rid,cycles))
    if obj['id'] in (668,669):
        first_pc=0x981 if obj['id']==669 else 0x99d
        require([t for pc,t,_ in sched.events if pc in (first_pc,first_pc+7,first_pc+14)]==[1,1,1],sched.events)
    first=pose(sched.vm)
    require(first==start,(rid,first,start))
    poses=[start]
    # La llamada de 046C al planificador precede a la de 04AE a B81C.
    # Al terminar EN se puede dar el primer paso en el mismo ciclo.
    if obj['id']!=666:
        sched.word(0x5102,0x4200)
        cpu.mem_write(vm.DS,bytes(sched.cpu.mem_read(sched.vm.DS,65536)))
        poses.extend(f[:4] for f in advance(vm))
    return poses


def reset():
    s=Scheduler()
    en,ex,clear=(disk[10,f'SC_{n:04}'][2][6:] for n in (6,7,11))
    def var(index):
        return s.number(0x7730+2*index)
    total=0
    for previous,entry in ((85,668),(212,669),(218,666),(28,0),(41,323),(38,0),(25,0),(73,0)):
        for verb in (1,3,8,9,10,11):
            for i,v in ((4,previous),(38,entry),(111,10),(107,verb),(108,333),(109,497),(110,130),(180,42)):
                s.word(0x7730+2*i,v)
            # Omitir el dibujo del mensaje de SC 7 y el dibujante de verbos SC 12.
            require(s.run(ex,0,5)==0 and var(101)==previous, ('procedencia',previous))
            require(s.run(clear,0,len(clear)-1)==0, 'SC 11')
            require([var(i) for i in (107,108,109,110,180)]==[10,0,0,0,65535],verb)
            require(s.run(en,6,11)==0 and var(113)==entry,('acceso',entry))
            total+=1
    print('SC 6, 7 y 11.',total,'restauraciones de verbo, objetos y procedencia.')


def compare(exe):
    import subprocess
    rows={}
    for line in subprocess.check_output([exe,'--bosque'],text=True).splitlines():
        room,obj,t,x,y,face,zone=map(int,line.split())
        slots=rows.setdefault((room,obj),[])
        require(t==len(slots),(room,obj,t))
        slots.append((x,y,face,zone))
    total=count=0
    for number,layer,alt in paths():
        key=number,layer['object']
        expected=simulate(number,layer,alt)
        actual=rows.pop(key)
        require(expected==actual,(key,expected,actual))
        total+=len(expected)
        count+=1
    require(not rows,rows)
    print(f'EN 58. {count} entradas y {total} posiciones con orientación y zona en 20 variantes.')


if __name__=='__main__':
    import sys
    reset()
    compare(sys.argv[1])
