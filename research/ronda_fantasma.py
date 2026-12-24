"""Contrasta la ronda de OC 803 y la alarma de LS 201 con la edición VGA.

El planificador ejecuta las esperas, los saltos y los sorteos. Las marchas
y el texto se miden por separado y se avisa al planificador de su final.
Los actores de prueba empiezan en las posiciones de interés de cada sala.
"""
import sys
from functools import lru_cache
from struct import pack,unpack_from
from unicorn.x86_const import UC_X86_REG_SP

from dialogos_fantasma import Clock, DS, require, reading, message
from marcha import prepare, order
from sonda_cuevas import project
from tiempos_cuevas import compare


def actor_start(clock,room,*actors):
    clock.write(0x7738,room)
    clock.byte(0x4f78,room)
    clock.write(0x7736,0)
    for i in actors:
        clock.byte(0x5be7+i,room)
        clock.byte(0x4dce+i,0)
    clock.cpu.mem_write(0x40000+8191,b'\x80')


def place(vm,oc):
    """AC42 con el actor auxiliar en la primera ranura, antes de la orden de marcha."""
    x,y=unpack_from('<HH',oc,13)
    cpu=vm.cpu
    cpu.mem_write(vm.DS+0x2e92,b'\x01')
    cpu.mem_write(vm.DS+0x40df,bytes([oc[17]&3]))
    cpu.mem_write(vm.DS+0x3fc8,pack('<h',x))
    cpu.mem_write(vm.DS+0x4054,pack('<h',y))
    cpu.mem_write(0x3f000,pack('<HHH',0x7000,0,1))
    cpu.reg_write(UC_X86_REG_SP,0xf000)
    vm.run(0xac42,0x7000,limit=50000)
    return vm.read(0x563a),vm.read(0x59e2),cpu.mem_read(vm.DS+0x2283,1)[0]


def deck():
    c=Clock()
    oc=c.records[77,'OC_0803'][2]
    # Se utiliza una ranura local para alojar OC 803 y sus esperas.
    c.add(77,201,1,0x66)
    init=c.records[77,'LS_0201'][2][7:]
    require(init[0x29:0x3c]==bytes.fromhex('5d0600019600019400ff2d064d010623018800'), 'actor 6')
    require(oc[0x11a:0x11e]==bytes.fromhex('36062303'), 'walkActorToObject 803')
    require(oc[0x128:0x12c]==bytes.fromhex('07220300'), 'retirar 802')
    require(oc[0x13e:0x146]==bytes.fromhex('0aceff1a3d810100'), 'LS 206 y bit 317')
    c.cpu.mem_write(0x40000,oc)
    actor_start(c,77,6)
    vm=prepare(291,136,1,77,255,True)
    door=place(vm,oc)
    require(door==(421,113,1),door)
    commands={0x111:(410,136,255,0x117),0x11a:(*door,0x11e),
              0x12c:(410,136,255,0x132),0x135:(291,136,255,0x13b)}
    lines=[0x66,0x78,0x8b,0x9f,0xb4,0xca,0xe1,0xfc]
    stops={0x121:0x124,0x128:0x12c,0x13e:0x141,0x146:0x15b,0x15b:8191}
    guard=(291,136,1)
    walk={}
    text_end=active=0
    ajar=True
    def visit(_,pc,base):
        nonlocal ajar,text_end,active
        if pc in lines:
            active=lines.index(pc)+1
            if pc>=0xe1:
                raw=message(c.records,77,'OC_0803',pc)
                text_end=c.time+reading(raw,281 if pc==0xe1 else 131)//3
                c.write(0x7736,1)
            c.jump(oc.index(0,pc+(10 if pc<0xfc else 3))+1)
        elif pc in commands:
            x,y,f,end=commands[pc]
            if pc!=0x11a:
                require(unpack_from('<BBHH',oc,pc)==(0x1e,6,x,y),('OC 803',pc))
            frames=order(vm,x,y,arrival=f)
            for i,frame in enumerate(frames,1):
                walk[c.time+i]=frame
            c.byte(0x4dd4,1)
            c.jump(end)
        elif pc in stops:
            if pc==0x128:ajar=False
            c.jump(stops[pc])
    c.on_instruction=visit
    for _ in range(120):
        if c.time in walk:
            frame=walk[c.time]
            guard=frame[:3]
            c.byte(0x4dd4,frame[4])
        if c.time==text_end:
            active=0
            c.write(0x7736,0)
        c.step()
        done=c.events[-1][2]==8191
        yield ((c.time-1)*3,*guard,int(ajar),active,int(done))
        if done:return
    raise AssertionError(c.events[-5:])


