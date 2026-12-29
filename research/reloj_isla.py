"""Cronómetro de la parte III. Ejecuta las pausas de los discos con el planificador de DOS."""
from collections import Counter
from itertools import accumulate
import json
from struct import pack
from marcha import prepare, order, ROOT, Original
from viajes import march
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_SI, UC_X86_REG_DI, UC_X86_REG_SP, UC_X86_REG_AX
from reloj_mirador import DS, message_clock, require


class Clock:
    """Una ranura local aloja el fragmento original, también para intervalos de SC y OC."""
    def __init__(self):
        self.cpu, self.records, self.run, self.word, self.glyphs = message_clock()
        self.cpu.hook_add(UC_HOOK_CODE, self.load, begin=0x65b8, end=0x65b8)
        self.cpu.hook_add(UC_HOOK_CODE, self.dispatch, begin=0x6526, end=0x6526)
        self.cases = 0

    def w(self, address, value):
        self.cpu.mem_write(DS+address, pack('<H', value & 65535))

    def load(self, cpu, *_):
        self.w(0x7704, 0)
        self.w(0x7706, 0x4000)
        cpu.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(self, cpu, *_):
        pc = self.word(0x6f5a)-1
        if pc == self.end:
            self.done = True
            cpu.reg_write(UC_X86_REG_IP, 0x64d7)
        else:
            require(self.start <= pc < self.end, (self.key, pc))

    def data(self, room, script):
        key = f'LS_{script:04}' if script >= 200 else f'SC_{script:04}' if script >= 0 else f'OC_{-script:04}'
        return self.records[room, key][2][7 if script >= 200 else 6 if script >= 0 else 0:]

    def measure(self, room, script, pc, n, interval=6, elapsed=None):
        """n positivo cuenta cesiones. n negativo identifica un delay explícito."""
        code = self.data(room, script)
        self.key = room, script, hex(pc)
        expected = b'\x80'*n if n > 0 else b'\x2e'+(-n).to_bytes(3, 'little')
        require(code[pc:pc+len(expected)] == expected, self.key)
        self.start, self.end = pc, pc+len(expected)
        self.done = False
        self.cpu.mem_write(0x40000, code)
        self.cpu.mem_write(DS+0x6052, bytes(20))
        self.cpu.mem_write(DS+0x6053, b'\x02')
        self.cpu.mem_write(DS+0x60b7, b'\x02')
        self.w(0x60cc, 200)
        self.w(0x6006, pc)
        self.w(0x6008, 0)
        self.w(0x7756, interval)
        self.w(0x606a, 0)
        self.w(0x606c, 0)
        for cycle in range(250):
            if cycle:
                units = elapsed.get(cycle, interval) if elapsed else interval
                self.w(0x2ed0, units*4)
                self.run(0x3e8, 0x423)
            self.run(0x649c, 0x64d7)
            if self.done:
                self.cases += 1
                return cycle*interval//2
        raise ValueError(self.key)


