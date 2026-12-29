"""VGA de cubierta contra auditoria_mar.cpp. Solo lee los discos del usuario."""
import argparse
from collections import Counter
from functools import lru_cache
from pathlib import Path
import subprocess

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from fuentes_comercio import DS, Fonts, source
from ordenes_barco import Machine
from reloj_barco import animation, timeline
from reloj_mirador import require
from voces_taberna import Voices

CREW = 'LS_0204'
OBJECT = 'OC_0267'
ACTORS = ((8, 69), (4, 71), (5, 70))
BITS = (328, 329, 330, 331, 333, 502)
ROWS = (0x1c1, 0x211, 0x278, 0x2f4, 0x35b, 0x3d7, 0x580, 0x5c7)


def compare_pixels(kind, got, ref):
    expected = set(ref)
    actual = set(got)
    require(expected == actual, (kind, len(expected), len(actual),
                                 sorted(expected-actual)[:4], sorted(actual-expected)[:4]))


@lru_cache(None)
def cells(number, orders):
    # Cada orden recibe el tiempo transcurrido hasta la siguiente en ciclos.
    frames = animation(number, 2, orders)[0]
    return [tuple(dict(frame)[i] for i in (3, 4, 5)) for frame in frames]


def layers(tick, poses):
    columns = []
    for actor, number in ACTORS:
        events = {0: 3}
        events.update({t: pose for t, a, pose in poses if a == actor})
        timed = sorted(events.items())
        orders = tuple((pose, (end-t)//3) for (t, pose), (end, _) in
                       zip(timed, timed[1:]+[(tick+3, None)]))
        columns.append(cells(number, orders))
    return [a+b+c for a, b, c in zip(*columns, strict=True)]


@lru_cache(None)
def intervals(start, stop, actions=()):
    # El planificador ejecuta las demoras y cesiones. La sonda lleva cada
    # animateCostume al intérprete de capas con la hora de despacho medida.
    skip = {i: i+3 for i in actions}
    return timeline(19, CREW, start, stop, keep=skip, skip=skip)


def freeze():
    m = Machine()
    def assigned(cpu, *_):
        # Cerrar el despacho tras reservar la ranura. La ejecución inferior
        # arranca con la demora de esa misma instancia cargada en memoria.
        cpu.reg_write(UC_X86_REG_IP, 0x652a)
    m.cpu.hook_add(UC_HOOK_CODE, assigned, begin=0x6c3d, end=0x6c3d)
    m.value(0x7756, 6)
    m.value(0x7704, 0)
    m.value(0x7706, 0x4000)
    m.byte(0x44e3, 0)
    def advance(n):
        for _ in range(n):
            m.value(0x2ed0, 24)
            m.run(0x3e8, 0x423)
    for name, pc in (('OC_0260', 0x27), ('OC_0264', 0xc9)):
        for mode in (0, 1, 2, 3):
            m.byte(0x6053, 2)
            m.byte(0x60b7, 2)
            m.byte(0x6054, 0)
            m.byte(0x6055, 0)
            for i, block, at, number, delay in ((2, 'EN', 0x137, 205, 0), (3, name, pc, 251, 0x26)):
                m.byte(0x6000, 1)
                m.load(19, block)
                m.step(at)
                require(m.word(0x60ca+2*i) == number and m.byte(0x60f2+i) == i-2, ('ranura', i, block))
                m.load(19, f'LS_{number:04}')
                m.byte(0x6000, i)
                m.step(delay)
            m.byte(0x6000, 1)
            m.load(10, 'SC_0018')
            m.local(0, mode)
            m.until(0, {0x54}, {0x10: 0x18})
            require((m.byte(0x6054), m.byte(0x6055)) == (129, 1), ('congelación', mode))
            advance(20)
            require((m.value(0x606e), m.value(0x6072)) == (180, 0), 'demoras antes del disparo')
            require(m.byte(0x6055) == 1, 'mecha en cero')
            advance(1)
            require(m.byte(0x6055) == 2, 'reanudar LS 251')
            m.load(10, 'SC_0019')
            m.local(0, mode)
            m.until(0, {0x3f}, {0x2d: 0x35, 0x3c: 0x3f})
            advance(30)
            require(m.byte(0x6054) == 1 and m.value(0x606e) == 0, 'LS 205 en cero')
            advance(1)
            require(m.byte(0x6054) == 2, 'reanudar LS 205')
    print('SC 18/19 · dos encendidos por cuatro modos · mecha activa, reposo en pausa')


def uses():
    m = Machine()
    for item, room, pc in ((0, 0, 0), (88, 7, 0x29), (95, 8, 0x128), (108, 8, 0x32)):
        if item:
            require(m.click(item) == (130, None), ('pendiente', item))
            require(m.click(item, 267) == (130, (8, item, 267)), ('usar', item))
            m.load(room, f'OC_{item:04}')
            m.local(0, 267)
            m.var(7, item)
            if item == 95:
                require(m.step(0x70) == 0x128, 'OC 95 sin cañón')
            require(m.sentence(pc) == (8, 267, item), ('reenviar a OC 267', item))
        else:
            require(m.click(267) == (0, (8, 267, 0)), 'usar sin objeto')
    print('OC 267 · solo y con tinta, cuerda o vino')


class Deck(Fonts):
    def __init__(self):
        super().__init__()
        self.voice = Voices()
        self.blocks19 = {name: source(self.blocks, 19, name)
                         for name in (CREW, 'LS_0205', OBJECT, 'EN')}
        self.draw = True
        # ACAA ya tiene seleccionada la superficie del panel de 320 × 56.
        self.put(0x32d0, 2)
        self.put(0x6f78, 0xb000)
        for offset, n in ((0x3b98, 144), (0x3b9a, 320), (0x3b9c, 56)):
            self.put(offset+2*0x5e, n)
        self.saved = bytes(self.cpu.mem_read(DS, 65536))
        self.stats = Counter()
        self.routes = []

    def store(self, address, n):
        self.cpu.mem_write(DS+address, bytes([n]))

    def bit(self, n, on=None):
        addr = 0x4d44+n//8
        mask = 1 << (n % 8)
        if on is not None:
            v = self.byte(addr)
            self.store(addr, v | mask if on else v & ~mask)
        return bool(self.byte(addr) & mask)

    def flags(self):
        return sum(1 << i for i, bit in enumerate(BITS) if self.bit(bit))

    def seed(self):
        self.run(0xe4a, 0xe62)
        return self.state()

    def state(self):
        return tuple(int.from_bytes(self.cpu.mem_read(DS+a, 4), 'little')
                     for a in (0x544c, 0x5564))

    def dispatch(self, name, pc):
        self.store(0x6000, 1)
        self.op(10 if name.startswith('SC') else 19, name, pc)
        return self.word(0x6f5a)

    def rest(self, rows):
        self.cpu.mem_write(DS, self.saved)
        period = timeline(19, 'LS_0205', 0, 4)[0][1]
        rng = self.seed()
        states, poses = [], []
        code = self.blocks19['LS_0205']
        for t in range(0, 12*period+1, 3):
            if t and t % period == 0:
                pc = 4
                for _ in range(5):
                    pc = self.dispatch('LS_0205', pc)
                    if code[pc] == 0x11:
                        break
                require(code[pc] == 0x11 and code[pc+2] == 6, 'LS 205')
                poses.append((t, code[pc+1], code[pc+2]))
                rng = self.state()
            states.append((t, *rng))
        for state, pose in zip(states, layers(t, poses), strict=True):
            require(next(rows) == ('I', (*state, *pose)), ('reposo', state, pose))
        self.stats.update(reposo=len(states), sorteos=len(poses))
        print('LS 205 · intervalo', period, '· actores', *(a for _, a, _ in poses))

    def labels(self, submenu):
        self.store(0x6000, 1)
        self.op(10, 'SC_0032', 0, 0x41)
        self.cpu.mem_write(0xb0006, bytes([254])*(320*56))
        self.store(0x6000, 1)
        pc, last = (0x56c, 0x666) if submenu else (0x1ab, 0x444)
        choices = {}
        while pc != last:
            if pc in ROWS:
                value = self.word(0x7730+2*100)
                key = self.word(0x7730+2*229)-48
                y = self.word(0x7730+2*228)
                raw = self.blocks19[CREW][pc+9:].split(b'\0')[0]
                choices[key] = (value, y, raw)
            pc = self.dispatch(CREW, pc)
        kind, (flags, second, *pixels) = next(self.rows_it)
        require((kind, flags, second) == ('M', self.flags(), int(submenu)), 'menú')
        ink = self.cpu.mem_read(0xb0006, 320*56)
        require(set(ink) == {2, 254}, set(ink))
        compare_pixels(('menú', self.case), pixels, [i+320*144 for i, c in enumerate(ink) if c == 2])
        self.stats.update(menus=1, tinta_panel=len(pixels))
        return choices

    def choose(self, choice, submenu):
        options = self.labels(submenu)
        self.marks[self.t] = self.flags()
        if choice < 0:
            require(next(self.rows_it) == ('E', ()), self.case)
            return
        if choice >= 10:
            choice = max(i for i, (_, y, _) in options.items() if y <= choice)
        # SC 14, clic en escena sin objeto, o activación de un verbo. Los
        # ensayos por coordenada también pasan por el área activa del motor.
        self.store(0x6000, 1)
        self.put(0x6262, 1 if choice else 2)
        self.put(0x6264, options[choice][0] if choice else 0)
        self.put(0x6262+10, 0)
        self.op(10, 'SC_0014', 0x7f if choice else 0xe, 0xf2)
        selection = self.word(0x6264)
        raw, = [s for verb, _, s in options.values() if verb == selection]
        pc = self.dispatch('SC_0014', 0xf2)
        if pc == 0xf7:
            self.speak(raw=raw)
            self.t += self.delay
            if not submenu:
                for t in range(3, self.t, 3):
                    require(self.dispatch(CREW, 0x444) == 0x448, 'sorteo de LS 204')
                    self.changes[t] = self.state()
        else:
            require(pc == 0x102, ('SC 14', pc))
        self.store(0x6000, 1)
        self.op(10, 'SC_0014', 0x102, 0x10a)
        require(self.word(0x7730+2*193) == selection, 'entrega a Var[193]')
        return 0x667 if submenu else 0x449

    def speak(self, pc=None, raw=None):
        v = self.voice
        v.reset(19, (114, 125))
        entry = self.blocks19['EN']
        for n, _ in ACTORS:
            at = entry.rindex(bytes([0x2d, n, 19, 1, n]))+5
            setup = entry.rindex(bytes([0x13, n, 0x0a, 1]))
            v.b(0x5be7+n, 19)
            v.w(0x3d1a+2*n, int.from_bytes(entry[at:at+2], 'little'))
            v.w(0x3d8e+2*n, int.from_bytes(entry[at+2:at+4], 'little'))
            v.b(0x5359+n, entry[setup+6])
        actor, release, stop = 1, False, None
        if raw is not None:
            v.choice(raw)
        else:
            code = self.blocks19[self.name]
            stop = v.dispatch(code, pc)
            if code[pc] == 0x14:
                actor = code[pc+1]
            raw = code[pc+(2 if code[pc] == 0xd8 else 3):stop-1]
            release = code[stop] == 0xc0 or self.case[-1] == ord('u')
        if actor != 1:
            self.poses.append((self.t, actor, 9))
        for _, (duration, _, frame) in v.pages(raw):
            kind, (tick, who, ticks, free, *pixels) = next(self.rows_it)
            require((kind, tick, who, ticks, bool(free)) == ('V', self.t, actor, duration, release),
                    (self.case, self.t, tick, actor, who, duration, ticks, release, free))
            compare_pixels((self.case, self.t), pixels, [i*256+c for i, c in frame.items()])
            self.stats.update(voces=1, tinta_voz=len(frame))
            if not release:
                self.t += duration
        if actor != 1:
            self.poses.append((self.t, actor, 11))
        return stop

    def gestures(self, pc):
        bounds = {
            0x69b: (0x6a8, (0x69b, 0x69e, 0x6a1)),
            0x703: (0x745, (0x704, 0x70b, 0x70f, 0x716, 0x71d, 0x724,
                            0x728, 0x72f, 0x733, 0x73a, 0x73e)),
            0x758: (0x76a, (0x75c, 0x763)),
            0x784: (0x788, ()),
        }
        stop, actions = bounds[pc]
        marks = intervals(pc, stop, actions)
        code = self.blocks19[CREW]
        for offset, delta, *_ in marks[:-1]:
            require(code[offset] == 0x11, hex(offset))
            self.poses.append((self.t+delta, code[offset+1], code[offset+2]))
        self.t += marks[-1][1]
        return stop

    def route(self, case, rows):
        self.case = case
        paper, flags, choice, submenu, verb = case
        self.t = 0
        self.rows_it = iter(row for row in rows if row[0] != 'T')
        self.cpu.mem_write(DS, self.saved)
        self.store(0x6000, 1)
        self.store(0x456a+91, 1 if paper else 15)
        if paper == 2:
            self.put(0x6262, 91)
            self.op(14, 'OC_0179', 0x4b, 0x1e3)
            require(self.byte(0x456a+91) & 15 == 0, 'quemar papel')
        for i, bit in enumerate(BITS):
            self.bit(bit, flags & (1 << i))
        self.poses = []
        self.changes = {0: self.seed()}
        self.marks = {0: self.flags()}
        self.name = CREW if verb == ord('t') else OBJECT
        code = self.blocks19[self.name]
        if self.name == CREW:
            self.put(0x7730+2*258, 0)
            pc = 0x12
        elif verb == ord('u'):
            self.put(0x6262, choice)
            pc = 0x89
        else:
            pc = 0x47 if verb == ord('l') else 0x13f
        for _ in range(120):
            self.marks[self.t] = self.flags()
            if code[pc] == 0xc0 or (self.name == OBJECT and pc == 0x139):
                break
            if self.name == CREW and pc in (0x1a8, 0x569):
                pc = self.choose(choice if pc == 0x1a8 else submenu, pc == 0x569)
                if pc is None:
                    return
            elif code[pc] in (0xd8, 0x14):
                pc = self.speak(pc)
            elif self.name == CREW and pc in (0x69b, 0x703, 0x758, 0x784):
                pc = self.gestures(pc)
            elif self.name == CREW and pc == 0x7af:
                # El control se devuelve al finalizar la orden de restauración.
                require(code[pc:pc+6] == b'\x0a\x11\x01\x02\x00\xff', 'SC 17 modo 2')
                pc = 0x7b5
            elif code[pc] == 0x11:
                self.poses.append((self.t, code[pc+1], code[pc+2]))
                pc += 3
            else:
                self.put(0x7736, 0)  # La sonda de voz ya agotó WaitForMessage.
                pc = self.dispatch(self.name, pc)
        else:
            raise AssertionError((case, hex(pc)))
        end = next(self.rows_it)
        require(end == ('F', (self.t, self.flags())), ('devolución', case, end, self.t, self.flags()))
        require(next(self.rows_it, None) is None, ('sobran líneas', case))
        native = [data for kind, data in rows if kind == 'T']
        for row, t, pose in zip(native, range(0, self.t+1, 3), layers(self.t, self.poses), strict=True):
            state = self.changes.get(t, state if t else None)
            bits = self.marks.get(t, bits if t else None)
            expected = (t, bits, int(self.name == CREW and t < self.t), *state, *pose)
            require(row == expected, ('estado', case, t, row, expected))
        self.stats.update(rutas=1, ciclos=len(native))
        self.routes.append((case, self.t))

    def test(self, text):
        freeze()
        uses()
        self.delay = timeline(10, 'SC_0014', 0xfe, 0x105)[0][1]
        require(self.delay == 6, 'SC 14')
        rows = iter((line[0], tuple(map(int, line[1:].split()))) for line in text.splitlines())
        self.rest(rows)
        old, collected = None, []
        for kind, data in rows:
            if kind == 'R':
                if old:
                    self.route(old, collected)
                old, collected = data, []
            else:
                collected.append((kind, data))
        self.route(old, collected)
        require(self.stats['rutas'] == 24 and self.stats['menus'] >= 60, self.stats)
        print('LS 204 y OC 267 · devolución del control', [n for _, n in self.routes])
        print(dict(self.stats))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    args = parser.parse_args()
    Deck().test(subprocess.check_output([args.exe.resolve()], text=True))
