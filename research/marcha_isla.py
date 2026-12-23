"""Órdenes y posiciones del mono, las dos aves y Herman. Usa la copia local y reloj_isla.cpp."""
from collections import deque
from struct import pack
import json
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_SP
from marcha import ROOT, prepare, order, require
from reloj_mirador import DS, message_clock


def actor(p, face, room, speed, direct=False):
    vm = prepare(*p,face,room,0)
    for addr,value in ((0x4fc2,speed[0]),(0x4ffe,speed[1]),(0x4fe4,24),(0x4fe6,24)):
        vm.cpu.mem_write(vm.DS+addr,pack('<H',value))
    if direct:
        for cls in (150,149):
            vm.cpu.reg_write(UC_X86_REG_SI,1)
            vm.cpu.reg_write(UC_X86_REG_DI,cls)
            vm.run(0x9a58,0x9aa9)
    return vm


def turn(vm,p,face,goal):
    if face == goal:
        return []
    return [step[2] for step in order(vm,*p,arrival=goal)]


def monkey():
    _,records,_,_,_ = message_clock()
    en = records[21,'EN'][2][6:]
    require(en[0x43:0x58] == bytes.fromhex('13 02 01 06 04 08 02 12 18 ff 93 01 00 01 01 04 08 02 12 18 ff'),
            'anchos y velocidades de LF 21')
    code = records[10,'SC_0002'][2][6:]
    require(code[0xc3]==255,'distancia de SC 2')
    ape = (214,106)
    for face in range(4):
        for other in range(4):
            for x in (89,260):
                hero = (x,101)
                vm = actor(hero,face,21,(8,2))
                m = actor(ape,other,21,(8,2))
                for a,v in ((0x3d1e,ape[0]),(0x3d92,ape[1])):
                    vm.cpu.mem_write(vm.DS+a,pack('<H',v))
                # walkActorToActor con el ancho implícito. La rutina proyecta la meta.
                vm.cpu.reg_write(UC_X86_REG_SI,1)
                vm.cpu.reg_write(UC_X86_REG_DI,2)
                vm.cpu.reg_write(UC_X86_REG_BP,0xe000)
                vm.cpu.reg_write(UC_X86_REG_SP,0xd000)
                vm.run(0x8281,0x82e6)
                target = vm.read(0x563a),vm.read(0x59e2)
                require(target==(214+(36 if x>214 else -36),106),target)
                facing = int(x>214)
                frames = []
                turn_ape = turn(m,ape,other,facing)
                for orientation in [other]+turn_ape[:-1] if turn_ape else []:
                    frames.append((*hero,face,orientation,0,0))
                frames.append((*hero,face,facing,8,0))
                for px,py,angle,*_ in order(vm,*target):
                    frames.append((px,py,angle,facing,8,0))
                for rotation in turn(vm,target,angle,1-facing):
                    frames.append((*target,rotation,facing,8,0))
                frames[-1] = (*frames[-1][:4],9,1)
                for tick,sample in enumerate(frames):
                    yield 'mono', (x,face,other,tick*3,*sample)
    vm = actor(ape,0,21,(8,2))
    yield 'arbol',(0,*ape,0)
    for tick,step in enumerate(order(vm,73,103),1):
        yield 'arbol',(tick*3,*step[:3])


