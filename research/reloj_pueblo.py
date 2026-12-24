"""Sondas de guiones originales de Mêlée. Copia local, sin emular la máquina completa."""
from functools import lru_cache
from struct import pack
import re
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_IP, UC_X86_REG_SS, UC_X86_REG_DS,
                               UC_X86_REG_BP, UC_X86_REG_SP, UC_X86_REG_CS)
from reloj_mirador import DS, ROOT, message_clock, require


@lru_cache(maxsize=1)
def initial_memory():
    cpu, records, *_ = message_clock()
    return bytes(cpu.mem_read(0, 0x50000)), records


class Clock:
    """Ejecuta reloj y despachador DOS. Registra las órdenes a dibujo sin tarjeta VGA."""
    def __init__(self, room, script, start=0, children=(), slot=1):
        image, self.records = initial_memory()
        self.cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        self.cpu.mem_map(0, len(image))
        self.cpu.mem_write(0, image)
        self.cpu.reg_write(UC_X86_REG_DS, DS >> 4)
        self.cpu.reg_write(UC_X86_REG_SS, DS >> 4)
        self.room = room
        self.script = script
        self.slot = slot
        self.events = []
        self.end = set()
        self.done = False
        self.tick = -1
        self.scripts = {}
        self.next = {}
        self.labels = {}
        self.draws = []
        self.heights = []
        self.barks = []
        self.load(script)
        for name in children:
            self.load(name)
        self.run(0xe4a, 0xe62)
        self.cpu.hook_add(UC_HOOK_CODE, self.resource, begin=0x65b8, end=0x65b8)
        self.cpu.hook_add(UC_HOOK_CODE, self.dispatch, begin=0x6526, end=0x6526)
        self.cpu.mem_write(DS+0x6052, bytes(20))
        self.cpu.mem_write(DS+0x44e3, b'\0')
        self.cpu.mem_write(DS+0x6052+slot, b'\2')
        self.cpu.mem_write(DS+0x60b6+slot, b'\2')
        self.cpu.mem_write(DS+0x6066+4*slot, bytes(4))
        for key, value in ((0x60ca+2*slot, self.number(script)), (0x6002+4*slot, start),
                           (0x6004+4*slot, 0), (0x7756, 6), (0x32d2, 1),
                           (0x773a, 0), (0x5978, 0), (0x7736, 0)):
            self.w(key, value)

    def run(self, start, end):
        self.cpu.reg_write(UC_X86_REG_CS, 0)
        self.cpu.reg_write(UC_X86_REG_BP, 0xf100)
        self.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        self.cpu.emu_start(start, end, count=50000)
        require(self.cpu.reg_read(UC_X86_REG_IP) == end, ('límite', hex(start), hex(end)))

    def word(self, key):
        return int.from_bytes(self.cpu.mem_read(DS+key, 2), 'little')

    def w(self, key, value):
        self.cpu.mem_write(DS+key, pack('<H', value))

    def number(self, name):
        return int(name.split('_')[1]) if '_' in name else 10002

    def load(self, name):
        number = self.number(name)
        raw = self.records[self.room, name][2]
        code = raw[{'LS': 7, 'SC': 6, 'EN': 6, 'OC': 0}[name[:2]]:]
        # El listado solo da los límites de instrucciones para interceptar salidas.
        path = next((ROOT/'src/salas').glob(f'*/LE/LF_{self.room:04}/**/{name}.sc'))
        listing = path.read_text('latin1')
        offsets = {int(pc, 16): line for pc, line in re.findall(r'^([0-9A-F]{4}): *(.*)$', listing, re.M)}
        require(max(offsets) == len(code), (name, max(offsets), len(code)))
        self.labels[number] = offsets
        self.next[number] = dict(zip(offsets, list(offsets)[1:]))
        self.scripts[number] = code

    def resource(self, uc, *args):
        slot = uc.mem_read(DS+0x6000, 1)[0]
        n = self.word(0x60ca+2*slot)
        require(n in self.scripts, ('guion desconocido', n))
        require(0 < slot < 8 and len(self.scripts[n]) < 8192, ('ranura', slot))
        self.w(0x7704, 0)
        self.w(0x7706, 0x4000+0x200*slot)
        uc.mem_write(0x40000+8192*slot, self.scripts[n])
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(self, uc, *args):
        slot = uc.mem_read(DS+0x6000, 1)[0]
        n = self.word(0x60ca+2*slot)
        pc = self.word(0x6f5a)-1
        code = self.scripts[n]
        op = code[pc]
        self.events.append((self.tick, n, pc))
        if (n, pc) in self.end:
            self.done = True
            uc.reg_write(UC_X86_REG_IP, 0x64d7)
            return
        if op in (0x80, 0x2e, 0x18, 0x58, 0xa0, 0x00, 0x68, 0x28, 0x1a, 0x46, 0xc6, 0x04, 0x44, 0x78):
            return
        if op == 0xa8 and (self.room, n, pc) in ((42, 200, 0x65), (83, 201, 0x37), (83, 203, 0x59)):
            return
        if op in (0xa, 0x2a) and code[pc+1] in self.scripts:
            return
        if self.room == 53 and n == 886 and pc in (0x27, 0x2c, 0x33, 0x48, 0x4d):
            return
        if self.room == 53 and n in (212, 217) and op in (0x48, 0xa8, 0x16):
            return
        if self.room == 36 and n == 204:
            if pc in (0xf, 0x1c, 0x29, 0x2d):
                return
            if pc == 0x3f:
                local = 0x6240+34*slot
                self.barks.append((self.tick, self.word(local), self.word(local+2), self.word(local+6)))
        if op == 0x2b and (self.room, n) in ((31, 204), (36, 202), (42, 207)):
            return
        if n == 200 and self.room == 78 and pc == 5:
            return
        if n == 200 and self.room == 78 and pc == 0x12:
            self.draws.append(self.word(0x6240+34*slot))
        if self.room == 42 and n == 205 and pc in (0x17c, 0x194, 0x1ac):
            self.heights.append((self.tick, self.word(0x6240+34*slot)))
        self.w(0x6f5a, self.next[n][pc])
        uc.reg_write(UC_X86_REG_IP, 0x652a)

    def cycle(self, escape=False):
        self.tick += 1
        self.w(0x2ed0, 24)
        self.run(0x3e8, 0x42f)
        self.run(0x43a, 0x442)
        if escape:
            self.run(0x11b0, 0x1202)
        self.run(0x649c, 0x64d7)
        if not self.word(0x5978):
            self.cpu.mem_write(DS+0x4ddd, b'\0')

    def until(self, stop, limit=256):
        self.end = set(stop)
        for _ in range(limit):
            self.cycle()
            if self.done:
                return self.tick
        raise AssertionError(('sin llegada', self.events[-12:]))

    def at(self, n, pc):
        return [t for t, num, offset in self.events if (num, offset) == (n, pc)]


def interval(room, script, start, end, expected, children=(), slot=1):
    c = Clock(room, script, start, children, slot)
    n = c.number(script)
    elapsed = c.until([(n, end)], expected+3)
    require(elapsed == expected, (room, script, hex(start), hex(end), elapsed, expected))
    return c


