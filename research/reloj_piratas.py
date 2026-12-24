"""LS 214–217 de la calle baja. Mide los avisos y las seis intervenciones del loro.

El planificador, getDist, las pausas, la marcha, los sorteos y los trajes
usan la copia VGA. La pantalla y la entrada se aíslan como se indica en
research/piratas.md. El segundo lado se obtiene de muestras_piratas.cpp.
"""
from collections import defaultdict
from functools import lru_cache
import re
from struct import pack
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SP

from capas_marcha import costume
from marcha import advance, prepare, order
from reloj_mirador import ROOT, DS, message_clock, require
from tiempos_final import Clock
from texto_actores import reference


@lru_cache(None)
def lines(n):
    path = ROOT/f'src/salas/DISK_0002/LE/LF_0035/RO/LS_{n:04}.sc'
    code = path.read_text('utf8')
    labels = {int(k,16):v for k,v in re.findall(r'^([0-9A-F]{4}): *(.*)$',code,re.M)}
    return labels, dict(zip(labels,list(labels)[1:]))


@lru_cache(None)
def reading(n,pc):
    cpu,records,run,word,glyphs = message_clock(face=2)
    offset = 0xc if n == 217 else pc+3
    label = records[35,f'LS_{n:04}'][2][7+offset:].split(b'\0')[0]
    elapsed = 0
    for page in label.split(b'\xff\x03'):
        glyphs.clear()
        for addr in (0x5108,0x3e92):
            cpu.mem_write(DS+addr,pack('<H',70 if n == 217 else 110))
        cpu.mem_write(DS+0x3246,b'\1')
        cpu.mem_write(DS+0x6156,b'\0')
        cpu.mem_write(DS+0x2fd2,page+b'\0\0')
        run(0xa422,0xa4f2)
        wrapped = bytes(cpu.mem_read(DS+0x2fd2,len(page)))
        require(wrapped.replace(b'\r',b' ')==page and glyphs==wrapped.replace(b'\r',b''),(pc,glyphs,page))
        for cycles in range(1,100):
            cpu.reg_write(UC_X86_REG_DI,6)
            run(0x423,0x42f)
            if not word(0x5978):
                elapsed += cycles
                break
        else:
            raise AssertionError(label)
    return elapsed


def group(actions, count):
    vm = prepare(50,123,2,35,4)
    paint = costume(vm,41,2)
    cpu = vm.cpu
    previous = None
    for cycle in range(count):
        for pose in actions[cycle]:
            cpu.mem_write(vm.DS+0x2e92,b'\x01')
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            cpu.mem_write(0x3f004,pack('<H',4*pose+2))
            vm.run(0xd80a,0xd928)
        pending = cpu.mem_read(vm.DS+0x7713,1)[0]
        _,layers = paint()
        if pending:
            previous = tuple(cell for _,cell in layers)
        yield previous


@lru_cache(None)
def walk():
    vm = prepare(72,135,1,35,4)
    for address,value in ((0x4fc2,10),(0x4ffe,2)):
        vm.cpu.mem_write(vm.DS+address,pack('<H',value))
    return order(vm,400,135)


def gesture(c,n,pc,actions):
    command,following = lines(n)
    cmd = command[pc]
    match = re.search(r'animateCostume\(10,(\d+)\)',cmd)
    if match:
        actions[c.time].append(int(match.group(1)))
    if cmd.startswith(('cutscene','print','animateCostume','ActorOps','startSound','setClass',
                       'walkActorTo','faceActor','putActorInRoom','endCutscene',
                       'PutCodeInString','SetStringChar')):
        c.jump(following[pc])


def rodent(c,events,last):
    """LS 215 sobre el actor auxiliar 1. Se cambia solo el número del actor 2."""
    vm = prepare(72,135,0,35,4)
    cpu = vm.cpu
    cpu.mem_write(DS+0x6000,b'\xff')
    cpu.mem_write(DS+0x7704,pack('<HH',0,0x4000))
    paint = costume(vm,42,0)
    script = c.records[35,'LS_0215'][2][7:]

    def dispatch(pc,end):
        code = script[pc:end]
        require(code[1]==2,code)
        cpu.mem_write(0x40000,code[:1]+b'\1'+code[2:])
        cpu.mem_write(DS+0x6f5a,pack('<HH',0,0x4000))
        cpu.mem_write(DS+0x2e92,b'\x01')
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(0x64fe,0x652a,limit=50000)
        require(vm.read(0x6f58)==len(code),pc)

    poses = []
    for t in range(last):
        for pc in (0x0d,0x50,0x98,0xef,0x120):
            if events.get(pc)==t:
                dispatch(pc,pc+3)
        if events.get(0x169)==t:
            dispatch(0x161,0x169)
            dispatch(0x169,0x16f)
        if t==events.get(0x169,last)+1:
            path = advance(vm,paint)
            require([point[:5] for point in path]==walk(),'trayecto de la rata con traje')
            for x,y,face,_,_,(_,cells) in path:
                poses.append((face,x,y,tuple(i for _,i in cells)))
            break
        face = cpu.mem_read(DS+0x4e25,1)[0]
        poses.append((face,72,135,tuple(i for _,i in paint()[1])))
    return poses


