"""Compara el tramo de las cuevas con la copia local. Véase fidelidad/finales.md."""
import json
from struct import unpack,pack
import sys
import subprocess
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_SP
from bloques import transform,children
from capas_marcha import atlas,costume
from tiempos_final import Clock, DS, times, prepare,project,order
from detalles_laberinto import details
from sonda_cuevas import trial, table, Original, ROOT, require


def samples():
    pieces=json.loads((ROOT/'game/rooms/laberinto.json').read_bytes())
    objects={obj['id']:obj for obj in json.loads((ROOT/'game/rooms/0039.json').read_bytes())['objects']}
    data=details()
    sa=next((ROOT/'src/salas').glob('*/LE/LF_0039/RO/SA')).read_bytes()
    scales=[table(Original(),unpack('<4H',sa[i:i+8])) for i in (6,14)]
    for left,a in enumerate(pieces[:10],1):
        for right,b in enumerate(pieces[10:],11):
            if a['group']!=b['group']:continue
            active={0,1,3,*a['areas'],*b['areas']}
            for p,piece in [(left,a),(right,b)]:
                for n,x,y in piece['layers']:
                    if n not in data:continue
                    o=objects[n]
                    at_cursor=n in piece.get('walkToCursor',[])
                    center=(x+o['width']//2,y+o['height']//2)
                    dx,dy=o['approach']
                    approach=x+dx,y+dy
                    face=255 if at_cursor else o['facing']
                    target=center if at_cursor else approach
                    for start in [target, (43,114) if p<11 else (600,110)]:
                        sample=trial(active,scales,start,target,face,0,(8,2),probe=False)
                        px,py,zone=sample['target']
                        frames=sample['frames']
                        tx,ty,turned=frames[-1][:3]
                        near=int(at_cursor or max(abs(px-tx),abs(py-ty))<=16)
                        yield (left,right,n,*sample['start'],*center,*target,face),(px,py,tx,ty,turned,len(frames),near)



def handoff(parent):
    c=Clock()
    c.add(25,137,parent,0xbe1)
    c.add(86,201)
    c.cpu.mem_write(0x40000+8191,b'\x80')
    result=[]
    def visit(n,pc,base):
        if n==137 and pc in (0xbf5,0xc00):
            result.append((pc,c.time))
            c.jump(0xbfc if pc==0xbf5 else 8191)
        if n==201 and pc in (0x4e,0x60):
            result.append((c.word(base+4),c.time))
            c.jump(0x55 if pc==0x4e else 0x67)
    c.on_instruction=visit
    for _ in range(60):
        c.step()
        if c.events[-1][2]==8191:return result
    raise AssertionError(c.events[-8:])


def original_search(repeated):
    c=Clock()
    c.add(25,107,1,0xfe)
    c.cpu.mem_write(0x40000+8191,b'\x80')
    frames=[]
    skip={0xfe:0x104,0x104:0x108,0x10c:0x162,0x162:0x166,0x16a:0x1bd if repeated else 0x174,
          0x174:0x1b9,0x1bd:0x1c1,0x1c1:0x1c3,0x1c7:0x1cb,0x1cb:0x1cf,0x1d8:0x1dc,
          0x1dc:0x1de,0x1ec:0x1f0,0x1f0:0x1f4,0x1f8:0x20a,0x20a:8191}
    def visit(s,pc,base):
        if pc in skip:
            frames.append((pc,c.time))
            c.jump(skip[pc])
    c.on_instruction=visit
    for _ in range(90):
        c.step()
        if c.events[-1][2]==8191:return frames
    raise AssertionError(c.events[-5:])

def key_move():
    c=Clock()
    c.add(72,202,1,0x45)
    c.cpu.mem_write(0x40000+8191,b'\x80')
    frames=[]
    def visit(s,pc,base):
        if pc in (0x4a,0x51,0x58,0x5f,0x7a,0x95):
            source=c.records[72,'LS_0202'][2][7:]
            x,y=(c.word(base+8),c.word(base+10)) if pc>=0x7a else unpack('<HH',source[pc+2:pc+6])
            frames.append((x,y,c.time))
            c.jump(8191 if pc==0x95 else pc+6)
    c.on_instruction=visit
    for _ in range(32):
        c.step()
        if c.events[-1][2]==8191:return frames
    raise AssertionError(c.events[-5:])


def original_eyes(mode, cycles, focus, state):
    """LS 200 y 201. El guion padre solo aporta su presencia y Var[105]."""
    c=Clock()
    for addr,value in zip((0x544c,0x5564),state):
        c.cpu.mem_write(DS+addr,pack('<I',value))
    if mode:
        c.add(25,mode,1)
        c.cpu.mem_write(0x40000,b'\x80\x18\xfc\xff')  # cesión, bucle
    c.add(86,200,1+int(bool(mode)))
    c.add(86,201)
    layers=[877,882]
    fixed=False
    def visit(s,pc,base):
        nonlocal fixed
        if s==201 and pc in (0x17,0x29,0x4e,0x60):
            layers[int(pc in (0x29,0x60))]=c.word(base+4)
            c.jump(pc+7)
        if s==200 and pc==0x84:fixed=True
    c.on_instruction=visit
    for _ in range(cycles):
        if focus==c.time:c.write(0x7730+105*2,1)
        c.step()
        require(layers[0]+5==layers[1],layers)
        regs=[unpack('<I',c.cpu.mem_read(DS+a,4))[0] for a in (0x544c,0x5564)]
        for _ in range(3):yield (layers[0]-873,int(fixed),*regs)


def lights():
    c=Clock()
    c.add(65,169,1);c.add(65,170,2)
    palette=list(range(256))
    def visit(s,pc,base):
        op=c.records[65,f'SC_{s:04}'][2][6+pc:12+pc]
        if op[:2]==b'\x33\x04':
            src,dest=unpack('<HH',op[2:])
            palette[dest]=palette[src]
            c.jump(pc+6)
    c.on_instruction=visit
    for _ in range(24):
        c.step()
        for _ in range(3):yield tuple(palette[n] for n in (3,2,10,1,9,11))


def bob():
    rest=times(70,202,0,0x13,{0:3,7:10})
    for start,pc,after,end in [(0x48,0x48,0x4b,0x54),(0x205,0x20a,0x212,0x21b),
                               (0x258,0x258,0x260,0x269),(0x314,0x314,0x317,0x320),
                               (0x930,0x930,0x938,0x941),(0xa24,0xa24,0xa2c,0xa35)]:
        gesture=times(70,204,start,end,{pc:after})
        require(gesture[end]-gesture[pc]==9,gesture)
        if start in (0x48,0x205):
            for tick in range(43):
                cycle=tick//3
                yield (cycle-gesture[pc] if gesture[pc]<=cycle<gesture[end] else -1,)
    yield (rest[7]*3,(rest[0x13]-rest[7])*3)


def permit():
    # SC 137 arranca antes que el hijo LS 201 en el orden de entrada.
    early=handoff(2)
    late=handoff(1)
    require(early[:-2]==late[:-2] and all(a[1]+1==b[1] for a,b in zip(early[-2:],late[-2:])),(early,late))
    clock=dict(late)
    for route in [1,2]:
        if route==2:yield (times(25,137,0xb7c,0xb80,{})[0xb80]*3,)
        for tick in range(79):
            t=tick//3
            gaze=4 if t<clock[876] else 3 if t<clock[875] else 2
            opened=t>=clock[0xc00]
            yield (gaze,int(t>=clock[0xbf5]),int(opened),int(not opened))


def magnet():
    route=key_move()
    for x,y,t in route[:-1]:
        for _ in range(3):yield (0,x,y)
    require(route[-1][2]==21,route)
    yield (1,149,60)


def head():
    stow=times(25,108,0x55,0x5a,{0x55:0x59})[0x5a]
    for repeated in [False,True]:
        trace=original_search(repeated)
        poses={0x104:10,0x162:12,0x1bd:10,0x1cb:12,0x1d8:10,0x1f0:12}
        sounds={3*t for pc,t in trace if pc in (0x1c1,0x1dc)}
        speech={3*t for pc,t in trace if pc in (0x174,0x1f8)}
        stop=dict(trace)[0x20a]*3
        for tick in range(stop+1):
            t,pose=max((t*3,poses[pc]) for pc,t in trace if pc in poses and t*3<=tick)
            yield (tick,pose,int(tick in sounds),1,int(tick in speech),(tick-t)//3)
        for t in range(stow*3):yield (stop+t,10,0,1,0,t//3)
        yield (stop+stow*3,0,0,0,0,0)


def cliff_route(start, end, face=2, arrival=255):
    machine = prepare(6, 122, face, 70, 5)
    x, y, zone = project(machine, *start)
    machine = prepare(x, y, face, 70, zone)
    tx, ty, _ = project(machine, *end)
    return order(machine, tx, ty, arrival=arrival)


def actor_goal(records, script, pc, actor, ego_x):
    start = (6, 122)
    machine = prepare(*start, 2, 70, 5)
    cpu = machine.cpu
    def word(address, value):
        cpu.mem_write(DS + address, pack('<H', value))

    for i, (x, y) in ((actor, start), (1, (ego_x, 98))):
        cpu.mem_write(DS + 0x5be7 + i, bytes([70]))
        word(0x3d1a + i*2, x)
        word(0x3d8e + i*2, y)
        word(0x38c2 + i*2, 255)
        cpu.mem_write(DS + 0x4f54 + i, b'\0')
        cpu.mem_write(DS + 0x3108 + i, b'\0')
        word(0x4fc0 + i*2, 8)
        word(0x4ffc + i*2, 2)
    word(0x7732, 1)
    word(0x7740, 13)
    cpu.mem_write(DS + 0x6000, b'\x01')
    word(0x6f5a, pc)
    word(0x6f5c, 0x4500)
    cpu.mem_write(0x45000, records[70, f'LS_{script:04}'][2][7:])
    goals = []
    def capture(cpu, *_):
        goals.append(tuple(unpack('<H', cpu.mem_read(DS+a, 2))[0] for a in (0x563c, 0x59e4)))

    for ip in (0x82c3, 0x82e4):
        cpu.hook_add(UC_HOOK_CODE, capture, begin=ip, end=ip)
    machine.run(0x64fe, 0x652a, limit=100000)
    require(len(goals) == 2 and goals[0] == goals[1], (script, actor, goals))
    return goals[-1]


def crew_clock(start, until, starts, skips):
    c = Clock()
    c.add(70, 206, 1, start)
    c.byte(0x4f78, 70)
    for i in [1, 4, 5, 6, 8]:
        c.byte(0x5be7+i, 70)
        c.byte(0x4dce+i, 0)
    active = {}
    events = {}
    def visit(script, pc, _):
        events.setdefault(pc, c.time)
        if pc == until:
            c.jump(8191)
        elif pc in starts:
            actor, steps, after = starts[pc]
            active[actor] = c.time + steps
            c.byte(0x4dce + actor, 1)
            c.jump(after)
        elif pc in skips:
            c.jump(skips[pc])
    c.on_instruction = visit
    c.cpu.mem_write(0x40000+8191,b'\x80')
    for _ in range(100):
        for actor, end in active.items():
            if c.time == end:
                c.byte(0x4dce + actor, 0)
        c.step()
        if c.events[-1][2] == 8191:
            return events
    raise AssertionError(c.events[-5:])


def crew_routes():
    """LS 206. Se publican al planificador los finales medidos con B81C."""
    records = Clock().records
    actors = (5, 4, 8)
    door = (6, 122)
    hidden = (-1, -1, -1)
    places = [actor_goal(records, 206, pc, actor, 124)
              for pc, actor in zip((0x39, 0x4b, 0x5f), actors)]
    approach = [cliff_route(door, dest) for dest in places]
    starts = {pc: (actor, len(path), pc+5)
              for pc, actor, path in zip((0x39, 0x4b, 0x5f), actors, approach)}
    # La sonda omite ActorOps, animaciones y órdenes de dibujo.
    enter = crew_clock(4, 0x76, starts,
                       {8: 0x39, 0x44: 0x4b, 0x58: 0x5f,
                        0x67: 0x6a, 0x6d: 0x70, 0x73: 0x76})
    for cycle in range(enter[0x76]+1):
        row = [0, cycle]
        for pc, turn, path in zip(starts, (0x67, 0x6d, 0x73), approach):
            age = cycle - enter[pc]
            if age < 0:
                row.extend(hidden)
            else:
                # B81C se ejecuta en el mismo ciclo de la orden.
                x, y, facing = path[min(age+1, len(path))-1][:3]
                row.extend((x, y, 1 if cycle >= enter[turn] else facing))
        yield (*row, *hidden, 124, 98, 2 if cycle < enter[0x39] else 0)

    places.append((158, 99))
    speakers = (5, 4, 8, 6)
    leave = [cliff_route(p, door, int(actor != 6), 0)
             for actor, p in zip(speakers, places)]
    hero = cliff_route((124, 98), door, 2, 0)
    for invited in (False, True):
        # El salto en 03DD fija la rama con o sin acompañante.
        orders = (0x3ce, 0x3d5, 0x3d9, 0x407)
        starts = {pc: (actor, len(path), after)
                  for pc, after, actor, path in zip(orders, (0x3d2, 0x3d9, 0x3dd, 0x423), speakers, leave)}
        finish = crew_clock(0x3ce, 0x45b, starts,
                            {0x3dd: 0x407 if invited else 0x423, 0x426: 0x429, 0x42c: 0x42f,
                             0x432: 0x43a if invited else 0x440, 0x43d: 0x440,
                             0x444: 0x448, 0x44c: 0x451})
        for cycle in range(finish[0x45b]+1):
            row = [1+int(invited), cycle]
            for i, (pc, remove) in enumerate(zip(orders, (0x426, 0x432, 0x42c, 0x43d))):
                if pc not in finish or cycle >= finish[remove] or (i == 3 and cycle < finish[pc]):
                    row.extend(hidden)
                else:
                    age = cycle + 1 - finish[pc]
                    row.extend((*places[i], int(i != 3)) if age <= 0 else
                               leave[i][min(age, len(leave[i]))-1][:3])
            age = cycle + 1 - finish[0x44c]
            facing = 2 if cycle >= finish[0x444] else 0
            row.extend((124, 98, facing) if age <= 0 else hero[age-1][:3])
            yield tuple(row)


def cliff_routes():
    destination = actor_goal(Clock().records, 205, 0x2f, 7, 87)
    ranges = [
        ((2, 122), (118, 94), 2, 1),
        ((118, 94), (15, 116), 1, 255),
        ((158, 99), (2, 122), 0, 0),
        ((2, 122), destination, 2, 255),
        ((87, 98), (2, 122), 0, 0),
    ]
    for start, end, face, arrival in ranges:
        if start == (158, 99):
            # LS 201 mantiene las clases 150 y 148 de Bob durante LS 205.
            machine = prepare(*start, face, 70, 255, direct=True)
            frames = order(machine, *end, arrival=arrival)
        else:
            frames = cliff_route(start, end, face, arrival)
        for frame in frames:
            yield frame[:3]


def palettes():
    expected={n:atlas(n)[0] for n in (1,92,101,104,105,108,112)}
    found=set()
    scenes=set()
    for path in sorted((ROOT/'MONKEY').glob('DISK*.LEC')):
        raw=path.read_bytes().translate(transform)
        for n,b in expected.items():
            if b in raw:
                require(b[8:24]==bytes(json.loads((ROOT/f'assets/animations/{n:04}.json').read_bytes())['palette']),n)
                found.add(n)
        for _,kind,room in children(raw,6):
            if kind!=b'LF':continue
            scene=int.from_bytes(room[6:8],'little')
            if scene not in (39,65):continue
            for _,kind,b in children(room,8):
                if kind!=b'RO':continue
                for _,kind,block in children(b,6):
                    if kind==b'PA':
                        disk=block[8:]
                        actual=bytes.fromhex(''.join(json.loads((ROOT/f'assets/palettes/{scene:04}.json').read_bytes())))
                        require(disk==actual,(scene,len(disk),len(actual)))
                        scenes.add(scene)
    require(found==set(expected) and scenes=={39,65},(found,scenes))
    for n in (1,92):
        print('Traje',n,'índices alterados por SC 169/170',sorted(set(expected[n][8:24]) & {3,2,10,1,9,11}))
    index=(ROOT/'MONKEY/000.LFL').read_bytes()
    start=index.index(bytes.fromhex('a8 0f 00 00 30 4f e8 03'))+8
    for obj in (754,759,783,791):
        record=index[start+4*obj:start+4*obj+4]
        require(record[3]==15,(obj,record))
        print('Objeto',obj,'0O',record.hex())


def sequence(number,face,poses,count):
    vm=prepare(484,56,face,39,49)
    paint=costume(vm,number,face)
    cpu=vm.cpu
    previous=None
    for cycle in range(count):
        if cycle in poses:
            pose=poses[cycle]
            cpu.mem_write(vm.DS+0x2e92,b'\x01')
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            cpu.mem_write(0x3f004,pack('<H',4*pose+face))
            vm.run(0xd80a,0xd928)
        pending=cpu.mem_read(vm.DS+0x7713,1)[0]
        action,layers=paint()
        if pending:previous=tuple(cell for _,cell in layers)
        yield previous



def original_spray():
    # LS 213, mismas órdenes que las medidas por tiempos_final.expected.
    player=list(sequence(101,0,{0:6,11:7,17:8,25:9,29:10,44:8,50:11},56))
    guest=list(sequence(104,1,{0:6},9))
    for cycle,row in enumerate(player):
        for _ in range(3):
            yield (*row,-1)
            if 35<=cycle<44:yield (*guest[cycle-35],-1)


def original_sinking():
    for start,end,number,pose,fx in ((0x42,0x61,108,2,43),(0x74,0x7c,112,6,46)):
        duration=times(11,207,start,end,{})[end]
        for i,row in enumerate(sequence(number,2,{0:pose},duration)):
            for sub in range(3):
                yield (1,fx if not (i or sub) else 0,1,0)
                yield (*row,-1)
        yield (1,0,0,int(number==108))


def compare(exe,action,reference):
    result=subprocess.check_output([exe],input=action+'\n',text=True).splitlines()
    for n,(line,expected) in enumerate(zip(result,reference,strict=True)):
        got=tuple(map(int,line.split()))
        require(got==expected,(action,n,'motor',got,'original',expected))
    return len(result)


def compare_details(exe):
    rows=list(samples())
    data=''.join('detail '+' '.join(map(str,row))+'\n' for row,_ in rows)
    result=subprocess.check_output([exe],input=data,text=True).splitlines()
    for (row,expected),line in zip(rows,result,strict=True):
        got=tuple(map(int,line.split()))
        limits=(1,1,int(row[-1]==255))
        require(got==expected+limits,(row,got,expected,limits))
    print(len(result),'órdenes de Mirar,',sum(e[-1] for _,e in rows),'al alcance,',
          len(set(r[2] for r,_ in rows)),'objetos,',len(set(r[:2] for r,_ in rows)),'pares con detalles')


def main(exe):
    count=0
    for mode,stop in [(0,-1),(137,6),(101,52)]:
        for seed in [(0xa943de35,0x37a9ed27),(7,32),(14325,49632),(42473852,2352342)]:
            cycles=90
            action=' '.join(map(str,('gaze',mode,cycles*3,stop*3,*seed)))
            count+=compare(exe,action,original_eyes(mode,cycles,stop,seed))
    print('LS 200 y 201,',count,'pasos de mirada, foco y registros del sorteo')
    for action,ref in [('handover',permit),('bob',bob),('lights',lights),('head',head),('magnet',magnet)]:
        print(action,compare(exe,action,ref()),'muestras')
    for action,ref in [('cliff',cliff_routes),('crew',crew_routes),('sinking',original_sinking),('spray',original_spray)]:
        print(action,compare(exe,action,ref()),'muestras')
    palettes()
    compare_details(exe)


if __name__=='__main__':
    main(sys.argv[1])