def check_vision():
    parent = 'LS_0210'
    times = {20: 4, 30: 6, 60: 11, 120: 21, 180: 31}
    seen = []
    c = Clock(29, parent)
    for pc, label in c.labels[210].items():
        if match := re.match(r'delay\((\d+)\);', label):
            duration = int(match[1])
            interval(29, parent, pc, c.next[210][pc], times[duration])
            seen.append(pc)
    require(len(seen) == 23, ('pausas de LS 210', seen))
    for slot in (1, 2, 3):
        for start, end, movement, count in (
            (0x90c, 0x93d, ('LS_0203', 'LS_0207'), (25, 24, 24)),
            (0xbca, 0xc0d, ('LS_0204', 'LS_0207', 'LS_0208'), (31, 29, 29)),
            (0xdb0, 0xdd0, ('LS_0208',), (26, 25, 25)),
            (0x12e4, 0x1330, ('LS_0204', 'LS_0207', 'LS_0208'), (37, 35, 35))):
            c = interval(29, parent, start, end, count[slot-1], movement, slot)
            if 'LS_0207' in movement:
                blue = [6, 14 if slot == 3 else 15]
                require(c.at(207, 0) == blue and c.at(207, 0x52) == [x+4 for x in blue],
                        ('azul', start, slot))
            if 'LS_0208' in movement:
                green = 21 if start == 0xdb0 else 26 if slot == 1 else 25
                require(c.at(208, 0) == [green] and c.at(208, 0x52) == [green+4], ('verde', slot))
                swap = {0xbca: 0xc00, 0xdb0: 0xdbe, 0x12e4: 0x131a}[start]
                require(c.at(210, swap) == [green+2], ('vidente', slot, swap))
    for start, stop in ((0x8d2, 0xbca), (0xdb0, 0x12e4), (0xddf, 0x7bf)):
        c = Clock(29, parent, start)
        c.end = {(210, stop)}
        c.cycle()
        c.cycle(escape=True)
        require(c.done and c.word(0x773a) == 1, ('Escape', start, stop))
    interval(29, 'LS_0200', 0, 5, 2)
    interval(29, 'LS_0200', 0x1d, 0x21, 11)
    interval(35, 'EN', 0x157, 0x15b, 11)
    print('Vudú, 23 pausas, 12 tramos con hijos, 3 saltos y 3 esperas de la puerta.')


def check_blink():
    for start in (0x61, 0x1b5, 0x313, 0x51f, 0x57f, 0x5d0, 0x743):
        for slot in (1, 2):
            c = interval(23, 'SC_0116', start, start+0xd, 11 if slot == 1 else 10, ('LS_0200',), slot)
            for cycle, pc in enumerate((1, 9, 0x11, 0x19), 1):
                require(c.at(200, pc) == [cycle], ('párpado', pc))
            require(c.at(200, 0x24) == [10], 'fin de LS 200')
    interval(23, 'SC_0116', 0x38, 0x3a, 2)
    interval(23, 'SC_0116', 0x5b0, 0x5bc, 12)
    interval(23, 'SC_0116', 0x6f9, 0x6ff, 2)
    print('SC 116, entrada, 7 esperas del parpadeo con 2 órdenes de ranura y sonrisa.')


def check_hole():
    import json
    _, records = initial_memory()
    hole = records[53, 'OC_0886'][2]
    theft = records[53, 'LS_0211'][2][7:]
    require(hole[19:23] == bytes.fromhex('0a270000'), 'Ir a 886')
    for offset, obj in ((0x77, 890), (0x168, 893), (0x1bf, 890), (0x1cf, 893)):
        require(theft[offset:offset+8] == pack('<BHBBHB', 41, obj, 0, 41, obj, 14), ('retirada', obj))
    # OC 886. La clase 6 distingue el pastel cerrado de la lima en el objeto 893.
    for owner, tool, cake, end in ((1, 1, False, 0x3c), (1, 1, True, 0x54),
                                    (15, 1, False, 0x54), (14, 14, False, 0x6f)):
        c = Clock(53, 'OC_0886', 0x27)
        c.w(0x7732, 1)
        c.cpu.mem_write(DS+0x456a+893, bytes([owner]))
        c.cpu.mem_write(DS+0x456a+890, bytes([tool]))
        c.cpu.mem_write(DS+0x228a+3*893, bytes([32 if cake else 0]))
        c.until([(886, p) for p in (0x3c, 0x54, 0x6f)])
        require(c.events[-1][2] == end, ('OC 886', owner, tool, cake, end))
    for pc, group, key in ((0x54, 'despacho', 'file'), (0x6f, 'mansion', 'refuseHole')):
        messages = json.loads((ROOT / f'game/dialogues/{group}.json').read_bytes())
        require(hole[pc:pc+2] == b'\xd8\x0f' and
                hole[pc+2:].split(b'\0')[0].decode('cp850') == messages[key][0], ('texto de 886', pc))
    print('OC 886, cuatro estados, dos textos y las retiradas de 890 y 893 en las dos rutas.')


def check_hall():
    # Firmas de las llamadas SC de la entrada, los menús y la devolución del control.
    for n, calls in (
        (212, {0x1a: '0a19017803ff', 0x31: '0a1a017803ff', 0x2c9: '0a11010500ff',
               0x2cf: '0a20ff', 0x4e1: '0a11010200ff', 0x8b3: '0a74ff'}),
        (217, {0x05: '0a11010500ff', 0x14: '0a19017902ff', 0x3b: '0a8dff',
               0x68: '0a20ff', 0x35f: '0a11010200ff'})):
        c = Clock(53, f'LS_{n:04}')
        seen = {pc: c.scripts[n][pc:c.next[n][pc]].hex() for pc, line in c.labels[n].items()
                if line.startswith('startScript(')}
        require(seen == calls, ('llamadas', n, seen))
    for n, start, end, ticks in (
        (212, 0x1a, 0x37, 4), (212, 0x64, 0x66, 2), (212, 0xfe, 0xff, 1),
        (212, 0x118, 0x11a, 2), (212, 0x192, 0x194, 2), (212, 0x1ef, 0x1f1, 2),
        (212, 0x51f, 0x520, 1), (212, 0x81a, 0x82a, 10), (212, 0x82d, 0x839, 12),
        (212, 0x8b0, 0x8b3, 2), (217, 0x2e, 0x30, 2), (217, 0x31f, 0x321, 2)):
        c = interval(53, f'LS_{n:04}', start, end, ticks)
        if start == 0x82d:
            require(c.at(n, 0x833) == [6], 'dos sonidos de LS 212')
    for start, end, ticks in (
        (0x7f0, 0x7f2, 2), (0x80b, 0x80d, 2), (0x813, 0x824, 13),
        (0x83d, 0x841, 6), (0x85b, 0x85f, 6), (0x878, 0x891, 19),
        (0x8a4, 0x8a8, 6), (0x8fe, 0x8ff, 1)):
        interval(23, 'SC_0116', start, end, ticks)
    for n, start, end in ((212, 0x15, 0x26f), (212, 0x503, 0x886), (217, 0xf, 0x32c)):
        c = Clock(53, f'LS_{n:04}', start)
        c.end = {(n, end)}
        c.cycle()
        c.cycle(escape=True)
        require(c.done and c.word(0x773a) == 1, ('Escape', n, start, end))
    for trial in range(4):
        c = Clock(53, 'LS_0212', 0x3c0)
        c.w(0x7730+199*2, trial)
        c.until([(212, 0x3c7), (212, 0x426)])
        require(c.events[-1][2] == (0x3c7 if trial else 0x426), ('opción 4', trial))
    for n, start, end, count in ((212, 0x47d, 0x4d2, 5), (217, 0x1e4, 0x2f4, 4)):
        for response in range(count):
            c = Clock(53, f'LS_{n:04}', start)
            c.w(0x7730+193*2, 0)
            for _ in range(4):
                c.cycle()
            c.w(0x7730+193*2, 120+response)
            require(c.until([(n, end)]) == 4 and c.at(n, start) == [0, 1, 2, 3], ('espera', n, response))
            if n == 212:
                require(c.word(0x7730+272*2) == response, ('excusa', response))
                charge = (0x572, 0x5b5, 0x608, 0x652, 0x6d7)[response]
                answer = (0x591, 0x5e0, 0x631, 0x688, 0x6fd)[response]
                c = Clock(53, 'LS_0212', 0x56b)
                c.w(0x7730+272*2, response)
                c.until([(n, 0x71a)])
                require(c.at(n, charge) == [0] and c.at(n, answer) == [0], ('réplicas', response))
            else:
                require(c.at(n, (0x1f5, 0x25e, 0x2ce, 0x2ce)[response]) == [4], ('rama', response))
    print('LS 212 y 217, once llamadas, 20 intervalos con SC 116, tres saltos, cinco y cuatro réplicas.')


