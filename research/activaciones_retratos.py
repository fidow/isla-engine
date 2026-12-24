"""Ejecuta los diálogos contra el planificador y el directorio de objetos de DOS.

Las opciones se entregan al guion de verbos que instala cada retrato. Las
llamadas anidadas y drawObject se ejecutan sin imprimir el texto ni la interfaz.
"""
from functools import lru_cache
from itertools import permutations, product
from struct import pack

from PIL import Image
from unicorn import UC_HOOK_CODE, UC_HOOK_MEM_WRITE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_SS

from bloques import children, index_disks, require, root
from seleccion_dos import SeleccionDOS


@lru_cache(None)
def records():
    return index_disks(root/'MONKEY')


@lru_cache(None)
def script(room, number):
    name = f'{"SC" if number < 200 else "LS"}_{number:04}'
    disk, _, data = records()[room, name]
    folder = root / f'src/salas/DISK_{disk:04}/LE/LF_{room:04}'
    path = (folder if number < 200 else folder/'RO') / (name+'.sc')
    rows = path.read_text('latin1').splitlines()
    header = bytes.fromhex(rows[0].removeprefix('header '))
    lines = [(int(row[:4], 16), row[6:]) for row in rows[2:] if row[4:5] == ':']
    require(data.startswith(header) and lines[-1][0] == len(data)-len(header), path)
    return data, {i: (j, text) for (i, text), (j, _) in zip(lines, lines[1:])}


