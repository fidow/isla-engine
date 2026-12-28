"""Compara SC 97/98 con el planificador y los trajes originales de las salas 44 y 49."""
from itertools import product
from struct import pack, unpack_from
import subprocess
import sys

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_IP
from bloques import children, index_disks, read_block, require, transform
from ritmo_melee import ROOT, Scheduler


def resources():
    folder = ROOT/'MONKEY'
    scripts = {int(name[3:]): body[6:] for (room, name), (_, _, body) in index_disks(folder).items()
               if name.startswith('SC_') and room in (61, 85, 88)}
    rooms = {}
    for disk in (1, 4):
        raw = (folder/f'DISK{disk:02}.LEC').read_bytes().translate(transform)
        for _, tag, body in children(raw, 6):
            if tag == b'LF':
                rooms[unpack_from('<H', body, 6)[0]] = body[8:]
    boxes = {}
    for room in (44, 49):
        tag, scene = read_block(rooms[room], 0)
        require(tag == b'RO', room)
        boxes[room] = next(block[6:] for _, key, block in children(scene, 6) if key == b'BX')
    table = next(block for _, key, block in children((folder/'000.LFL').read_bytes(), 0) if key == b'0C')
    suits = {}
    for n in (44, 45, 87):
        room, offset = unpack_from('<BI', table, 8+5*n)
        tag, suits[n] = read_block(rooms[room], offset)
        require(tag == b'CO' and len(suits[n]) < 0x4000, n)
    return scripts, boxes, suits


class Round(Scheduler):
    def load(self, cpu, addr, size, data):
        slot = self.number(0x6000, 1)
        script = self.number(0x60ca+2*slot)
        if script == 1:  # Scheduler.run instala el primer guion como 1.
            self.word(0x60ca+2*slot, self.root)
            for i, wait in self.busy:
                # Tareas de control en espera. Al expirar el contador solo terminan.
                cpu.mem_write(self.vm.DS+0x6052+i, b'\x01')
                cpu.mem_write(self.vm.DS+0x60b6+i, b'\x02')
                self.word(0x60ca+2*i, 2)
                cpu.mem_write(self.vm.DS+0x6066+4*i, pack('<I', wait))
                self.word(0x6002+4*i, 0)
                self.word(0x6004+4*i, 0)
                cpu.mem_write(0x40000+i*8192, b'\xa0')
        elif script != 2:
            cpu.mem_write(0x40000+slot*8192, self.scripts[script])
        super().load(cpu, addr, size, data)

    def opcode(self, scheduler, pc):
        slot = self.number(0x6000, 1)
        script = self.number(0x60ca+2*slot)
        if self.tick > 1 and self.tick-2 not in self.positions:
            # La primera orden del ciclo siguiente ve el resultado de ambos putActor.
            self.positions[self.tick-2] = tuple(self.number(base+2*actor)
                for actor in (1, self.other) for base in (0x3d1a, 0x3d8e))
        self.skip = {}
        if script == 70:
            # Se omiten la precarga, la conversación de entrada y desenvainar.
            self.skip = {0:0xaf}
        elif script == 87:
            # Cadena 29 ya reservada. Se ejecutan las escrituras y la evaluación
            # de SC 84, con una pareja de insulto y respuesta en lugar del menú.
            self.skip = {0:0x58, 0xd3:0xed, 0x101:0x11b, 0x132:0x14c}
        elif script == 84 and pc == 0:
            self.evaluations += 1
        elif script == 97:
            if pc == 0:
                require(self.tick == 1 and self.number(0x7756) == 6, 'inicio de SC 97')
                self.parent = slot
            elif pc == 0x14a:
                self.rest = self.tick-1
            elif pc == 0x157:
                self.stop = pc
        elif script == 98 and pc == 0x1f4:
            actions = tuple(self.local(i) for i in range(4, 8))
            if self.local(0) != 1:
                actions = actions[2:]+actions[:2]
            self.moves.append((self.tick-1, slot, actions))

    def sound(self, cpu, addr, size, data):
        self.hits.append((self.tick-1, cpu.reg_read(UC_X86_REG_AX)))
        cpu.reg_write(UC_X86_REG_IP, 0x8147)

    def play(self, resources, rival, practice, won, last, first, second, busy):
        self.scripts, boxes, suits = resources
        master = rival == 1
        self.other = 5 if master else 8
        self.root, room, entry = (113, 44, 0xd) if master else (111, 49, 0x37)
        self.busy = busy
        self.hits, self.moves, self.positions = [], [], {}
        self.evaluations = 0
        self.cpu.mem_map(0x50000, 0x40000)
        self.word(0x5278, 0x5200)
        for i, (n, raw) in enumerate(suits.items()):
            segment = 0x7000+0x400*i
            self.cpu.mem_write(self.vm.DS+0x5200+4*n, pack('<HH', 0, segment))
            self.cpu.mem_write(16*segment, raw)
        self.cpu.mem_write(self.vm.DS+0x717e+4*29, pack('<HH', 0, 0x8100))
        self.cpu.mem_write(self.vm.DS+0x44e3, b'\0')
        self.cpu.hook_add(UC_HOOK_CODE, self.sound, begin=0x813f, end=0x813f)
        # 78 si ataca el rival. 81 si Guybrush ataca y el viajero falla.
        lead = (4 if master else 2) if last else 0
        for n, value in ((239, 17 if master else 1), (240, 1 if master and won else 2),
                         (261, 0 if won else lead), (262, lead if won else 0), (279, practice),
                         (284, 2 if master else 3), (287, 1 if won and not master else self.other)):
            self.word(0x7730+2*n, value)
        for address, seed in ((0x544c, first), (0x5564, second)):
            self.cpu.mem_write(self.vm.DS+address, pack('<I', seed))
        self.word(0x4f78, room)
        self.word(0x2fce, 0x5100)
        self.word(0x5100, 0)
        self.word(0x5102, 0x6900)
        self.cpu.mem_write(0x69000, boxes[room])
        self.cpu.mem_write(self.vm.DS+0x7740, b'\x0c')
        end = self.run(self.scripts[self.root], entry, -1, callback=self.opcode,
                       limit=45, local={3:rival})-1
        require(self.evaluations == 1 and self.number(0x7730+2*(262 if won else 261)) == lead+1,
                (rival, won, last, 'marcador'))
        require(end == self.rest+4 and self.elapsed == 6+10*end and self.number(0x7756) == 6,
                (rival, won, last, 'reloj'))
        require([t for t, sound in self.hits] == [start+i for start, _, _ in self.moves for i in range(6)],
                ('sonidos', self.hits))
        require(all(t2-t == (7 if slot > self.parent else 6)
                    for (t, slot, _), (t2, _, _) in zip(self.moves, self.moves[1:]+[(self.rest, 0, ())])),
                ('orden', self.parent, self.moves))
        sounds = dict(self.hits)
        rows = [5*end, self.number(0x7730+2*279), self.number(0x544c, 4), self.number(0x5564, 4)]
        for t in range(end):
            pose = next(p for start, _, p in reversed(self.moves) if start <= t)
            rows.extend((*self.positions[t], *pose, sounds.get(t, 0)))
        return rows