def rat(count,head=(170,111),away=None,limit=90):
    c = Clock()
    c.add(35,214,1)
    c.add(35,215)
    c.write(0x7738,35)
    c.byte(0x4f78,35)
    c.write(0x7730+234*2,count-1)
    c.write(0x7736,0)
    for i,(x,y) in ((1,head),(2,(72,135)),(10,(50,123))):
        c.byte(0x5be7+i,35)
        c.byte(0x4dce+i,0)
        c.write(0x3d1a+2*i,x)
        c.write(0x3d8e+2*i,y)
        c.write(0x38c2+2*i,255)
        c.byte(0x3108+i,0)
        c.byte(0x4f54+i,0)
    ends,actions,messages = {},defaultdict(list),{}
    words = {0x28:1,0x67:2,0xaf:3,0x106:4,0x12d:6,0x196:5}

    def visit(n,pc,base):
        if n == 214:
            if pc in (0x23,0x44):  # findObject. Solo se da el objeto bajo el cursor.
                c.write(base,0 if away == c.time else 461)
                c.jump(pc+7)
            return
        if pc in words:
            duration = reading(n,pc) if away is None else 20
            ends['text'] = c.time+duration
            c.write(0x7736,1)
            for cycle in range(c.time,ends['text']):
                messages[cycle] = words[pc]
            actions[c.time].append(speech(c,n,pc))
        if pc == 0x169:
            ends['walk'] = c.time+len(walk())
            c.byte(0x4dd0,1)
        if pc == 0x1de:
            ends['scene'] = c.time
        gesture(c,n,pc,actions)

    c.on_instruction = visit
    for _ in range(limit):
        if c.time == ends.get('text'):
            c.write(0x7736,0)
        if c.time == ends.get('walk'):
            c.byte(0x4dd0,0)
        c.step()
        if away is not None:
            if c.word(0x7730+234*2) == 2:
                return (c.time-1)*3
        elif 'scene' in ends:
            break
    if away is not None:
        return -1
    if limit == 1:
        return c.word(0x7730+234*2)
    last = ends['scene']
    events = {pc:t for t,n,pc in c.events if n == 215}
    positions = rodent(c,events,last)
    result = []
    for t,layers in enumerate(group(actions,last)):
        face,x,y,cells = positions[min(t,len(positions)-1)]
        visible = t < events.get(0x1bd,last)
        if not visible:
            cells = ()
        result.append((3*t,face,x,y,int(visible),messages.get(t,0),*cells,-3,*layers,-1))
    return result


def parrot(start,until):
    c = Clock()
    c.add(35,216,1,start)
    c.add(35,217)
    c.cpu.mem_write(0x40000+8191,b'\x80')
    c.write(0x7736,0)
    letters,times,actions = [],{},defaultdict(list)
    command = lines(216)[0]
    if command[start].startswith('print(10,'):
        actions[0].append(speech(c,216,start))

    def visit(n,pc,base):
        if pc == 8191:
            return
        if pc == until and n == 216:
            c.jump(8191)
            return
        if n == 217 and pc in (0x23,0x36):
            letters.append(c.word(base))
        if lines(n)[0][pc].startswith('print('):
            c.write(0x7736,1)
            times['end'] = c.time+reading(n,pc)
        gesture(c,n,pc,actions)

    c.on_instruction = visit
    for _ in range(110):
        if c.time == times.get('end'):
            c.write(0x7736,0)
        c.step()
        if c.events[-1][2] == 8191:
            break
    events = {pc:t for t,n,pc in c.events if n == 217}
    require(len(letters)==2 and c.events[-1][2]==8191,(letters,c.events[-4:]))
    last = c.time-1
    print(f'LS 216 {start:04X}, acción, texto y retorno',
          3*events[0],3*events[0x3c],3*last,bytes(letters).decode('ascii'))
    return [(3*t,letters[0]*256+letters[1] if events[0x3c]<=t<events[0x4d] else 0,*layers,-1)
            for t,layers in enumerate(group(actions,last))]


def speech(c,n,pc):
    """TalkAnimNr y TalkColor de ActorOps antes de print(10)."""
    raw = c.records[35,f'LS_{n:04}'][2][7+pc-8:7+pc]
    require(raw[:3]==b'\x13\x0a\x07' and raw[5]==0x0e and raw[-1]==255, (pc,raw))
    return raw[3]