def check_waves():
    for number, start, stop, cycles in (
            (203, 0x1b, 0x2f, 9), (203, 0x7e, 0x96, 12),
            (206, 0xd3, 0xda, 3), (206, 0xf1, 0xf8, 3),
            (209, 0, 4, 901), (208, 0x1db, 0x1df, 31)):
        c = interval(42, f'LS_{number:04}', start, stop, cycles)
        if number == 203:
            require(c.at(203, 0x24 if start == 0x1b else 0x86) ==
                    [1 if start == 0x1b else 6], 'ídolo y espada')
    for fixed in (0, 1):
        for room, n, pc, end, cycles in ((42, 200, 0x65, 0x82, 8),
                                         (83, 201, 0x37, 0x73, 4), (83, 203, 0x59, 0x95, 4)):
            c = Clock(room, f'LS_{n:04}', pc)
            require(c.scripts[n][pc:pc+3] == b'\xa8\x33\0', 'VAR_FIXEDDISK')
            c.w(0x7730+51*2, fixed)
            require(c.until([(n, end)]) == cycles*fixed, ('escalera', room, n, fixed))
    print('Salas 42 y 83, espada, ídolo, giro, paseantes, escalera y salida con VAR_FIXEDDISK en 0 y 1.')


def doors():
    for room, n, start, end, close, stop in ((29, 381, 0x35, 0x52, 0x5f, 0x72),
                                             (30, 401, 0x49, 0x66, 0x73, 0x86)):
        name = f'OC_{n:04}'
        a = interval(room, name, start, end, 4)
        b = interval(room, name, close, stop, 2)
        require(a.at(n, start+0xb) == [3] and b.at(n, close+6) == [2], ('bisagra', room))
        if room == 29:
            yield 'puerta', 1, a.at(n, start+0xb)[0]*3, a.tick*3
            yield 'puerta', 0, b.at(n, close+6)[0]*3, b.tick*3


def candles():
    c = Clock(78, 'LS_0200')
    mask, trace = 0, []
    for _ in range(24):
        c.cycle()
        require(len(c.draws) == 8*(c.tick+1), '8 luces por ciclo')
        for tile in c.draws[-8:]:
            require(821 <= tile <= 837, ('luz', tile))
            if tile == 837:
                continue
            bit = 1 << ((tile-821) % 8)
            mask = mask & ~bit if tile < 829 else mask | bit
        trace.append(mask)
    print('Luces, 192 órdenes de dibujo, primeras ocho', *c.draws[:8])
    yield 'velas', *trace


def air():
    c = interval(42, 'LS_0205', 0, 0x1bf, 6128)
    moments = [c.at(205, pc)[0] for pc in (4, 0x4a, 0x58, 0x63, 0x6e, 0xad, 0x16d)]
    require(moments == [4801, 5402, 5703, 5854, 6005, 6041, 6042], ('aire', moments))
    flashes = [t for t, _, pc in c.events if pc in (0x7b, 0x85, 0x8f, 0x99)]
    require(flashes == list(range(6005, 6041, 3)), 'colores')
    yield 'aire', *(t*3 for t in moments[:5]), (moments[5]-6005)*3, (moments[6]-6005)*3
    require([t for t, _, pc in c.events if pc in (0x17c, 0x194, 0x1ac)] ==
            list(range(6042, 6128, 2)), 'elevación')
    yield 'altura', *(height for _, height in c.heights for _ in range(2))