def samples():
    timer = Clock()

    def durations(room, script, *spans):
        return [timer.measure(room, script, *s) for s in spans]

    yield 'idolo', durations(10, 2, (0x38c, -20))
    yield 'oreja', durations(69, 91, (0x1b, 26), (0x39, 6), (0x43, 7), (0x4e, -120),
                              (0x56, 4), (0x5e, 5), (0x63, -30), (0x7f, -30), (0x8f, 1))
    # La sonda aislada da 33 pasos a reloj uniforme. En la copia completa
    # LS 203 devuelve el control durante el tercer ciclo de espera de LS 205.
    # Var[11] consume 7 u 8 unidades en ese ciclo (auditoria_explanada.py).
    require(timer.measure(12, 205, 9, -60) == 33, 'LS 205 a reloj uniforme')
    waits = {timer.measure(12, 205, 9, -60, elapsed={3:t}) for t in (7, 8)}
    require(len(waits) == 1, waits)
    yield 'nariz', [waits.pop()] + durations(12, 205, (0x22, 2), (0x38, 6), (0x41, 4), (0x4c, 9))
    yield 'puerta', durations(25, 212, (7, -60), (0x12, -60))
    yield 'choza', durations(27, -316, (0x12d, 2)) + durations(27, 200, (0x63, 1))
    yield 'inicio', durations(25, 99, (0x4c, 1)) + durations(25, 202, (0x217, 2))
    yield 'fuerte', durations(80, 200, (5, 15)) + durations(80, 201, (9, 2), (0x12, 1))
    yield 'fuga', durations(25, 99, (0x5b, -60), (0x6e, -60), (0x76, -30))
    yield 'aldea', durations(25, 204, (0x1d, -1200)) + durations(25, 213, (0x189f, -30)) + durations(25, 216, (0x163, 2))
    yield 'vecino', durations(25, 207, (0, -120), (0x3f, -240), (0x46, 29))
    yield 'entrega', durations(25, 101, (0x115, 1), (0x120, 4), (0x1af, -180), (0x204, -120),
                                (0x260, 3), (0x3ce, 2), (0x3d6, 2))
    yield 'herman', (durations(80, 202, (0x13, -60)) + durations(40, 202, (0xb, -120)) +
                     durations(11, 206, (0xb, -120)) + durations(1, 200, (0xb, -180)) +
                     durations(20, 95, (3, -900)))
    yield 'grieta', durations(18, 202, (9, 23), (0x2b, 17))
    for script, offsets in ((201, (0xc2, 0x124, 0x185, 0x1dd)), (203, (0xdb, 0x13d, 0x19e, 0x1f6))):
        for i, pc in enumerate(offsets):
            descending = i%2 == 0
            yield f'grieta{script}_{i}', durations(18, script, (pc, 5), (pc+(9 if descending else 24), 18 if descending else 17),
                                                    (pc+(48 if descending else 45), 7))
    yield 'catalejo', durations(16, 154, (0x68, 12), (0x74, -60), (0x81, 5), (0x86, -30),
                                (0x95, 5), (0x9a, -30), (0x389, 5), (0x399, 5), (0x3a2, 11))
    yield 'arte', durations(16, 200, (0x3c, 2), (0x47, 1), (0x4b, 2), (0x5f, 1))
    yield 'escalones', durations(15, 203, (0x14, 3)) + durations(16, 201, (0x18, 3))
    yield 'lente', durations(15, 200, (0x36, 2), (0x52, 13), (0xc2, 13))
    yield 'piedra', durations(15, -163, (0x172, 2), (0x178, 1), (0x17d, 2))
    yield 'presa', durations(15, 44, (0x7f, 1), (0xae, 6), (0x101, 16, 12), (0x11c, 15, 12), (0x12e, 5, 12))
    yield 'agua', (durations(15, 201, (0x2a, 1)) + durations(15, 202, (0x4b, 1)) +
                   durations(40, 200, (0xc, 1)) + durations(40, 201, (0xc, 1)))
    yield 'estela', durations(2, 36, (0x16, 3)) + durations(2, 35, (0x4d, 8))
    yield 'buitres', (durations(2, 40, (0, -600)) + durations(2, 41, (0x29, -120), (0x39, -420), (0x4f, -60),
                                                             (0x72, 1), (0x79, -60)) +
                      durations(2, 38, (0x71, 1)) + durations(2, 39, (0x5f, 1)) + durations(2, 37, (0x20c, 1)))
    yield 'cumbre', durations(11, 205, (0x22, 1), (0x35, -30), (0x3d, -60), (0x5e, 1), (0x70, -30),
                              (0x80, 1), (0x8b, -180), (0xa0, 1), (0xce, 1), (0x103, 1), (0x10e, -60), (0x125, 2))
    print(timer.cases, 'intervalos del ejecutable en pasos de 30 Hz')


