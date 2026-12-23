"""Mide vuelos de la sala 41 con los guiones y rutinas de la copia local."""
from struct import pack
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_SP
from capas_marcha import costume
from marcha import prepare, begin_order
from reloj_pueblo import Clock, DS, require


class Flight(Clock):
    def __init__(self, jump, fish=True):
        super().__init__(41, 'LS_0206', children=[f'LS_0{n}' for n in range(207, 213)])
        self.elevation = 0
        self.fish = fish
        self.pose = 8
        self.access = False
        self.flap = False
        self.w(0x7730 + 2*271, jump)
        self.w(0x7730 + 2*48, 3)
        self.place(252, 133, 0)
        self.end = {(206, 0x8b)} if fish else {(211, 0x53)}

    def place(self, x, y, face):
        # Mismo mapa, escala y clases de LS 204. La ranura 1 de la sonda
        # representa al actor 7 sin cargar recursos de sonido ni el atlas.
        self.walk = prepare(x, y, face, 41, 0)
        for action in (150, 149):
            self.walk.cpu.reg_write(UC_X86_REG_SI, 1)
            self.walk.cpu.reg_write(UC_X86_REG_DI, action)
            self.walk.run(0x9a58, 0x9aa9)
        self.speed = (8, 2)
        self.paint = costume(self.walk, 31, face)
        self.cell = None

    def animate(self, action):
        vm = self.walk
        vm.cpu.mem_write(vm.DS + 0x2e92, b'\x01')
        vm.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.cpu.mem_write(0x3f000, pack('<HHH', 0x7000, 0, 4*action + self.face()))
        vm.run(0xd80a, 0x7000)

    def xy(self):
        return self.walk.read(0x3d1a), self.walk.read(0x3d8e)

    def face(self):
        return self.walk.cpu.mem_read(self.walk.DS + 0x4e25, 1)[0]

    def dispatch(self, uc, *args):
        slot = uc.mem_read(DS + 0x6000, 1)[0]
        n = self.word(0x60ca + 2*slot)
        pc = self.word(0x6f5a) - 1
        b = self.scripts[n]
        op = b[pc]
        base = 0x6240 + 34*slot

        def local(i):
            return self.word(base + 2*i)

        # El despachador ejecuta las comparaciones de variables, la aritmética,
        # las esperas, los hijos y sus retornos. Para las órdenes gráficas se
        # entrega el movimiento a BD0C y la orientación a la ranura de prueba.
        if op in (0x48, 0x5a, 0x3a, 0xac):
            self.events.append((self.tick, n, pc))
            return
        if op == 0x5d:
            require(b[pc+1:pc+4] == bytes.fromhex('7a 01 01'), 'clase del pescado')
            self.access = b[pc+4] == 6
        elif op in (0x06, 0x43, 0x23):
            self.w(base + 2*b[pc+1], {0x06:self.elevation, 0x43:self.xy()[0], 0x23:self.xy()[1]}[op])
        elif op == 0x10:
            self.w(0x7730, 15 if self.fish else 1)
        elif op == 0x13:
            if b[pc+2] == 4:
                self.speed = tuple(b[pc+3:pc+5])
            else:
                self.elevation = local(1) if b[pc+2] == 0x8b else 0
        elif op == 0x1c:
            self.flap = b[pc+1] == 70
        elif op == 0x11:
            command = b[pc+2]
            if command >= 248:
                self.walk.cpu.mem_write(self.walk.DS + 0x4e25, bytes([command-248]))
            else:
                self.pose = command
            self.animate(self.pose)
        elif op in (0x01, 0x61):
            x, y = (local(2), local(3)) if op == 0x61 else (b[pc+2] + b[pc+3]*256, b[pc+4])
            for offset, value in ((0x3d1c, x), (0x3d90, y)):
                self.walk.cpu.mem_write(self.walk.DS + offset, pack('<h', value))
            self.walk.cpu.mem_write(self.walk.DS + 0x4dcf, bytes(1))
        elif op in (0x3e, 0x1e):
            x = b[pc+2] + b[pc+3]*256
            y = local(b[pc+4]) if op == 0x3e else b[pc+4]
            for offset, speed in zip((0x4fc2, 0x4ffe), self.speed):
                self.walk.cpu.mem_write(self.walk.DS + offset, pack('<h', speed))
            begin_order(self.walk, x, y)
            self.pose = 2
        super().dispatch(uc, *args)

    def next_state(self):
        self.flap = False
        self.cycle()
        return self.advance()

    def advance(self):
        self.walk.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        self.walk.run(0xb81c, 0xb83d, limit=50000)
        if self.pose == 2 and not self.walk.cpu.mem_read(self.walk.DS + 0x4dcf, 1)[0]:
            self.pose = 3
        pending = self.walk.cpu.mem_read(self.walk.DS + 0x7713, 1)[0]
        _, cells = self.paint()
        if pending:
            require(len(cells) == 1, (self.tick, cells))
            self.cell = cells[0][1]
        return (*self.xy(), self.elevation, self.face(), self.pose, int(self.flap), int(self.access), self.cell)


def trace():
    ref = Flight(0)
    ref.load('LS_0204')
    ref.load('LS_0205')
    code = ref.scripts[205]
    require('setClass(7,[150,149])' in ref.labels[204][8], 'clases de LS 204')
    require(code[3:15] == bytes.fromhex('01 07 54 01 64 00 1e 07 04 01 78 00'), 'LS 205')
    ref.place(340, 100, 0)
    begin_order(ref.walk, 260, 120)
    ref.pose = 2
    for t in range(40):
        yield (-1, 1, t, *ref.advance())
        if ref.pose == 3:
            break

    for jump in range(5):
        for fish in (1, 0):
            ref = Flight(jump, fish)
            while not ref.done:
                require(ref.tick < 180, ref.events[-8:])
                yield (jump, fish, ref.tick + 1, *ref.next_state())
            t = ref.tick
            if not fish:
                while ref.pose == 2:
                    t += 1
                    require(t < 190, (jump, t))
                    yield (jump, fish, t, *ref.advance())
            print('Vuelo', jump, 'pescado', fish, 'consulta del dueño', ref.at(206, 0x71),
                  'velocidad', ref.speed, 'último ciclo', t)


def check(exe):
    output = subprocess.check_output([exe, '--gaviota'], text=True).splitlines()
    expected = list(trace())
    for line, row in zip(output, expected, strict=True):
        require(tuple(map(int, line.split())) == row, (line, row))
    print(len(expected), 'muestras de posición, clase, acción, elevación y celda de la gaviota')


if __name__ == '__main__':
    check(sys.argv[1])