class Portrait(SeleccionDOS):
    def __init__(self, room, bits=()):
        super().__init__(room)
        self.room_id = room
        self.main = {79: 88, 81: 89, 82: 90}[room]
        self.end = {79: 0x12cd, 81: 0xea4, 82: 0x5ad}[room]
        # Tablas de punteros de SC y de posiciones de LS. 65B8 busca cada LS
        # en el propio RO, guarda su posición y resuelve las siguientes llamadas.
        self.cpu.mem_write(self.ds + 0x4e00, bytes([200]))
        self.word(0x44fa, 0xe800)
        self.word(0x724a, 0xe400)
        self.cpu.mem_write(self.ds + 0xe400, bytes(0x800))
        self.lines = {}
        for i, n in enumerate((self.main, 14, 17, 32, 200) + (() if room == 79 else (201, 202))):
            data, self.lines[n] = script(10 if n in (14, 17, 32) else room, n)
            if n < 200:
                segment = 0x5000 + i*0x1000
                self.word(0xe800 + 4*n + 2, segment)
                self.cpu.mem_write(segment*16, data)
        self.word(0x7740, 12)
        self.word(0x7732, 1)
        self.word(0x7756, 6)
        self.word(0x7760, 27)
        self.cpu.mem_write(self.ds + 0x6052, bytes(20))
        for bit in bits:
            p = self.ds + 0x4d44 + bit//8
            self.cpu.mem_write(p, bytes([self.cpu.mem_read(p, 1)[0] | 1 << (bit%8)]))
        self._run(0xe4a, 0xe62, 5000)  # semillas originales
        self.install(1, self.main, 0xb)
        self.events = []
        self.name_seeds = []
        self.writes = []
        self.cpu.hook_add(UC_HOOK_CODE, self.observe, begin=0x6526, end=0x6526)
        for obj in {79: (837, 841), 81: (897,), 82: (854, 857)}[room]:
            require(self.state(obj) == 0, ('0O', obj))
            p = self.ds + 0x456a + obj
            self.cpu.hook_add(UC_HOOK_MEM_WRITE, self.watch, begin=p, end=p)

    def word(self, offset, value=None):
        if value is not None:
            self.cpu.mem_write(self.ds + offset, pack('<H', value))
        else:
            return int.from_bytes(self.cpu.mem_read(self.ds + offset, 2), 'little')

    def state(self, obj):
        return self.cpu.mem_read(self.ds + 0x456a + obj, 1)[0] >> 4

    def install(self, slot, number, pc, *args):
        require(not self.cpu.mem_read(self.ds + 0x6052 + slot, 1)[0], ('ranura', slot))
        for table in (0x6052, 0x60b6):
            self.cpu.mem_write(self.ds + table + slot, b'\x02')
        self.word(0x60ca + 2*slot, number)
        self.cpu.mem_write(self.ds + 0x6002 + 4*slot, pack('<I', pc))
        self.cpu.mem_write(self.ds + 0x6066 + 4*slot, bytes(4))
        self.cpu.mem_write(self.ds + 0x6240 + 34*slot, pack('<17H', *args, *([0]*(17-len(args)))))

    def watch(self, cpu, kind, address, size, value, _):
        require(size == 1, 'directorio 0O')
        self.writes.append((self.tick, address - self.ds - 0x456a, value >> 4, self.events[-1][:2]))

    def observe(self, cpu, addr, size, _):
        slot = cpu.mem_read(self.ds + 0x6000, 1)[0]
        n = self.word(0x60ca + 2*slot)
        pc = self.word(0x6f5a) - self.word(0x7704) - 1
        self.events.append((n, pc, self.tick))
        if n == self.main and pc == self.end:
            cpu.emu_stop()
            return
        end, cmd = self.lines[n][pc]
        if cmd.startswith(('print', 'putActor', 'ActorOps', 'VerbOps', 'saveVerbs',
                           'InitCharset', 'Cursor', 'Userput')):
            self.word(0x6f5a, self.word(0x7704) + end)
            cpu.reg_write(UC_X86_REG_IP, 0x652a)
        if cmd.startswith('print('):
            # Señal de mensaje en curso. Duración fija para que también
            # corran las animaciones concurrentes durante las respuestas.
            self.until = self.tick + 5
            self.word(0x7736, 1)
            if n == self.main and pc == self.escape:
                self.cancel = self.tick + 1
        menu = cmd.startswith('Var[100] = getRandomNr') or (n, pc) == (88, 0x7e3)
        if n == self.main and menu and self.choose is None:
            self.choose = self.tick + (20 if (n, pc) == (88, 0x7e3) else 5)
        if (n, pc) == (88, 0x7e3):
            self.name_seeds.append(tuple(int.from_bytes(cpu.mem_read(self.ds + offset, 4), 'little')
                                         for offset in (0x544c, 0x5564)))
        if n == 14 and pc == 0x105:
            self.choose = None
        if n == 89 and pc in (0x793, 0xbfd) and self.control:
            self.estado(897, 1)
        if n == 201 and self.room_id == 81:
            require(pc == 0 and self.state(849) == 1 and self.state(897) == self.control,
                    ('entrada LS 201', self.tick))
        if n == 202 and self.room_id == 81 and pc == 6:
            require(self.state(897) == 0, 'LS 202 retira 897')

    def picture(self):
        # 4566 descomprime el fondo en 40 tiras. 48FC copia los estados
        # activos y 4A5A recompone los objetos en el orden de la sala.
        c = self.cpu
        c.reg_write(UC_X86_REG_SS, self.ds >> 4)
        c.reg_write(UC_X86_REG_SP, 0xf000)
        if not self.frames:
            for i, value in ((0x4cd6, 39), (0x4cb8, 1), (0x6f70, 0x9000),
                             (0x6f80, 0xa000), (0x6f90, 0xb000), (0x394a, 0),
                             (0x3b9c, 144), (0x3ba0, 0), (0x7742, 11)):
                self.word(i, value)
            c.mem_write(self.ds + 0x32ce, b'\0')
            pos, = (i for i, tag, _ in children(self.room, 6) if tag == b'BM')
            c.mem_write(self.ds + 0x227e, bytes([144]))
            self.word(0x394c, 0)
            for column in range(40):
                self.word(0x34b0, column)
                c.mem_write(self.ds + 0xf004, pack('<HHH', pos+6, 0x4000, column))
                self._run(0x4566, 0x478a, 200000)
            self.background = bytes(c.mem_read(0x90006, 320*144))
            with Image.open(root/f'assets/backgrounds/{self.room_id:04}.png') as png:
                require(self.background == png.tobytes(), ('fondo', self.room_id))
        c.mem_write(0x90006, self.background)
        self._run(0x48fc, 0x4923, 2000)
        self._run(0x4a5a, 0x4ac9, 500000)
        c.reg_write(UC_X86_REG_SS, 0x3000)
        self.frames.append(bytes(c.mem_read(0x90006, 320*144)))

    def run(self, choices, escape=None, control=False, video=False):
        self.control, self.escape = control, escape
        self.until = self.choose = self.cancel = None
        keys = iter(choices)
        last = None
        self.frames = []
        for self.tick in range(500):
            c = self.cpu
            if self.tick == self.until:
                self.word(0x7736, 0)
            if self.tick == self.cancel:
                c.reg_write(UC_X86_REG_AX, 27)
                self._run(0x11aa, 0x1202, 5000)
                require(self.word(0x773a) == 1, 'VAR_OVERRIDE')
            if self.tick == self.choose:
                verb = self.word(0x7730 + 32*2)
                key = next(keys)
                mask = self.word(0x4d44 + 384//8)
                if self.room_id == 82:
                    # SC 90, 0134. El bit 504 se consume al ofrecer la
                    # réplica 123, aunque se elija otra línea del menú.
                    require(bool(mask & 8) == (last == 122),
                            ('réplica sobre la publicidad', last, mask))
                require(verb == 14 and mask & (1 << (key-120)), ('opción', key, mask))
                if video:
                    self.picture()
                self.install(18, verb, 0, 1, key)
                if self.room_id == 82 and control and last is None:
                    self.install(19, 201, 0)
                last = key
            if self.tick:
                self.word(0x2ed0, 24)
                c.reg_write(UC_X86_REG_SP, 0xf000)
                self._run(0x3e8, 0x423, 50000)
            c.reg_write(UC_X86_REG_SP, 0xf000)
            c.emu_start(0x649c, 0x64d7, count=200000)
            if self.events[-1][:2] == (self.main, self.end):
                break
            require(c.reg_read(UC_X86_REG_IP) == 0x64d7, ('despacho', self.events[-4:]))
        else:
            raise AssertionError(('sin salida', self.events[-4:]))
        require(next(keys, None) is None and (self.cancel is None) == (escape is None), (choices, escape))
        require(sum(n == 14 and pc == 0x105 for n, pc, _ in self.events) == len(choices),
                'entregas de SC 14')
        return [(n, pc) for n, pc, _ in self.events]


def eyes():
    trial = Portrait(79)
    ops = trial.run([120, 120, 123], video=True)
    require(ops.count((88, 0x7e3)) >= 40 and len(set(trial.name_seeds)) == 1
            and all(trial.name_seeds[0]), 'espera del nombre sin sorteo')
    for frame, obj, pos in zip(trial.frames, (841, 837, 841), ((56, 56), (40, 48), (56, 56)), strict=True):
        image = Image.frombytes('P', (320, 144), trial.background)
        with Image.open(root/f'assets/objects/0079-{obj:04}.png') as tile:
            image.paste(tile, pos)
        require(frame == image.tobytes(), ('menú', obj))
    require(sum(a != b for a, b in zip(trial.frames[0], trial.background)) == 82, 'persistencia 841')
    for room, key in ((81, 125), (82, 124)):
        trial = Portrait(room)
        trial.run([key], video=True)
        require(trial.frames == [trial.background], ('reposo', room))
    print('VGA. Cinco menús de 320×144. Tras pestañear quedan 82 píxeles distintos en 79 y 0 en 81 y 82.')


def estevan():
    def case(keys, bits=(404, 407, 412), escape=None, control=False):
        trial = Portrait(81, bits)
        ops = trial.run(keys, escape, control)
        starts = [pc for n, pc in ops if n == 89 and pc in (0x79a, 0xc04)]
        clears = [pc for n, pc in ops if n == 89 and pc in (0x879, 0xe33)]
        require(starts == ([0x79a]*(417 not in bits) + [0xc04]*(escape != 0xac3)), starts)
        require(clears == ([0x879]*(417 not in bits and escape != 0x820)
                           + [0xe33]*(escape != 0xdbf)), clears)
        require(ops.count((201, 0)) == len(starts), 'LS 201 de Esteban')
        require([w[1:] for w in trial.writes] == [(897, 0, (202, 2))]*len(clears), trial.writes)
        require(trial.state(897) == int(control and escape == 0xdbf), '897 al salir')

    for a, b in product(range(120, 123), repeat=2):
        case([121, a, b, 125])
    keys = [121, 120, 120, 125]
    for bits in [(404,), (412,)]:
        case(keys, bits)
    case([121, 120, 125], (404, 407, 412, 417))
    for escape in (0x820, 0xac3, 0xdbf):
        case(keys, escape=escape)
    for escape in (None, 0x820, 0xdbf):
        case(keys, escape=escape, control=True)
    print('SC 89. 15 rutas desde 0O y 3 controles con 897 inyectado. Solo LS 202 escribe 897.')


def vendor():
    count = 0
    for length in range(5):
        for order in permutations(range(120, 124), length):
            if 123 in order and (order.index(123) == 0 or order[order.index(123)-1] != 122):
                continue
            for escape in ((None, 0x219, 0x33a) if 122 in order else (None,)):
                trial = Portrait(82)
                ops = trial.run([*order, 124], escape)
                require(not any(n == 201 for n, pc in ops) and not trial.writes, (order, escape))
                require(ops.count((200, 0)) == len(order)+2, ('LS 200', order))
                if 122 in order:
                    require(ops.count((202, 0)) == 1 and (202, 2) in ops, 'LS 202')
                    require((90, 0x3e8 if escape == 0x219 else 0x2c8) in ops, 'entrada')
                count += 1
    trial = Portrait(82)
    trial.run([122, 124], control=True)
    frames = [(t, obj) for t, obj, value, _ in trial.writes if value]
    require(len(frames) >= 6 and all((t, obj) == (frames[0][0]+2*i, (857, 854)[i%2])
                                    for i, (t, obj) in enumerate(frames)), frames)
    print(f'SC 90. {count} rutas sin LS 201 ni escrituras sobre 854 o 857. '
          f'Al forzar el guion, {len(frames)} dibujos alternos cada dos ciclos.')


if __name__ == '__main__':
    eyes()
    estevan()
    vendor()
