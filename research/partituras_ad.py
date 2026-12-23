"""Mide notas, voces y bucles en el controlador AdLib de la copia local.

Ejecutar desde la raíz con python -B research/partituras_ad.py --comparar <prueba_efectos>.
La rama de música se ejecuta en memoria. No hace falta una tarjeta de sonido.
"""
from argparse import ArgumentParser
from pathlib import Path
from subprocess import check_output
import json
from mezcla_ad import BASE, Driver
from indice_audio import resources, ad
from bloques import require
from unicorn import UC_HOOK_CODE, UC_HOOK_INSN
from unicorn.x86_const import UC_X86_INS_OUT, UC_X86_REG_DS

root = Path(__file__).resolve().parents[1]


def sample(irq):
    return (irq * 2521 * 44100 + 1193181) // 1193182


class ScoreDriver(Driver):
    def __init__(self):
        super().__init__()
        self.cpu.reg_write(UC_X86_REG_DS, BASE // 16)
        self.cpu.hook_add(UC_HOOK_INSN, self.out, None, 1, 0, UC_X86_INS_OUT)
        self.cpu.hook_add(UC_HOOK_CODE, self.repeat, None, 0x12e74, 0x12e74)

    def repeat(self, cpu, address, size, data):
        require(not self.held, ('voces al volver al principio', self.held))
        self.ends.append(self.clock)

    def out(self, cpu, port, size, value, data):
        if port == 0x388:
            self.addr = value
        elif port == 0x389:
            r = self.addr
            self.ports[r] = value
            if not 0xb0 <= r <= 0xb8:
                return
            voice = r - 0xb0
            if value & 32:
                require(voice not in self.held, ('reemplazo', voice))
                self.held[voice] = len(self.events)
                op = (voice // 3) * 8 + voice % 3
                regs = [0xa0 + voice, r, 0xc0 + voice]
                for offset in (op, op + 3):
                    regs.extend(offset + base for base in (32, 64, 96, 128, 224))
                self.events.append([sample(self.clock), 0, voice, *(self.ports[i] for i in regs)])
            elif voice in self.held:
                self.events[self.held.pop(voice)][1] = sample(self.clock)

    def measure(self, number):
        self.reset()
        self.load_score(number)
        self.ports = bytearray(256)
        self.events, self.ends, self.held = [], [], {}
        self.clock = 0
        self.play(number)
        # 12DEF se alcanza en la interrupción normal, sin pausa y con música.
        # Los efectos usan otra rama. Se mantienen los acumuladores entre vueltas.
        while len(self.ends) < 2:
            self.clock += 1
            require(self.clock <= 100000, (number, 'fin no observado'))
            self.run(0x12def, 0x12f72)
            if not self.music():
                require(not self.ends and not self.held, number)
                self.ends.append(self.clock)
                break
        end = sample(self.ends[-1])
        events = [row for row in self.events if row[0] < end]
        require(all(0 < row[0] < row[1] for row in events), number)
        return [[number, sample(self.ends[0]), end], *events]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--comparar', type=Path)
    parser.add_argument('--temas', type=int, nargs='+')
    args = parser.parse_args()
    driver = ScoreDriver()
    scores = sorted(n for n, raw in resources().items() if raw[4:6] == b'SO' and ad(raw)[2] == 128)
    require(len(scores) == 20, 'faltan partituras')
    actual = {}
    if args.comparar:
        output = check_output([args.comparar, '--music'], text=True)
        for group in output.split('end\n'):
            if not group:
                continue
            rows = [list(map(int, row.split())) for row in group.splitlines()]
            actual[rows[0][0]] = rows
        require(sorted(actual) == scores, 'banco AD del motor')
    total = played = 0
    for number in args.temas or scores:
        expected = driver.measure(number)
        if args.comparar:
            rows = actual[number]
            for i, (dos, engine) in enumerate(zip(expected, rows)):
                require(dos == engine, (number, i, dos, engine))
            require(len(rows) == len(expected), (number, len(rows), len(expected)))
        song = json.loads((root/f'assets/music/{number:04d}.json').read_bytes())
        _, first, end = expected[0]
        require((first != end) == song['loop'], (number, 'repetición'))
        count = sum(row[0] < first for row in expected[1:])
        total += len(expected) - 1
        played += count
        print(number, 'primer ataque', expected[1][0], 'fin', first, 'segunda vuelta', end-first,
              'notas', count, 'omitidas', len(song['notes']) - count, flush=True)
    print(played, 'notas del primer pase,', total, 'con repeticiones',
          'cotejadas con el motor' if args.comparar else 'del controlador AD')


if __name__ == '__main__':
    main()
