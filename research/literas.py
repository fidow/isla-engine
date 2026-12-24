"""LF 73. Planificar LS 201 y contrastar los dos objetos y las capas del durmiente."""
from itertools import groupby
import subprocess
import sys
from reloj_barco import animation
from reloj_isla import Clock
from reloj_mirador import DS, require


class Bunks(Clock):
    # Bytes de la clase 24 de OC 764 y 765, observados al ejecutar setClass (opcode 5D).
    objects = ((764, 0x2b80), (765, 0x2b83))

    def __init__(self):
        super().__init__()
        self.code = self.data(73, 201)
        en = self.records[73, 'EN'][2][6:]
        require(en[0x48:0x55] == bytes.fromhex('78 ec 00 02 00 09 00 11 03 06 0a c9 ff'), 'EN 73')
        # La segunda cosquilla detiene el guion, oculta 764 y 765 y habilita 762.
        require(self.data(73, 200)[0x1e:0x3c] == bytes.fromhex(
            '5d fc 02 01 98 00 ff 62 c9 07 fa 02 01 5d fa 02 01 18 00 ff 5d fd 02 01 98 00 ff 11 03 0d'), 'LS 200')
        self.pose = en[0x51]
        self.cpu.mem_write(0x40000, self.code)
        self.cpu.mem_write(DS+0x6052, bytes(20))
        self.cpu.mem_write(DS+0x6053, b'\x02')
        self.cpu.mem_write(DS+0x60b7, b'\x02')
        for _, address in self.objects:
            self.cpu.mem_write(DS+address, b'\x80')
        for at, value in ((0x60cc, 201), (0x6006, 0), (0x6008, 0), (0x7756, 6), (0x606a, 0),
                          (0x606c, 0), (0x7732, 1), (0x7740, 13)):
            self.w(at, value)

    def dispatch(self, cpu, *_):
        # Observar el despacho de animateCostume sin alterar el flujo de LS 201.
        pc = self.word(0x6f5a)-1
        require(0 <= pc < len(self.code), pc)
        if self.code[pc] == 0x11:
            require(self.code[pc+1] == 3, pc)
            self.pose = self.code[pc+2]

    def sample(self, x):
        self.w(0x3d1c, x)
        self.w(0x2ed0, 24)
        self.run(0x3e8, 0x423)
        self.run(0x649c, 0x64d7)
        objects = tuple(0 if self.cpu.mem_read(DS+a, 1)[0] & 128 else obj for obj, a in self.objects)
        return (*objects, self.pose)


def original(xs):
    vm = Bunks()
    states = [vm.sample(x) for x in xs]
    commands = [(pose, len(list(seq))) for pose, seq in groupby(row[2] for row in states)]
    # En la primera ranura del banco de trajes se ejecutan las acciones del actor 3.
    frames, _ = animation(50, 2, commands)
    for state, frame in zip(states, frames, strict=True):
        layers = dict(frame)
        require(layers.keys() <= {0, 1, 2}, layers)
        yield (*state, *(layers.get(k, -1) for k in range(3)))


def compare(exe):
    cases = {
        'retirada inmediata': [(0, 119), (6, 121)],
        'X 120 desde el inicio': [(0, 120)],
        'X 120 durante dos sondeos': [(0, 119), (6, 120), (156, 121)],
        'cruce entre sondeos': [(0, 121), (21, 119), (30, 121), (108, 119), (111, 121)],
        'regreso durante la extensión': [(0, 119), (6, 121), (93, 119), (240, 121)],
        'regreso tras recuperar los pies': [(0, 119), (6, 121), (117, 119), (240, 121)],
    }
    script, expected = [], []
    for name, changes in cases.items():
        xs = [next(x for at, x in reversed(changes) if at <= t) for t in range(0, 361, 3)]
        script.append(' '.join(map(str, (len(xs), *xs))))
        previous = None
        events = []
        for i, row in enumerate(original(xs)):
            if row[:3] != previous:
                events.append((i*3, *row[:3]))
                previous = row[:3]
            expected.append((name, i*3, row))
        print(name, events)
    if exe:
        result = subprocess.run([exe, '--literas'], input='\n'.join(script)+'\n',
                                text=True, capture_output=True, check=True)
        for (name, tick, row), line in zip(expected, result.stdout.splitlines(), strict=True):
            actual = tuple(map(int, line.split()))
            require(row == actual, (name, tick, row, actual))
        print(len(expected), 'ciclos coincidentes en objetivos, poses y capas del traje 50')


if __name__ == '__main__':
    compare(sys.argv[1] if len(sys.argv)>1 else None)