def captions():
    from cartelas_pueblo import clean, frame
    v = clean()
    frame(v, 2)
    v.w(0x7762, 255)
    v.w(0x1ff6, 1)
    v.run(0xa4e, 0xa54)
    def render(page, center, y, color):
        v.w(0x536c, y)
        v.w(0x4ec2, 0xffff)
        rows, units, pixels = v.draw(page, center, y, color, center=True)
        require(units == 60 + 3*sum(map(len, rows)), ('contador', page, units))
        digest = 2166136261
        for index, ink in pixels.items():
            digest = ((digest ^ ((ink << 16) | index))*16777619) & 0xffffffff
        return 'texto', center, color, 3*((units+5)//6), len(pixels), digest

    for room, script, center, offsets in (
        (23, 'SC_0116', 80, (0x3a, 0x75, 0xae, 0xe8, 0x12c, 0x175, 0x2d8, 0x320,
                              0x4ae, 0x52c, 0x58c, 0x5bc, 0x6ff, 0x750)),
        (42, 'LS_0208', 160, (0x59, 0x88, 0xc5, 0xe4, 0xfc, 0x117, 0x131, 0x162, 0x191, 0x1df)),
        (42, 'LS_0210', 160, (0xb, 0x1f))):
        code = v.records[room, script][2][6 if room == 23 else 7:]
        for pc in offsets:
            color = code[pc+3]
            header = bytes((0x14, 255, 1, color)) + (b'\0\x50\0\x08\0' if room == 23 else b'') + b'\x0f'
            require(code.startswith(header, pc), (script, hex(pc), 'cabecera'))
            for page in code[pc+len(header):].split(b'\0')[0].split(b'\xff\x03'):
                yield render(page, center, 8, color)
    code = v.records[53, 'LS_0217'][2][7:]
    for pc in (0x1f5, 0x25e, 0x2ce, 0x302, 0x321):
        hero = pc == 0x321
        header = b'\xd8\x0f' if hero else b'\x14\x09\x0f'
        require(code.startswith(header, pc), ('LS 217', hex(pc)))
        for page in code[pc+len(header):].split(b'\0')[0].split(b'\xff\x03'):
            yield render(page, 100, 25, 15) if hero else render(page, 89, 14, 12)


    # Reserva, sala 34. En EN (00B9) el actor 8 habla con color 11 en
    # (395,110), OC 445 sitúa al protagonista en (413,110), a su derecha.
    from objetos_sueltos import script as source
    from marcha import prepare, order
    from struct import unpack_from
    require(source(34,'EN').startswith(bytes.fromhex(
        '13 08 0a 0e 0b 01 0d ff 11 08 f9 2d 08 22 01 08 8b 01 6e 00'), 0xb9), 'encargado')
    x, y, facing = unpack_from('<hhB', source(34,'OC_0445'), 13)
    foot = order(prepare(397,108,0,34,5), x, y, arrival=facing & 3)[-1][:2]
    require(foot == (413,110), 'destino del arco')
    code = source(34, 'LS_0204')
    for actor, offsets in (
        (8, (0x1e,0x6d,0x8f,0x1e2,0x2da,0x337,0x477,0x4de,0x52a,0x685,0x6b1,0x6c8,
             0x6ee,0x717,0x761,0x76e,0x7aa,0x7e7,0x8b2,0x919,0x94c)),
        (1, (0xbc,0x11e,0x17a,0x217,0x289,0x36b,0x3ba,0x404,0x564,0x5b6,0x620,0x80f,0x854))):
        header = b'\x14\x08\x0f' if actor == 8 else bytes.fromhex('fa 64 00 45 00 00 e4 00 02')
        for pc in offsets:
            require(code.startswith(header, pc), ('LS 204', hex(pc)))
            for page in code[pc+len(header):].split(b'\0')[0].split(b'\xff\x03'):
                yield render(page, 80, 30, 11 if actor == 8 else 15)
    c = interval(34, 'LS_0204', 0x681, 0x685, 11)
    yield 'reserva', 3*c.at(204, 0x685)[0]


def speech_anchors():
    """Contrasta las plantillas usadas en el navegador con configuraciones de la copia."""
    import sys
    from marcha import prepare, order
    from objetos_sueltos import script
    from struct import unpack_from
    from texto_actores import reference
    sys.path.insert(0, str(ROOT/'tests'))
    from tipografia import speech_pattern

    feet = {}
    for room, obj, x, y, zone, dest in (
            (36, 475, 283, 136, 7, (191, 132)), (41, 380, 51, 129, 0, (50, 137)),
            (31, 415, 90, 128, 0, (180, 121)), (31, 417, 90, 128, 0, (180, 121)),
            (31, 416, 125, 136, 0, (90, 128))):
        vm = prepare(x, y, 0, room, zone)
        if room == 36:
            # Jardín con los perros despiertos. El acceso termina ante las
            # seis zonas cerradas, antes de llegar al punto interno de 475.
            for i in range(6):
                vm.cpu.mem_write(0x42000+1+20*i+17, b'\x80')
        tx, ty, facing = unpack_from('<hhB', script(room, f'OC_{obj:04}'), 13)
        feet[obj] = order(vm, tx, ty, arrival=facing & 3)[-1][:2]
        require(feet[obj] == dest, ('punto de habla', obj, feet[obj], dest))

    def cases(records):
        for room, name, offsets, pos, camera, ink in (
                (36, 'LS_0204', (0x2,), feet[475], 0, 15),
                (41, 'LS_0215', (0x24,), feet[380], 0, 15),
                (31, 'OC_0415', (0x81,), feet[415], 0, 15),
                (31, 'OC_0414', (0x4b,), feet[416], 0, 15),
                (31, 'LS_0202', (0x16d5, 0x1754, 0x17c7), (54, 125), 0, 14),
                (31, 'LS_0202', (0xef4,), (262, 120), 0, 12),
                (31, 'SC_0067', (0x15f,), (98, 127), 0, 15),
                (29, 'LS_0210', (0x39,), (360, 100), 176, 2),
                (32, 'LS_0200', (0x551,), (175, 134), 0, 12),
                (42, 'LS_0203', (0x48,), (252, 128), 0, 15),
                (83, 'LS_0201', (0x82,), (245, 121), 0, 15)):
            code = script(room, name)
            for start in offsets:
                require(code[start-1] == 15, ('texto de voz', name, start))
                for raw in code[start:code.index(0,start)].split(b'\xff\x03'):
                    yield *pos, camera, ink, raw

    count = pixels = 0
    for x, y, left, color, raw, rows, ink in reference(cases, face=2):
        center = max(80, min(x-left, 240))
        expected = speech_pattern(raw.decode('cp850'), center, max(1, y-80))
        require({y*320+x:color if c == 1 else 0 for (x,y), c in expected.items()} == ink,
                ('posición y contorno', x, y, left, rows))
        count += 1
        pixels += len(ink)
    print('Plantillas de navegador,', count, 'páginas,', pixels, 'píxeles.')


def street_calls():
    """LS 203. Situar la cámara, ejecutar las expresiones y esperar cada mensaje."""
    from cartelas_pueblo import clean, frame
    from objetos_sueltos import Room, script

    house = Room(34, 448)
    house.put(0x7740, 13)
    house.put(0x5be8, 34)
    house.put(0x4f78, 34)
    house.put(0x38c4, 255)
    for x, y, d in ((612, 103, 0), (612, 119, 16), (462, 112, 150), (463, 113, 149),
                    (761, 113, 149), (762, 113, 150)):
        house.put(0x3d1c, x)
        house.put(0x3d90, y)
        require(house.dispatch(script(34, 'LS_0203'), 2) == 9 and house.word(0x7730) == d,
                ('distancia al callejón', x, y, d))

    v = clean()
    frame(v, 2)
    v.w(0x7762, 255)
    v.w(0x1ff6, 1)
    v.run(0xa4e, 0xa54)

    class Call(Clock):
        def dispatch(self, uc, *args):
            pc = self.word(0x6f5a)-1
            code = self.scripts[203]
            if (203, pc) in self.end:
                return super().dispatch(uc, *args)
            if code[pc] in (0xac, 0x2b) or code[pc:pc+2] == b'\xae\x02':
                self.events.append((self.tick, 203, pc))
                return
            if code[pc] == 0x14:
                x = self.word(0x6240+34+2)
                require(code[pc:pc+10] == bytes.fromhex('14ff010c8001404e000f'), ('llamada', pc))
                v.w(0x536c, 78)
                v.w(0x4ec2, 0xffff)
                raw = code[pc+10:code.index(0, pc+10)]
                _, units, ink = v.draw(raw, x, 78, 12, center=True)
                self.w(0x5978, units)
                self.cpu.mem_write(DS+0x4ddd, b'\1')
                self.w(0x7736, 255)
                digest = 2166136261
                for index, color in ink.items():
                    digest = ((digest ^ ((color << 16) | index))*16777619) & 0xffffffff
                self.calls.append(('llamada', self.tick*3, x, len(ink), digest))
            super().dispatch(uc, *args)

    for k in range(3, 9):
        delay = Call(34, 'LS_0203', 0x104)
        delay.w(0x6240+34, 60*k)
        ticks = delay.until([(203, 0x107)])
        require(ticks == 10*k+1, ('espera entre llamadas', k))
        if k == 3:
            shortest = ticks*3
    for left in (368, 448, 480):
        for start in (0xaf, 0x1b):
            c = Call(34, 'LS_0203', start)
            c.calls = []
            c.w(0x21dc, left+160)
            c.run(0x434, 0x43a)
            elapsed = c.until([(203, 0xf3)])
            yield from c.calls
            yield 'descanso', elapsed*3, shortest


def rope():
    from bloques import children
    from marcha import prepare
    m = prepare(150, 128, 0, 42, 1)
    cpu = m.cpu
    _, records = initial_memory()
    # Contraste estático del trayecto entre la orden y LS 203. El 586 está en la
    # sala y carece de las clases 136 y 138 que omitirían walkActorToObject.
    directory, = [b for _, tag, b in children((ROOT / 'MONKEY/000.LFL').read_bytes(), 0) if tag == b'0O']
    require(directory[8+4*586:12+4*586] == bytes.fromhex('0200000f'), '0O 586')
    order = records[10, 'SC_0002'][2][6:]
    require(order[0x29f:0x2f0] == bytes.fromhex(
        '90000004404800000f0037002805a0036030009d0440018800ff040080185700 '
        '9d0440018a00ff1100fe034014001500ae810340184000180900 '
        'f603400440 ae810340 f4000003400440 44000010002600'), 'SC 2 espera al actor')
    require(order[0x395:0x3a6] == bytes.fromhex('9a07000140f701400040810240810040ff'),
            'SC 2 ejecuta el verbo')
    idol = records[42, 'OC_0586'][2]
    require(idol[25:28] == bytes.fromhex('0b2c00') and
            idol[0x2c:0x3b] == bytes.fromhex('1000004a024800000f0006000acbff'), 'OC 586 inicia LS 203')
    require(records[42, 'LS_0203'][2][7:7+0x27] == bytes.fromhex(
        '40ff62cd3001000062d1680000d0a8000003000ad2ff62c92d0b00910100fa9101000880504a02'),
        'LS 203 cancela aire, visita y cuerda antes de recoger')
    cpu.mem_write(0x41000, records[42, 'LS_0204'][2][7:])
    # EN 00C6 cierra la zona 0 para el jugador atado. BX empieza con el número de zonas.
    cpu.mem_write(0x42000+1+17, b'\x80')

    def w(a, value):
        cpu.mem_write(DS+a, pack('<H', value))

    def b(a, value):
        cpu.mem_write(DS+a, bytes([value]))

    def read(a):
        return int.from_bytes(cpu.mem_read(DS+a, 2), 'little')

    w(0x7740, 13)
    b(0x6000, 1)
    objects = {int(n[3:]): data[2] for (room, n), data in records.items()
               if room == 42 and n.startswith('OC_')}
    b(0x3eac, len(objects))
    for i, (obj, block) in enumerate(objects.items(), 1):
        b(0x456a+obj, 15)
        w(0x4124+2*i, obj)
        w(0x4354+4*i, i*256)
        w(0x4356+4*i, 0)
        cpu.mem_write(0x42000+i*256, block)
        cpu.mem_write(DS+0x3fc6+i*2, block[13:15])
        cpu.mem_write(DS+0x4052+i*2, block[15:17])
        b(0x40de+i, block[17] & 3)
    expected = {585: 184, 586: 137, **dict.fromkeys(range(587, 592), 74),
                944: 74, 945: 74, **dict.fromkeys(range(946, 951), 184)}
    observed = {}
    for obj in objects:
        w(0x6240+34+6, obj)
        w(0x6f5a, 0x13)
        w(0x6f5c, 0x4100)
        b(0x2e92, 1)
        m.run(0x64fe, 0x652a, limit=100000)
        observed[obj] = read(0x7730+2*163)
        require(read(0x59e4) == 128, ('altura de la cuerda', obj))
    require(observed == expected, ('cuerda', observed))
    print('LS 204, X de los 14 objetos', sorted(observed.items()))


def layers(room, number, facing, commands):
    from capas_marcha import costume
    from marcha import prepare
    cine = prepare(68, 142, facing, room, 0)
    paint = costume(cine, number, facing)
    cpu = cine.cpu
    previous = None
    for pose, count in commands:
        cpu.mem_write(DS+0x2e92, b'\1')
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.mem_write(0x3f004, pack('<H', 4*pose+facing))
        cine.run(0xd80a, 0xd928)
        for i in range(count):
            drawing = cpu.mem_read(DS+0x7713, 1)[0]
            current, cells = paint()
            require(current == pose, ('acción', number, pose, current))
            if drawing:
                previous = cells
            require(previous is not None, ('celdas', number, pose, i))
            yield 'traje', number, pose, *(n for pair in previous for n in pair)


def dog_notice():
    from objetos_sueltos import Room, script
    emit, hide = script(36, 'LS_0201'), script(36, 'LS_0203')
    # Tres ternas de prueba distintas. Se observa la pila al llamar a SC 4
    # para comprobar que llegan los tres argumentos en el mismo orden.
    for args in ((1, 110, 1), (2, 473, 2), (4, 111, 0)):
        vm = Room(36)
        require(vm.dispatch(emit, 0xc2) == 0xc9 and vm.state(476) == 31, 'dibujar aviso')
        require(vm.dispatch(emit, 0x1a8) == 0x1ad and vm.word(0x7770) == 203, 'instalar LS 203')
        page = vm.draw()
        require(vm.orders == [476] and page[0] != vm.back[0], 'aviso visible')
        vm.cpu.mem_write(vm.ds+0x6240, pack('<HHH', *args))
        vm.cpu.mem_write(vm.ds+0x6000, b'\0')
        vm.put(0x60ca, 203)
        vm.cpu.reg_write(UC_X86_REG_SS, vm.ds >> 4)
        require(vm.dispatch(hide, 0) == 5 and vm.dispatch(hide, 5) == 9, 'quitar aviso')
        require(vm.dispatch(hide, 9, 0x778b) == 21, 'llamar al controlador')
        sp = vm.cpu.reg_read(UC_X86_REG_SP)
        require(vm.word(0x7770) == vm.word(sp) == 4, 'restaurar SC 4')
        require(tuple(vm.word(vm.word(sp+6)+2*i) for i in range(3)) == args, 'reenviar evento')
        require(vm.state(476) == 15 and vm.draw() == vm.back, 'restaurar fondo y máscaras')


def dogs_and_pouring():
    dog_notice()
    dog = interval(36, 'LS_0201', 0x15, 0x62, 61)
    require([dog.at(201, pc)[0] for pc in (0x29, 0x4d, 0x54, 0x5b)] == [6, 18, 29, 40],
            'carne, comida y masticación')
    dog = interval(36, 'LS_0201', 0x91, 0xca, 27)
    require(dog.at(201, 0xb7) == [15] and dog.at(201, 0xc2) == [26], 'sueño y aviso')
    for room, n, pc, end, samples in ((36, 202, 0xd, 0x10, range(20, 41)),
                                       (42, 207, 0xa6, 0xa9, (60, 120, 180, 240))):
        for value in samples:
            c = Clock(room, f'LS_{n:04}', pc)
            c.w(0x6240+34+4, value)
            require(c.until([(n, end)]) == value//6+1, ('delayVariable', room, value))
    yield from layers(36, 19, 2, ((9, 11), (10, 11), (11, 21), (13, 15)))
    yield from layers(31, 47, 0, ((3, 9), (6, 3), (7, 22)))
    c = interval(36, 'LS_0204', 0xa, 0x62, 30)
    require(c.scripts[204][2:8] == b'Woof.\0' and len(c.barks) == 15, 'LS 204')
    for tick, x, y, ink in c.barks:
        yield 'ladrido', 39+tick*3, x, y, ink


def encounters():
    from marcha import prepare
    for room, script, pc, actor, start, target, toward, expected in (
        (31, 'LS_0208', 0x62, 1, (98, 127), 4, (150, 136), (125, 136)),
        (31, 'LS_0208', 0x182, 4, (150, 136), 1, (125, 136), (170, 136)),
        (31, 'LS_0202', 0xf47, 9, (262, 120), 1, (90, 128), (140, 128)),
        (32, 'LS_0200', 0x2b9, 9, (150, 134), 1, (200, 134), (175, 134))):
        c = Clock(room, script)
        m = prepare(*start, 1, room, 0)
        cpu = m.cpu

        def w(a, value):
            cpu.mem_write(DS+a, pack('<H', value))

        def b(a, value):
            cpu.mem_write(DS+a, bytes([value]))

        def read(a):
            return int.from_bytes(cpu.mem_read(DS+a, 2), 'little')

        for i, (x, y) in ((actor, start), (target, toward)):
            b(0x5be7+i, room)
            w(0x3d1a+i*2, x)
            w(0x3d8e+i*2, y)
            w(0x38c2+i*2, 255)
            b(0x4f54+i, 0)
            b(0x3108+i, 0)
            w(0x4fc0+i*2, 8)
            w(0x4ffc+i*2, 2)
        w(0x7732, 1)
        w(0x7740, 13)
        b(0x6000, 1)
        w(0x6f5a, pc)
        w(0x6f5c, 0x4500)
        cpu.mem_write(0x45000, c.scripts[c.number(script)])
        targets = []

        def capture(cpu, *args):
            targets.append((read(0x563c), read(0x59e4)))

        # Leer el destino antes y después del ajuste a los polígonos de suelo.
        for ip in (0x82c3, 0x82e4):
            cpu.hook_add(UC_HOOK_CODE, capture, begin=ip, end=ip)
        m.run(0x64fe, 0x652a, limit=100000)
        require(targets == [expected, expected], ('acercamiento', room, pc, targets))
        print(room, script, hex(pc), 'destino', targets[-1])

    for room, script, start, end, expected in (
        (32, 'LS_0200', 0x64, 0x68, 6), (32, 'LS_0200', 0x5ed, 0x5ef, 2),
        (32, 'LS_0200', 0x620, 0x621, 1), (31, 'LS_0202', 0xee0, 0xee3, 3),
        (31, 'LS_0209', 0x51a, 0x51c, 2), (31, 'LS_0209', 0x5a4, 0x5af, 4),
        (31, 'LS_0208', 0x5d, 0x62, 5), (31, 'LS_0208', 0x171, 0x175, 11),
        (31, 'LS_0208', 0x1a2, 0x1a4, 2), (31, 'LS_0208', 0x24f, 0x258, 12),
        (31, 'LS_0208', 0x28d, 0x28e, 1), (31, 'SC_0067', 0x9e, 0xb4, 9),
        (31, 'SC_0067', 0xb8, 0xbb, 3), (31, 'SC_0067', 0xf0, 0xf4, 3),
        (31, 'SC_0067', 0x130, 0x146, 20), (31, 'SC_0067', 0x153, 0x157, 6),
        (31, 'SC_0067', 0x169, 0x16d, 21), (31, 'SC_0067', 0x20a, 0x210, 6),
        (31, 'SC_0067', 0x2b9, 0x2bd, 11), (31, 'SC_0067', 0x327, 0x332, 5),
        (31, 'SC_0067', 0x375, 0x38b, 20), (31, 'SC_0067', 0x391, 0x395, 11),
        (31, 'SC_0067', 0x3cf, 0x3da, 22)):
        c = interval(room, script, start, end, expected)
        if start in (0x130, 0x375):
            require(c.at(67, 0x135 if start == 0x130 else 0x37a) == [5], 'efecto 47')


def palettes():
    c = interval(42, 'LS_0205', 0x4a, 0x17c, 640)
    colors = {}
    updates = {}
    for tick, _, pc in c.events:
        if pc not in (0x4a, 0x58, 0x63, 0x7b, 0x85, 0x8f, 0x99, 0x16d):
            continue
        block = c.scripts[205][pc:c.next[205][pc]]
        require(block.startswith(b'\x93\x01\0') and block[-1] == 255, 'paleta del protagonista')
        for i in range(3, len(block)-1, 3):
            require(block[i] == 13, 'ActorOps.Palette')
            colors[block[i+1]] = block[i+2]
        updates[tick] = colors[4], colors[12]
    for tick in (0, 301, 452):
        yield 'paleta', *updates[tick]
    sample = []
    for tick in range(603, 641):
        if tick in updates:
            pair = updates[tick]
        sample.extend(pair)
    yield 'paleta', *sample


def draw_order():
    from pasos import Original
    from struct import unpack
    from itertools import product
    vm = Original()
    cpu = vm.cpu
    cpu.mem_write(DS+0x4f78, bytes([42]))
    for a, b, shoal, walkers, tied in product((70, 80, 120), (70, 80, 120),
                                               (0, 80), (False, True), (False, True)):
        actors = {1: 128, 3: a, 4: b, 8: 120}
        if shoal:
            actors[5] = shoal
        if walkers:
            actors.update({6: 26, 7: 26})
        if tied:
            actors[11] = 144
        cpu.mem_write(DS+0x5be8, bytes(42 if i in actors else 0 for i in range(1, 13)))
        cpu.mem_write(DS+0x3d90, pack('<12h', *(actors.get(i, 0) for i in range(1, 13))))
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(0xb83e, 0xb8b4, limit=10000)
        n = len(actors)
        ids = unpack(f'<{n}H', cpu.mem_read(DS+0x5018, 2*n))
        require(sorted(ids) == sorted(actors), ('actores presentes', actors))
        yield 'orden', *ids


def walk_cycles():
    from marcha import prepare, order
    for room, x, y, tx, ty, speed in (
            (42, -25, 26, 170, 26, 8), (42, 355, 26, 190, 26, 8),
            (42, 150, 130, 74, 128, 4), (32, 0, 122, 100, 134, 8),
            (32, 150, 134, 175, 134, 8), (32, 175, 134, 125, 134, 8),
            (32, 125, 134, 0, 134, 8), (31, 15, 118, 54, 125, 8),
            (31, 72, 136, 150, 136, 8), (31, 150, 136, 200, 136, 8),
            (31, 150, 136, 170, 136, 8)):
        direct = speed != 4
        player = prepare(x, y, 1, room, 0 if direct else 1, direct)
        player.cpu.mem_write(DS+0x4fc2, pack('<H', speed))
        player.cpu.mem_write(DS+0x4ffe, pack('<H', 2))
        path = order(player, tx, ty)
        yield 'marcha', *(coordinate for point in path for coordinate in point[:3])


def corridor():
    from bloques import children, read_block, transform
    from marcha import prepare, order
    from pasos import Original
    from profundidad import table
    from struct import unpack_from
    _, records = initial_memory()
    data = (ROOT / 'MONKEY/DISK03.LEC').read_bytes().translate(transform)
    room = next(block for _, tag, block in children(data, 6)
                if tag == b'LF' and unpack_from('<H', block, 6)[0] == 31)
    ro = read_block(room, 8)[1]
    tables = {tag: block for _, tag, block in children(ro, 6) if tag in (b'SA', b'BX')}
    bx = tables[b'BX']
    require(bx == (ROOT / 'src/salas/DISK_0003/LE/LF_0031/RO/BX').read_bytes(), 'BX 31')
    require(records[31, 'LS_0202'][2][7+0xecf:7+0xeef] == bytes.fromhex(
        '13090a01170e0cff2d091f0109210174008080801e0906017800ae01091109f4'), 'LS 202 sheriff')
    require(records[31, 'LS_0209'][2][7+0x50e:7+0x51c] == bytes.fromhex(
        '1e0906017800ae01091109f48080'), 'LS 209 regreso')
    x, y, facing = unpack_from('<hhB', records[31, 'OC_0413'][2], 13)
    # LS 202 inicializa el actor 9 con las clases de partida. La sonda reserva
    # su primera ranura para ese actor. BX y SA ocupan segmentos distintos.
    scale = table(Original(), unpack_from('<hhhh', tables[b'SA'], 6))
    actor = prepare(289, 116, 0, 31, 3)
    actor.cpu.mem_write(0x43006, scale)
    actor.cpu.mem_write(DS+0x6fb2, pack('<HH', 0, 0x4300))
    actor.cpu.mem_write(DS+0x38c4, pack('<H', 32768))
    place = bytearray(records[31, 'LS_0202'][2][7+0xeda:7+0xee0])
    place[1] = 1
    actor.cpu.mem_write(0x41000, bytes(place))
    actor.cpu.mem_write(DS+0x6f5a, pack('<HH', 0, 0x4100))
    actor.cpu.mem_write(DS+0x2e92, bytes([1]))
    actor.run(0x64fe, 0x652a, limit=80000)
    require((actor.read(0x3d1a), actor.read(0x3d8e), actor.cpu.mem_read(DS+0x4f55, 1)[0]) ==
            (288, 117, 3), 'putActor del sheriff')
    for tx, ty, arrival in ((262, 120, 255), (140, 128, 255), (262, 120, 255), (x, y, facing & 3)):
        if arrival != 255:
            # La advertencia en 0517 mira a la izquierda.
            actor.cpu.mem_write(DS+0x4e25, bytes(1))
        samples = []
        for px, py, direction, zone, _ in order(actor, tx, ty, arrival=arrival):
            require(unpack_from('<H', bx, 7+20*zone+18)[0] == 32768, ('SA pasillo', zone))
            samples.extend((px, py, direction, zone, scale[py], bx[7+20*zone+16]))
        yield 'pasillo', *samples
    # Después de SC 67, 01BA y 01EF, el actor 4 marcha fuera de la celda
    # sin clases 22 ni 21. Ambos finales ordenan caminar al objeto 413.
    for start, direction in ((200, 2), (170, 0)):
        otis = prepare(start, 136, direction, 31, 0)
        otis.cpu.mem_write(0x43006, scale)
        otis.cpu.mem_write(DS+0x6fb2, pack('<HH', 0, 0x4300))
        otis.cpu.mem_write(DS+0x38c4, pack('<H', 32768))
        samples = []
        for px, py, direction, zone, _ in order(otis, x, y, arrival=facing & 3):
            require(unpack_from('<H', bx, 7+20*zone+18)[0] == 32768, ('SA Otis', zone))
            samples.extend((px, py, direction, zone, scale[py], bx[7+20*zone+16]))
        yield 'salida', *samples
    yield from rat_cycles(bx, scale)
    yield from otis_cycles(scale)


def jail_actor(actor, x, y, facing, scale, entering=False):
    from marcha_pueblo import machine
    vm, _ = machine(31, x, y, 0, facing)
    cpu = vm.cpu
    cpu.mem_write(DS+0x6000, b'\xff')
    cpu.mem_write(DS+0x7704, pack('<HH', 0, 0x4000))
    if entering:
        cpu.mem_write(DS+0x5be8, b'\0')
    cpu.mem_write(0x43006, scale)

    def dispatch(code):
        # La primera ranura toma el papel del actor 2 o 4. Las órdenes
        # para VAR_EGO se ejecutan sin sustituir el byte del actor.
        if actor != 1:
            require(code[1] == actor, ('actor de la cárcel', code.hex()))
            code = code[:1]+b'\1'+code[2:]
        cpu.mem_write(0x40000, code)
        cpu.mem_write(DS+0x6f5a, pack('<HH', 0, 0x4000))
        cpu.mem_write(DS+0x2e92, b'\1')
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(0x64fe, 0x652a, limit=50000)
        require(vm.read(0x6f58) == len(code), ('orden de la cárcel', code.hex()))
    return vm, dispatch


def otis_cycles(scale):
    from capas_marcha import prepare_costume
    from marcha import advance, order
    from objetos_sueltos import script
    sc, ls = script(31, 'SC_0067'), script(31, 'LS_0208')
    patrol, init = script(31, 'LS_0200'), script(31, 'LS_0201')
    vm, dispatch = jail_actor(4, 21, 122, 0, scale, entering=True)
    for start, end in ((0, 4), (4, 11), (11, 0x14)):
        dispatch(init[start:end])
    prepare_costume(vm, 13, 0)
    for start, end in ((0x36, 0x40), (0x40, 0x43), (0x43, 0x49)):
        dispatch(init[start:end])

    def sample(path):
        return 'otis', *(n for px, py, face, zone, flags in path for n in (px, py, face, int(flags == 4)))

    for code in (patrol[10:16], patrol[19:25]):
        dispatch(code)
        yield sample(advance(vm))
    dispatch(sc[0x7f:0x85])
    advance(vm)
    dispatch(sc[0x1ba:0x1c1])
    dispatch(sc[0x1cb:0x1d1])
    yield sample(advance(vm))
    dispatch(sc[0x1ef:0x1f6])
    dispatch(sc[0x1f6:0x1fc])
    for start, turn in ((0x204, 0x217), (0x23a, 0x243)):
        dispatch(sc[start:start+6])
        path = advance(vm)
        # Al reanudarse WaitForActor se ordena el giro sin una cesión entre
        # ambos. El último punto ya tiene la marca 4 al finalizar el guion.
        dispatch(sc[turn:turn+3])
        path[-1] = (*path[-1][:4], vm.cpu.mem_read(DS+0x4dcf, 1)[0])
        yield sample(path)
        yield sample(advance(vm))
    dispatch(sc[0x254:0x257])
    yield sample(advance(vm))
    # Sin promesa se retoma la despedida en 150,136 mirando a la izquierda.
    # encounters() comprueba el destino 170,136 de LS 208 en 0182.
    vm, dispatch = jail_actor(4, 150, 136, 0, scale)
    prepare_costume(vm, 13, 0)
    yield sample(order(vm, 170, 136))
    dispatch(ls[0x19f:0x1a2])
    yield sample(advance(vm))
    for code, facing in ((sc[0x210:0x214], 2), (sc[0x2bd:0x2c1], 1),
                         (sc[0x323:0x327], 1), (sc[0x3b5:0x3b9], 0),
                         (ls[0x240:0x244], 1), (ls[0x24b:0x24f], 0),
                         (ls[0x253:0x257], 1), (ls[0x289:0x28d], 2)):
        vm, dispatch = jail_actor(1, 125, 136, facing, scale)
        dispatch(code)
        path = advance(vm)
        yield 'giro', *(n for _, _, face, _, flags in path for n in (face, int(flags == 4)))


def rat_cycles(bx, scale):
    from capas_marcha import prepare_costume
    from marcha import advance, order
    from objetos_sueltos import script
    from struct import unpack_from

    sc = script(31, 'SC_0067')
    rat = script(31, 'LS_0205')
    patrol = script(31, 'LS_0204')
    spray = script(31, 'LS_0206')
    x, y, facing = unpack_from('<hhB', script(31, 'OC_0413'), 13)
    for start, end, duration in ((0x327, 0x337, 6), (0x337, 0x33f, 0), (0x348, 0x356, 4),
                                 (0x3cf, 0x3d3, 11), (0x3d3, 0x3da, 11), (0x3ef, 0x3ff, 3)):
        interval(31, 'SC_0067', start, end, duration)
    for value in range(25, 151):
        c = Clock(31, 'LS_0204', 0x44)
        c.w(0x6240+34, value)
        require(c.until([(204, 0x47)]) == value//6+1, ('reposo de la rata', value))
    for sprayed in (False, True):
        vm, dispatch = jail_actor(2, 126, 112, 0, scale, entering=True)

        dispatch(rat[:8])
        prepare_costume(vm, 42, 0)
        for start, end in ((8, 0x12), (0x12, 0x15), (0x15, 0x1b), (0x1b, 0x1e)):
            dispatch(rat[start:end])
        dispatch(patrol[0x2b:0x31])
        outward = advance(vm)
        if sprayed:
            dispatch(spray[7:15])
        dispatch(sc[0x337:0x33d])
        back = advance(vm)
        dispatch(sc[0x3a5:0x3ac])
        dispatch(sc[0x3ac:0x3b2])
        door = advance(vm)
        require(tuple(map(len, (outward, back, door))) == (6, 4 if sprayed else 5, 7),
                'tramos de la rata')
        for path in (outward, back, door):
            yield 'rata', *(value for point in path for value in point[:3])
        for start, end in ((0x3b9, 0x3bc), (0x3bc, 0x3c3), (0x3c3, 0x3c9), (0x3d3, 0x3d6)):
            dispatch(sc[start:end])
        turn = advance(vm)
        dispatch(sc[0x3da:0x3df])
        exit_path = order(vm, x, y, arrival=facing & 3)
        require((len(turn), len(exit_path)) == (3, 14 if sprayed else 17), 'salida de la rata')
        for path in (turn, exit_path):
            samples = []
            for px, py, direction, zone, _ in path:
                require(unpack_from('<H', bx, 7+20*zone+18)[0] == 32768, ('SA rata', zone))
                samples.extend((px, py, direction, zone, scale[py], bx[7+20*zone+16]))
            yield 'rata', *samples


def hall_cycles():
    from marcha import order
    from marcha_pueblo import machine
    for start, targets in (
        ((533, 59, 2), ((510, 82), (487, 106), (425, 125, 0), (400, 131),
                        (375, 131), (344, 131, 1), (200, 131))),
        ((460, 120, 2), ((400, 125), (375, 131, 1), (350, 131, 1), (325, 131, 1))),
        ((540, 28, 2), ((400, 131), (300, 131))),
        ((91, 97, 3), ((100, 105),)),
        ((325, 131, 0), ((335, 131, 1), (350, 131), (365, 131)))):
        x, y, facing = start
        actor, _ = machine(53, x, y, 0, facing)
        cpu = actor.cpu
        # EN 0028, suelo después de los dos robos. putActor real proyecta
        # sobre el tramo transitable antes de aplicar la primera orden.
        cpu.mem_write(0x42000+1+20*15+17, bytes([128]))
        instruction = pack('<BBhh', 1, 1, x, y)
        if (x, y) == (460, 120):
            window = initial_memory()[1][53, 'LS_0215'][2][7:]
            instruction = window[0x67:0x6e]
            require(instruction == pack('<BHhh', 0x81, 1, x, y), 'LS 215, 0067')
        cpu.mem_write(0x41000, instruction)
        cpu.mem_write(DS+0x6f5a, pack('<HH', 0, 0x4100))
        cpu.mem_write(DS+0x2e92, bytes([1]))
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        actor.run(0x64fe, 0x652a, limit=80000)
        if (x, y) == (460, 120):
            pos = actor.read(0x3d1a), actor.read(0x3d8e), cpu.mem_read(DS+0x4f55, 1)[0]
            require(pos == (459, 121, 6), ('LS 215, aterrizaje', pos))
        for tx, ty, *turn in targets:
            if turn:
                cpu.mem_write(DS+0x4e25, bytes(turn))
            frames = order(actor, tx, ty)
            yield 'recibidor', *(v for frame in frames for v in frame[:3])


class Parallel(Clock):
    """Réplicas activas de LS 202 o LS 207 en las ranuras de entrada."""

    def __init__(self, room, script, arguments):
        super().__init__(room, script)
        for slot, args in enumerate(arguments, 1):
            self.cpu.mem_write(DS+0x6052+slot, b'\2')
            self.cpu.mem_write(DS+0x60b6+slot, b'\2')
            self.cpu.mem_write(DS+0x6066+4*slot, bytes(4))
            self.w(0x60ca+2*slot, self.number(script))
            self.w(0x6002+4*slot, 0)
            self.w(0x6004+4*slot, 0)
            for i, value in enumerate(args):
                self.w(0x6240+34*slot+2*i, value)

    def dispatch(self, uc, *args):
        slot = uc.mem_read(DS+0x6000, 1)[0]
        pc = self.word(0x6f5a)-1
        local = 0x6240+34*slot
        if self.room == 31:
            if pc in (0, 0xd):
                return
            if pc == 0x13:
                # Modelar qué objeto queda a uno tras dibujar una llama.
                obj = self.word(local+2)
                base = self.word(local)
                require(0 <= obj-base < 3, ('antorcha', slot, obj, base))
                self.draws.append(obj-base)
                for i in range(base, base+3):
                    uc.mem_write(DS+0x456a+i, bytes([31 if obj == i else 15]))
        if self.room == 36:
            if pc in (0, 0x1d):
                return
            if pc == 0x10:
                self.draws.append(self.word(local))
        super().dispatch(uc, *args)


def torches_and_idle():
    from capas_marcha import costume
    from marcha import prepare
    torch = Parallel(31, 'LS_0207', ((424,), (427,), (430,)))
    torch.cpu.mem_write(DS+0x456a+424, bytes([15]*9))
    yard = Parallel(36, 'LS_0202', ((4, 7), (5, 15), (6, 11), (7, 14), (8, 12)))
    dog = prepare(68, 142, 2, 36, 0)
    paint = costume(dog, 19, 2)
    previous = None
    for tick in range(96):
        torch.draws.clear()
        torch.cycle()
        require(len(torch.draws) == 3, ('tres antorchas', tick))
        yield 'llamas', *torch.draws
        yard.draws.clear()
        yard.cycle()
        for pose in yard.draws:
            dog.cpu.mem_write(DS+0x2e92, b'\1')
            dog.cpu.reg_write(UC_X86_REG_SP, 0xf000)
            dog.cpu.mem_write(0x3f004, pack('<H', 4*pose+2))
            dog.run(0xd80a, 0xd928)
        drawing = dog.cpu.mem_read(DS+0x7713, 1)[0]
        _, cells = paint()
        if drawing:
            previous = cells
        require(previous is not None, ('reposo', tick))
        yield 'reposo', *(n for pair in previous for n in pair)


def main():
    import argparse
    import subprocess
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparar', help='ejecutable de tests/pueblo.cpp')
    args = parser.parse_args()
    check_vision()
    check_blink()
    check_hole()
    check_hall()
    check_waves()
    speech_anchors()
    rope()
    encounters()
    trace = [*captions(), *street_calls(), *candles(), *doors(), *air(), *dogs_and_pouring(),
             *palettes(), *draw_order(), *walk_cycles(), *corridor(), *hall_cycles(), *torches_and_idle()]
    require(len(trace) == 557, ('registros', len(trace)))
    if args.comparar:
        out = subprocess.check_output([args.comparar, '--reloj-pueblo'], text=True)
        actual = out.splitlines()
        require(len(actual) == len(trace), ('número de registros', len(actual), len(trace)))
        errors = []
        for i, (a, b) in enumerate(zip(trace, actual), 1):
            if ' '.join(map(str, a)) != b:
                errors.append((i, a, b))
        require(not errors, ('DOS / Isla', len(errors), errors[:5]))
        print(f'DOS e Isla coinciden en {len(trace)} registros, incluidas 108 páginas VGA y 188 muestras de trajes.')
    else:
        for record in trace:
            print(*record)


if __name__ == '__main__':
    main()