def players(start,count):
    """Ventanas de gesto. En las frases, la espera del mensaje se mantiene."""
    c = Clock()
    c.add(35,216,1,start)
    c.write(0x7736,1)
    actions = defaultdict(list)

    def visit(n,pc,base):
        if lines(n)[0][pc].startswith('print(10,'):
            actions[c.time].append(speech(c,n,pc))
        gesture(c,n,pc,actions)

    c.on_instruction = visit
    for _ in range(count):
        c.step()
    return [(*cells,-1) for cells in group(actions,count)]


def menus(data):
    count = 0
    for pc in (0x4c6,0x8de,0xad8,0xf3c,0x1420,0x1945):
        c = Clock()
        c.add(35,216,1,pc)
        c.write(0x7730+193*2,0)
        c.on_instruction = lambda *_:None
        for cycles in (1,2,5,11,45):
            while c.time<cycles:
                c.step()
            registers = tuple(int.from_bytes(c.cpu.mem_read(DS+a,4),'little') for a in (0x544c,0x5564))
            require(next(data)==registers,(pc,cycles,registers))
            count += 1
    print(count,'estados del generador en seis menús')


def anchors():
    c = Clock()
    c.on_instruction = lambda *_:None
    for n,pc in ((215,5),(216,0x12)):
        c.cpu.mem_write(0x40000,c.records[35,f'LS_{n:04}'][2][7:])
        c.cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        c.run(0x64fe,0x652a)
        require((c.word(0x5108),c.word(0x536c),c.word(0x21e0))==(110,40,0),n)
    raw = c.records[35,'LS_0217'][2][7+0x3c:7+0x4b]
    require(raw[:9]==bytes.fromhex('14ff0046004600010b'),raw)


def speech_frames(exe):
    """Siete páginas de LS 215 y la plantilla inicial de LS 217."""
    cases = ((1,0x28,0), (2,0x67,0), (3,0xaf,0), (3,0xaf,1),
             (4,0x106,0), (4,0x12d,1), (5,0x196,0), (0,0x0c,0))

    def messages(records):
        for count,pc,page in cases:
            if count:
                data = records[35,'LS_0215'][2][7+pc:]
                require(data[:3] == bytes.fromhex('14 0a 0f'), pc)
                raw = data[3:data.index(0,3)].split(b'\xff\x03')
                yield 110,40,0,13,raw[1 if pc==0xaf and page else 0]
            else:
                data = records[35,'LS_0217'][2][7+pc:]
                yield 70,70,0,11,data[:data.index(0)]

    inputs, total = [], 0
    for (count,_,page), result in zip(cases, reference(messages, fixed=True), strict=True):
        pixels = result[-1]
        total += len(pixels)
        row = [count,page,len(pixels)]
        for pixel,color in pixels.items():
            row.extend((pixel,color))
        inputs.append(' '.join(map(str,row))+'\n')
    output = subprocess.check_output([exe,'--texto'],input=''.join(inputs),text=True)
    require(list(map(int,output.split())) == [0]*len(cases), output)
    print(len(cases),'páginas,',total,'píxeles de voz y contorno, cero diferencias')


def compare(exe):
    speech_frames(exe)
    rows = subprocess.check_output([exe],text=True).splitlines()
    data = iter(tuple(map(int,r.split())) for r in rows)
    def check(title,original):
        for i,expected in enumerate(original):
            actual = next(data)
            require(actual==expected,(title,i,'motor',actual,'original',expected))
        require(next(data)==(-2,),title)
        return len(original)
    anchors()
    windows = ((0x565,9),(0x661,8),(0x6d0,21),(0x6dd,11),(0xb7b,9),(0xbaf,11),
               (0xcd9,9),(0x10b9,16),(0x1159,6),(0x1464,9),(0x155d,9),
               (0x159d,9),(0x1625,9),(0x1c26,9))
    poses = [check(hex(a),players(a,b)) for a,b in windows]
    print(sum(poses),'ciclos en',len(windows),'gestos de LS 216')
    menus(data)
    lengths = [check(f'rata {n}',rat(n)) for n in range(1,6)]
    print('Avisos en pasos', [3*t for t in lengths])
    branches = ((0x5c0,0x600),(0x78c,0x7a4),(0xb12,0x1d2f),
                (0xcad,0xcd9),(0x116b,0x1191),(0x1cf6,0x1d2f))
    cries = [check(hex(a),parrot(a,b)) for a,b in branches]
    for x in (72,169,170,171,172):
        for y in (110,111,135):
            expected = rat(1,(x,y),limit=1)
            require(next(data)==(x,y,expected),(x,y,expected))
    for away in range(18,26):
        expected = rat(1,away=away,limit=34)
        require(next(data)==(away,expected),(away,expected))
    require(next(data,None) is None,'datos sobrantes')
    print(sum(lengths)+sum(cries),'ciclos del grupo, 15 posiciones y 8 salidas del cursor')


if __name__ == '__main__':
    compare(sys.argv[1])