def idle():
    c=Clock()
    c.add(77,206,1)
    actor_start(c,77,6)
    pose=age=0
    def visit(_,pc,base):
        nonlocal pose,age
        if pc in (0x00,0x07):
            pose=c.records[77,'LS_0206'][2][7+pc+2]
            age=0
            c.jump(pc+3)
    c.on_instruction=visit
    for _ in range(81):
        c.step()
        yield ((c.time-1)*3,pose,age)
        age+=1


@lru_cache(None)
def cabin_paths():
    def route(start,target,face):
        x,y,zone=project(prepare(*start,face,72,0),*start)
        vm=prepare(x,y,face,72,zone)
        return order(vm,*target)
    return {0x1e:(1,route((179,116),(250,116),0),0x25),
            0x10e:(9,route((121,116),(175,116),1),0x114),
            0x125:(9,route((175,116),(121,116),1),0x12b)}

@lru_cache(None)
def cabin_reading(pc):
    return reading(message(Clock().records,72,'LS_0201',pc),121 if pc<0x10c else 175)//3


def cabin(initial):
    c=Clock()
    c.add(72,201,1,0x1e)
    script=c.records[72,'LS_0201'][2][7:]
    actor_start(c,72,1,9)
    require(script[0x1e:0x25]==bytes.fromhex('9e0100fa007400'),'retirada a 250')
    for pc,x in ((0x10e,175),(0x125,121)):
        require(unpack_from('<BBHH',script,pc)==(0x1e,9,x,116),pc)
    regs=(0x544c,0x5564)
    for addr,value in zip(regs,initial):
        c.cpu.mem_write(DS+addr,pack('<I', value))
    paths=cabin_paths()
    lines=(0x48,0x6f,0xba,0xea,0x14b,0x168,0x1a0,0x1d2)
    positions={1:(179,116,0),9:(121,116,1)}
    motions={}
    text_end=active=0
    busy=True
    def visit(_,pc,base):
        nonlocal text_end,active,busy
        if pc in lines:
            active=lines.index(pc)+1
            text_end=c.time+cabin_reading(pc)
            c.write(0x7736,1)
            c.jump(script.index(0,pc+3)+1)
        elif pc in paths:
            actor,frames,end=paths[pc]
            for i,frame in enumerate(frames,1):
                motions.setdefault(c.time+i,[]).append((actor,frame))
            c.byte(0x4dce+actor,1)
            c.jump(end)
        elif pc in (0x118,0x1f0):
            actor=1 if pc==0x118 else 9
            positions[actor]=(*positions[actor][:2],0)
            c.jump(0x11c if actor==1 else 0x1f3)
        elif pc==0x1f5:
            busy=False
            c.jump(8191)
    c.on_instruction=visit
    for _ in range(150):
        for actor,frame in motions.get(c.time,[]):
            positions[actor]=frame[:3]
            c.byte(0x4dce+actor,frame[4])
        if c.time==text_end:
            active=0
            c.write(0x7736,0)
        if busy:c.step()
        else:c.time+=1
        random=[unpack_from('<I',c.cpu.mem_read(DS+a,4))[0] for a in regs]
        yield ((c.time-1)*3,*positions[1],*positions[9],active,int(busy),*random)
        if not busy and not active:return
    raise AssertionError(c.events[-5:])


def verify(exe):
    print(compare(exe,'patrol',deck()), 'muestras de la ronda de OC 803')
    print(compare(exe,'deckIdle',idle()), 'muestras de reposo de LS 206')
    cases=set()
    # Bits que separan las cuatro salidas del primer sorteo y las del segundo.
    # El valor elegido se obtiene al ejecutar LS 201, no se inyecta en el guion.
    total=0
    for i in range(4):
        for j in range(4):
            seed=1+64*i+0x10000000*j,8
            rows=list(cabin(seed))
            total+=compare(exe,f'cabin {seed[0]} {seed[1]}',rows)
            cases.add((rows[3][7],rows[-2][7]))
    require(cases=={(i,j) for i in range(1,5) for j in range(5,9)},cases)
    print(total,'muestras del camarote en',len(cases),'pares de frases')

if __name__=='__main__':
    verify(sys.argv[1])