def terrace_note():
    """Condiciones y textos de las dos lecturas de OC 291 en los discos."""
    _, records, _, _, _ = message_clock()
    entry = records[16,'EN'][2][6:]
    read = records[16,'LS_0202'][2][7:]
    paper = records[20,'SC_0161'][2][6:]
    reread = records[20,'SC_0162'][2][6:]
    title = records[20,'SC_0163'][2][6:]
    # EN devuelve 291 al estado cero si no se ha leído 1 y se ha lanzado una roca.
    require(entry[0x56:0x6d] == bytes.fromhex(
        '28 09 a2 01 00 10 00 a8 87 80 0b 00 07 23 01 00 5d 23 01 01 18 00 ff'), 'EN 16')
    # Si el bit 135 está activo y 530 aún no, se conserva la advertencia del árbol.
    require(read[0x33:0x4e] == bytes.fromhex(
        'a8 87 80 23 00 28 12 82 05 00 1a 1a 82 01 00 0a a3 01 01 00 ff 0a a1 01 01 00 ff'), 'LS 202')
    require(read[0x5b:0x67] == bytes.fromhex('0a a3 01 00 00 ff 0a a1 01 00 00 ff'), 'memo inicial')
    require(paper[0x103:0x108] == bytes.fromhex('a8 1a 82 8f 00'), 'SC 161, bit 538')
    require(reread[0x54:0x5e] == bytes.fromhex('46 00 40 44 00 40 07 00 df ff'), 'SC 162, notas 0 a 7')
    require(title[0xce:0xde] == b'demasiados memos', 'SC 163, ocho notas')
    lines = json.loads((ROOT/'game/dialogues/playa.json').read_bytes())
    raw = [s.encode('cp850') for s in lines['memo1']]
    require(paper[0xc6:0x101] == b'\xff\x03'.join(raw[:2])+b'\0', 'memo 1, presentación')
    for start, page in zip((0x108,0x197,0x1fb), raw[2:], strict=True):
        require(paper[start+2:].startswith(page+b'\0'), ('memo 1',start,page))
    print('OK memo 1, dos ramas de SC 161 y título de ocho notas en SC 163')