def birds():
    cpu,records,run,word,_ = message_clock()
    code = records[20,'SC_0045'][2][6:]
    cpu.mem_write(0x40000,code)
    run(0xe4a,0xe62)

    def w(addr,value):
        cpu.mem_write(DS+addr,pack('<H',value))

    def execute(start,end):
        pc = start
        for _ in range(90):
            cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
            run(0x64fe,0x652a)
            pc = word(0x6f5a)
            if pc==end:
                return
        raise ValueError(pc)

    # Dos ranuras conservan las variables locales. Las llamadas se intercalan
    # por orden de actor con una sola pareja de registros de azar.
    w(0x7740,13)
    for room in (20,11,15,80,130,131,132):
        if room==130:
            cpu.mem_write(0x40000,records[21,'EN'][2][6:])
            w(0x6000,0)
            execute(0x2f,0x33)
            cpu.mem_write(0x40000,code)
        physical = 1 if room>=130 else room
        width = json.loads((ROOT/f'game/rooms/{physical:04}.json').read_bytes())['width']
        w(0x7738,room)
        w(0x4f78,room)
        paths=[deque(),deque()]
        positions=[None,None]
        destinations=[None,None]
        walkers=[None,None]
        for tick in range(0,721,3):
            w(0x7734,min(160 if tick<360 else 450,width-160))
            for i in range(2):
                n = 3+i
                w(0x6000,i)
                local = 0x6240+34*i
                w(local,n)
                cpu.mem_write(DS+0x5be7+n,bytes([room]))
                if not tick:
                    execute(0x2a,0xfb)
                    start = word(local+2),word(local+4)
                    positions[i]=(*start,2)
                    walkers[i]=actor(start,2,physical,(1,1),True)
                else:
                    positions[i]=paths[i].popleft()
                    if paths[i]:
                        continue
                x,y,_=positions[i]
                w(0x3d1a+2*n,x)
                w(0x3d8e+2*n,y)
                for _ in range(20):
                    execute(0x107,0x1a5)
                    dest = word(local+2),word(local+4)
                    if dest!=(x,y):
                        break
                else:
                    raise ValueError('SC 45 no eligió otra meta')
                destinations[i]=dest
                paths[i].extend(frame[:3] for frame in order(walkers[i],*dest))
            state = tuple(int.from_bytes(cpu.mem_read(DS+a,4),'little') for a in (0x544c,0x5564))
            for i in range(2):
                yield 'aves',(room,tick,i,*positions[i],*destinations[i],*state)


def herman():
    from sonda_cuevas import project
    def leg(room, pos, face, dest, number):
        vm = actor(pos,face,room,(8,2))
        if room == 80:
            vm.cpu.mem_write(vm.DS+0x2e92,b'\1')
            x,y,zone = project(vm,*pos)
            pos = x,y
            for addr in (0x4f55,0x3109,0x3123):
                vm.cpu.mem_write(vm.DS+addr,bytes([zone]))
            for addr,value in ((0x3d1c,x),(0x3d90,y)):
                vm.cpu.mem_write(vm.DS+addr,pack('<H',value))
        else:
            for cls in (150,148):
                vm.cpu.reg_write(UC_X86_REG_SI,1)
                vm.cpu.reg_write(UC_X86_REG_DI,cls)
                vm.run(0x9a58,0x9aa9)
        vm.cpu.mem_write(vm.DS+0x38c4,pack('<H',140 if room==11 else 255))
        yield 'herman',(number,0,*pos,face)
        for t,frame in enumerate(order(vm,*dest),1):
            yield 'herman',(number,t*3,*frame[:3])
        return frame[2]
    for route,(a,b) in enumerate((((179,129),(174,128)),((211,127),(201,127)))):
        yield from leg(80,(319,123),0,a,route*3)
        yield from leg(80,a,1-route,b,route*3+1)
        yield from leg(80,b,1-route,(319,123),route*3+2)
    for room,p,q,id in ((11,(120,165),(120,141),6),(40,(154,190),(152,132),8)):
        face = yield from leg(room,p,2,q,id)
        yield from leg(room,q,face,p,id+1)


def compare(exe,key,source):
    out = subprocess.check_output([exe,'--'+key],text=True).splitlines()
    for (name,expected),line in zip(source(),out,strict=True):
        label,*values = line.split()
        require(label==name and tuple(map(int,values))==expected,(name, expected,line))
    print('OK',key,len(out),'muestras')


if __name__=='__main__':
    compare(sys.argv[1],'mono',monkey)
    compare(sys.argv[1],'aves',birds)
    compare(sys.argv[1],'herman',herman)