def compare(program):
    data = resources()
    cases, expected = [], []
    hits = cycles = 0
    for rival, practice, won, last in product(range(1, 8), (1, 2, 3), (0, 1), (0, 1)):
        for busy, seeds, parent in (((), (0xa943de35, 0x37a9ed27), 6),
                                    (((2, 500), (4, 500), (6, 500)), (2836606473, 3554616778), 9)):
            trial = Round()
            case = (rival, practice, won, last, *seeds)
            row = trial.play(data, *case, busy)
            require(trial.parent == parent and all(slot == parent+1 for _, slot, _ in trial.moves),
                    (case, trial.moves))
            cases.append((trial.other, *case[1:]))
            expected.append(row)
            hits += len(trial.hits)
            cycles += len(trial.positions)
    lines = ''.join(' '.join(map(str, case))+'\n' for case in cases)
    run = subprocess.run([program], input=lines, text=True, capture_output=True, check=True)
    for case, row, line in zip(cases, expected, run.stdout.splitlines(), strict=True):
        actual = list(map(int, line.split()))
        require(row[:4] == actual[:4], (case, row[:4], actual[:4]))
        require(len(row) == len(actual), (case, len(row), len(actual)))
        for i in range(4, len(row), 9):
            require(row[i:i+9] == actual[i:i+9], (case, (i-4)//9, row[i:i+9], actual[i:i+9]))
    print(len(cases), 'puntos.', cycles, 'ciclos y', hits, 'órdenes de sonido coincidentes.')
    for rival in (1, 2):
        probe = Round()
        result = probe.play(data, rival, 3, 1, 0, 0xa943de35, 0x37a9ed27, ((2, 10),))
        order = [(t, slot) for t, slot, _ in probe.moves]
        require(probe.parent == 7 and order == [(0, 8), (7, 2), (13, 2), (19, 2), (25, 2)]
                and result[0] == 175, order)
    print('Control artificial en ambas salas. Al liberarse la ranura 2, cinco ataques duran 35 ciclos con pausa.')


if __name__ == '__main__':
    compare(sys.argv[1])