def speech():
    """Texto de los bloques originales, en los centros de pantalla de LS 202 y SC 99."""
    cpu, records, run, word, glyphs = message_clock(face=2)
    lines = json.loads((ROOT/'game/dialogues/playa.json').read_text('utf8'))
    for script, key, centers in (('LS_0202', 'villageIntro1', [141,164,101,141,141,164,164,141,141]),
                                  ('SC_0099', 'villageEscape', [141,141,181,141,181,141,181,181])):
        code = records[25, script][2]
        durations = []
        for i, (text, x) in enumerate(zip(lines[key], centers, strict=True)):
            # La marca ™ corresponde a 0F. A422 calcula los saltos de la fuente 2.
            raw = text.replace('™', chr(15)).encode('cp850')
            require(raw in code, (script, i))
            glyphs.clear()
            cpu.mem_write(DS+0x5108, pack('<H', x))
            run(0xa353, 0xa36e)
            cpu.mem_write(DS+0x3e92, pack('<H', word(0x5108)))
            cpu.mem_write(DS+0x3246, b'\1')
            cpu.mem_write(DS+0x6156, b'\0')
            cpu.mem_write(DS+0x2fd2, raw+b'\0')
            run(0xa422, 0xa4f2)
            wrapped = bytes(cpu.mem_read(DS+0x2fd2, len(raw)))
            require(wrapped.replace(b'\r', b' ') == raw, (script,i,wrapped))
            require(wrapped.replace(b'\r', b'') == glyphs, (script, i, glyphs))
            require(word(0x5978)==60+len(glyphs)*3, (script,i))
            durations.append((word(0x5978)+5)//6*3)
        yield durations


def escape_trace(rows, pages):
    """Se concatenan las seis órdenes directas, las dos pausas y el barrido."""
    vm = prepare(299,102,3,25,0)
    cpu = vm.cpu
    for action in (150,149):
        cpu.reg_write(UC_X86_REG_SI, 1)
        cpu.reg_write(UC_X86_REG_DI, action)
        vm.run(0x9a58, 0x9aa9)
    first, second, pan = rows['fuga']
    wait = rows['inicio'][0] + first
    route = [(299,102,3,38)]*(1+wait//3)
    for x,y,scale in ((310,102,38),(376,102,38),(439,106,38),(502,107,38),(545,112,75),(559,107,75)):
        for address, value in ((0x38c4,scale),(0x4fc2,8),(0x4ffe,2)):
            cpu.mem_write(vm.DS+address, pack('<H',value))
        for px,py,face,*_ in order(vm,x,y):
            route.append((px,py,face,scale))
        if x == 310:
            cpu.mem_write(vm.DS+0x4e25,b'\2')
            route += [(310,102,2,38)]*(second//3)
            pan_at = (len(route)-1)*3+pan
        if x == 502:
            route[-1] = (*route[-1][:3],75)
    first_line = pan_at+3*((424-160)//8)
    # SC 99 usa FF 03 en la primera frase, AE 02 entre órdenes y
    # 80 80 antes de la última. Las franjas vacías se miden en la partida.
    spans = pages[:2]
    for i,duration in enumerate(pages[2:], 2):
        spans.extend([9 if i == 7 else 3, duration])
    ends = list(accumulate(spans, initial=first_line))
    for i, (x,y,facing,scale) in enumerate(route):
        tick = i*3
        camera = max(0,min(264,8*(1+(tick-pan_at)//3)))
        remaining = sum(tick<end for end in ends[1:]) if tick>=first_line else 0
        yield tick,x,y,facing,scale,camera,remaining


def expected(rows):
    intro, pages = speech()
    print('LS 202', intro, 'SC 99', pages)
    for i,(actor,duration) in enumerate(zip((5,4,0,5,5,4,4,5,5),intro,strict=True)):
        if i==8:
            yield 'introduccion', (0,rows['inicio'][1])
        yield 'introduccion',(actor,duration)
    for sample in escape_trace(rows,pages):
        yield 'fuga',sample

    # 08D8 inicializa la orientación. ActorOps.Init la conserva.
    departure = []
    for i in range(3):
        actor = 5-i
        vm = Original()
        vm.cpu.reg_write(UC_X86_REG_SI, actor)
        vm.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(0x8d8, 0x8e4)
        vm.run(0x98b0, 0x98bc)
        face = vm.cpu.mem_read(vm.DS+0x4e24+actor,1)[0]
        goal = 380-25*i, (135,138,140)[i]
        for frame in march(25,actor,(230-25*i,136),face,goal):
            yield 'bienvenida',(i,*frame[1:])
        for guide in (0,1):
            start = (goal[0],140) if guide and i==0 else goal
            route = list(march(25,actor,start,1,(0,138 if guide else 141)))
            for frame in route[:26]:
                yield 'retirada',(i,guide,*frame[1:])
            if guide:
                departure.append([f[2] for f in route])

    yield 'ofrenda',(rows['aldea'][0],)
    for pause in rows['aldea'][1:]:
        yield 'reinicio',(pause,)
    for tick in range(67):
        yield 'puerta',(964+int(rows['puerta'][0]<=tick<sum(rows['puerta'])),)

    # SC 101. Se pasan los mensajes sin demoras. Cámara centrada en 400.
    lift, head, _, _, back, delay4, delay5 = rows['entrega']
    for tick in range(1,lift+head+1):
        yield 'entrega',(3,int(tick>=lift),380,355,330)
    for tick in range(1,back+1):
        yield 'entrega',(11,int(tick<back),380,355,330)

    def position(elapsed):
        return tuple(path[max(0,elapsed-lag)//3] for path,lag in zip(departure,(delay4+delay5,delay4,0)))
    elapsed = 0
    while position(elapsed)[0]>=400-130:
        elapsed += 1
        yield 'entrega',(13,0,*position(elapsed))
    for _ in range(3):
        yield 'entrega',(15,0,*position(elapsed))
    while position(elapsed)[0]>=400-175:
        elapsed += 1
        yield 'entrega',(15,0,*position(elapsed))

    for _ in range(9):
        yield 'idolo',tuple(rows['idolo'])
    ear = rows['oreja']
    for index,length in enumerate(ear[:5]+[sum(ear[5:7])]):
        for _ in range(0,length,3):
            yield 'oreja',(69,6+index,0)
    for _ in range(0,ear[7],3):
        yield 'oreja',(12,0,0)
    for tile in range(151,157):
        yield 'oreja',(12,0,tile)
    nose = rows['nariz']
    yield 'nariz',(nose[0],)
    yield 'nariz',(*nose[2:],sum(nose[2:])+3*ear[8])
    for n in rows['grieta']:
        yield 'amarre',(n,)
    for i in range(4):
        require(rows[f'grieta201_{i}']==rows[f'grieta203_{i}']==rows[f'grieta201_{i%2}'], i)
    for n in rows['grieta201_0']+rows['grieta201_1']:
        yield 'grieta',(n,)
    # OC 163 y LS 200. Se suministra el punto de uso ya proyectado de 191.
    cpu, _, run, _, _ = message_clock()
    cpu.mem_write(DS+0x563c,pack('<H',255))
    cpu.mem_write(DS+0xf100-6,pack('<H',136))
    for x in range(247,264):
        for y in range(128,145):
            cpu.mem_write(DS+0xf100-12,pack('<H',x))
            cpu.mem_write(DS+0xf100-4,pack('<H',y))
            run(0x7112,0x7136)
            yield 'distancia',(x,y,int(cpu.reg_read(UC_X86_REG_AX)<=5))
    # La sala 3 activa LS 200 en el sector terrestre del fuerte.
    cpu.mem_write(DS+0x563c,pack('<H',119))
    cpu.mem_write(DS+0xf100-6,pack('<H',57))
    for x in range(115,124):
        for y in range(53,62):
            cpu.mem_write(DS+0xf100-12,pack('<H',x))
            cpu.mem_write(DS+0xf100-4,pack('<H',y))
            run(0x7112,0x7136)
            yield 'cercania',(x,y,int(cpu.reg_read(UC_X86_REG_AX)<=2))
    for n in rows['fuerte']:
        yield 'fuerte',(n,)
    for n in rows['piedra']:
        yield 'piedra',(n,)
    dam = rows['presa']
    for n in (dam[0],dam[1],3*dam[0]+dam[1],sum(dam[2:])):
        yield 'presa',(n,)
    yield 'lente',tuple(rows['lente'][:2])
    scope = rows['catalejo']
    require(scope[2:4]==scope[4:6] and scope[6]==scope[7],scope)
    yield 'catalejo',(sum(scope[:2]),sum(scope[2:4]),scope[6],scope[-1])
    yield 'escalones',(rows['escalones'][0],)
    c = rows['cumbre']
    yield 'cumbre',tuple(accumulate((1+4*c[0]+c[1]+c[2],15*c[3],c[4],5*c[5]+c[6],
                                       8*c[7]+15*c[8]+15*c[9]+c[10],c[11])))
    yield 'herman',tuple(rows['herman'])
    for n in rows['estela']:
        yield 'estela',(n,)
    b = rows['buitres']
    start = b[1]+b[2]
    spiral = start+27*b[4]
    yield 'buitres',(b[0],start,spiral,spiral+b[5]+2*b[6],spiral+b[5]+51*b[8])
    for room,start,face,target in ((25,(506,133),0,(350,136)),(12,(224,136),1,(650,118))):
        for frame in march(room,64,start,face,target):
            yield 'marcha',(room,*frame[1:])


def compare(exe, rows):
    data = subprocess.check_output([exe],text=True)
    count = Counter()
    for (key,reference),line in zip(expected(rows), data.splitlines(),strict=True):
        label,*values = line.split()
        observed = tuple(map(int,values))
        require((key,reference)==(label,observed),(key,count[key],reference,line))
        count[key]+=1
    print('OK',sum(count.values()),'muestras',dict(count))


if __name__ == '__main__':
    terrace_note()
    rows = dict(samples())
    if len(sys.argv)>1:
        compare(sys.argv[1],rows)
    else:
        for key, values in rows.items():
            print(key,*values)
