"""Transeúntes de la sala 35 y restauración del texto al mover la cámara."""
import json
from struct import pack
import subprocess
import sys

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP

from panoramas import Script
from texto_actores import samples
from reloj_mirador import DS, ROOT, message_clock, require


def traffic_seeds():
    # Una pareja de registros que produce cada intervalo en E64.
    origin = Script()
    origin.call(0xe4a)
    seeds = {}
    for _ in range(100):
        state = tuple(int.from_bytes(origin.cpu.mem_read(origin.vm.DS + a, 4), 'little')
                      for a in (0x544c, 0x5564))
        seeds.setdefault(origin.call(0xe64, 6), state)
        if len(seeds) == 7:
            return seeds
    raise AssertionError('No se alcanzaron todos los intervalos')


def reference():
    cpu, records, run, word, _ = message_clock()
    baseline = bytes(cpu.mem_read(DS, 0x10000))
    cpu.mem_write(0x42000, records[33, 'SC_0047'][2][6:])

    def byte(a):
        return word(a) & 255

    def w(a, value):
        cpu.mem_write(DS + a, pack('<H', value))

    def slot(i, script, state):
        cpu.mem_write(DS + 0x6052 + i, bytes([state]))
        cpu.mem_write(DS + 0x60b6 + i, b'\x02')
        w(0x60ca + i * 2, script)

    def rng():
        return tuple(int.from_bytes(cpu.mem_read(DS + a, 4), 'little')
                     for a in (0x544c, 0x5564))

    def load(uc, *args):
        # La carga desde disco se sustituye por el mismo bloque residente.
        i = byte(0x6000)
        require(i == 2 and word(0x60ca + 2*i) == 47, ('ranura', i))
        w(0x7704, 0)
        w(0x7706, 0x4200)
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    seeds = traffic_seeds()
    for n, resume in ((216, 0x1d54), (218, 0x9f7)):
        cpu.mem_write(0x40000, records[35, f'LS_{n:04d}'][2][7:])
        for trials in range(4):
            for state in ((1, 2) if trials < 3 else (0,)):
                for seconds, seed in sorted(seeds.items()):
                    cpu.mem_write(DS, baseline)
                    cpu.mem_write(DS + 0x6000, bytes(0x200))
                    w(0x6000, 1)
                    w(0x7740, 13)
                    w(0x4e00, 200)
                    w(0x4f78, 35)
                    w(0x7730 + 2*195, trials)
                    w(0x7730 + 2*192, 208)
                    for a, v in zip((0x544c, 0x5564), seed):
                        cpu.mem_write(DS + a, pack('<I', v))
                    slot(1, n, 2)
                    if state:
                        slot(2, 47, state)
                        slot(3, 208, 2)
                        w(0x6246 + 34*2, 6)  # Próximo actor antes de hablar.
                        w(0x6240 + 34*3, 5)  # Actor en tránsito.
                    w(0x6f5a, 0)
                    w(0x6f5c, 0x4000)
                    run(0x64fe, 0x652a)
                    require(word(0x6f5a) == 2 and not byte(0x6054), (n, 'parada'))
                    if state:
                        require(byte(0x6055) == 2 and word(0x60d0) == 208
                                and word(0x6240 + 34*3) == 5, (n, 'LS 208'))
                    # Saltar el cuerpo del diálogo. Se aísla el azar del tráfico.
                    w(0x6f5a, resume)
                    run(0x64fe, 0x652a)
                    locals2 = 0x6240 + 34*2
                    require(word(locals2) == 10 and word(locals2+2) == 6 and rng() == seed,
                            (n, 'argumentos de SC 47'))
                    for _ in range(4):
                        if byte(0x6054) != 2:
                            break
                        run(0x64fe, 0x652a)
                    key = (n, state, trials, *seed)
                    if trials == 3:
                        require(not byte(0x6054) and rng() == seed, (n, 'pruebas terminadas'))
                        yield key, (0, *seed, 0)
                        continue
                    require(byte(0x6054) == 1 and word(0x600a) == 0x23
                            and word(locals2+4) == (10 + seconds)*60, (n, 'espera'))
                    ticks = 0
                    while byte(0x6054) == 1:
                        require(ticks < 162, (n, 'fin de espera'))
                        w(0x7756, 6)
                        w(0x2ed0, 24)
                        run(0x3e8, 0x423)
                        ticks += 1
                    require(byte(0x6054) == 2, (n, 'reanudar'))
                    yield key, (3*ticks, *rng(), word(locals2+6))


def restore_text():
    """4442, A5CC, A624 y AFBC con texto real y fondo de prueba no uniforme."""
    cpu, records, run, word, _ = message_clock(draw=True, face=2)
    cpu.mem_map(0x50000, 0x30000)

    def w(k, v):
        cpu.mem_write(DS + k, pack('<H', v & 65535))

    def b(k, v):
        cpu.mem_write(DS + k, bytes([v]))

    # Igual que en texto_actores. Se omiten la búsqueda de pantalla ya
    # elegida y el marcado de regiones sucias, se mantiene la copia VGA.
    cpu.mem_write(0xacb2, b'\xeb\x27')
    cpu.mem_write(0xe4c6, b'\xcb')
    for a, v in ((0x3b9c, 144), (0x6f70, 0x5000), (0x6f80, 0x7000),
                 (0x6f90, 0x6000), (0x1ff6, 1), (0x3ba0, 0x101)):
        w(a, v)
    run(0xa4e, 0xa54)
    background = bytes((i*3 + i//320) % 220 + 32 for i in range(320*144+800))
    cpu.mem_write(0x70006, background)
    steady = pans = residual = 0
    for x, y, left, ink, raw in samples(records):
        # Mirador de una pantalla, cartel del muelle y vendedor de la
        # calle baja en el extremo derecho de su cámara.
        room, shifts = {0: (38, (0,)), 144: (33, (-8, 0, 8)), 160: (35, (-8, 0))}[left]
        for dx in shifts:
            for a, v in ((0x3d1c, x), (0x3d90, y), (0x21dc, left+160), (0x394a, left//8),
                         (0x4de4, left//8), (0x4ec2, -1), (0x7762, 1)):
                w(a, v)
            run(0xa309, 0xa36e)
            w(0x3e92, word(0x5108))
            w(0x3e9e, word(0x536c))
            b(0x3246, 0)
            b(0x6156, 0)
            b(0x38bc, ink)
            b(0x4f78, room)
            cpu.mem_write(DS + 0x2fd2, raw.replace(b'\r', b'\xff\x01') + b'\0')
            cpu.mem_write(0x50006, background)
            cpu.mem_write(0x60006, bytes(5860))
            run(0xa422, 0xa4f2)
            before = cpu.mem_read(0x50006, len(background))
            mask = cpu.mem_read(0x60006, 5860)
            require(word(0x4ec2) != 65535 and before != background and any(mask), 'tinta')
            w(0x7762, 255)  # Se aísla la restauración de la pose del hablante.
            b(0x4ddd, 255)
            w(0x5978, 84)
            w(0x30d2, left+160)
            w(0x21dc, left+160+dx)
            w(0x394a, (left+dx)//8)
            run(0x4442, 0x4458)
            after = cpu.mem_read(0x50006, len(background))
            cleared = cpu.mem_read(0x60006, 5860)
            if not dx:
                require(before == after and mask == cleared and word(0x5978) == 84, 'quieto')
                steady += 1
                continue
            require(word(0x4ec2) == 65535 and not word(0x5978), 'cancelación')
            # Los dos encuadres comparten 39 franjas de ocho píxeles por
            # fila. La franja nueva se pinta en otra rutina.
            first = left + max(0, dx)
            for i in range(first, first+144*320, 320):
                require(after[i:i+312] == background[i:i+312], (room, dx, i, 'restauración'))
                require(not any(cleared[i//8:i//8+39]), (room, dx, i, 'máscara'))
            residual += int(after != background or any(cleared))
            pans += 1
    require((steady, pans) == (112, 111), ('cobertura de texto', steady, pans))
    print(steady, 'páginas conservadas y', pans, 'barridos con fondo y máscara restaurados')
    print(residual, 'restos fuera de la zona común de 312 x 144')


def poster(exe):
    """Seleccionar y leer el cartel de OC 438 desde los cuatro bits de la copia."""
    cpu, records, run, word, _ = message_clock()
    code = records[33, 'OC_0438'][2]
    cpu.mem_write(0x40000, code)
    choices = {0x2c: 'posterRescue', 0x5a: 'posterLove', 0x7f: 'posterChuck',
               0xbe: 'posterPirate', 0x100: 'posterElection'}
    pages = json.loads((ROOT / 'game/dialogues/muelle.json').read_bytes())
    for entry, name in choices.items():
        p = 0x10a if entry == 0x100 else entry
        require(code[p:p+2] == b'\xd8\x0f', (entry, 'printEgo'))
        raw = code[p+2:code.index(0, p+2)]
        lines = [text.decode('cp850').replace(chr(96), '"') for text in raw.split(b'\xff\x03')]
        require(lines == pages[name], (name, lines))
    rows = subprocess.check_output([exe, '--cartel'], text=True).splitlines()
    require(len(rows) == 128, 'estados del cartel')
    observed = set()
    for i, name in enumerate(rows):
        bits = bool(i & 3), bool(i & 8), bool(i & 16), bool(i & 96)
        for k, enabled in zip((304, 85, 407, 412), bits):
            cpu.mem_write(DS + 0x4d44 + k//8, bytes([int(enabled) << (k % 8)]))
        cpu.mem_write(DS + 0x6f5a, pack('<HH', 0x27, 0x4000))
        for _ in range(4):
            run(0x64fe, 0x652a)
            if word(0x6f5a) in choices:
                break
        require(name == choices[word(0x6f5a)], (i, bits, name))
        observed.add(name)
    require(observed == set(choices.values()), 'ramas del cartel')
    print('OC 438, 128 estados, 5 ramas y 6 páginas')


def verify(exe):
    cases = list(reference())
    require(len(cases) == 98, 'cobertura de LS 216/218')
    queries = ''.join(f'{t} {x} {y}\n' for (_, _, t, x, y), _ in cases)
    rows = subprocess.check_output([exe], input=queries, text=True).splitlines()
    for (case, expected), row in zip(cases, rows, strict=True):
        actual = tuple(map(int, row.split()))
        require(expected == actual, (case, expected, actual))
    print(len(rows), 'casos de LS 216/218 y SC 47')
    print('Pasos y primer actor', sorted({(delay, actor) for _, (delay, _, _, actor) in cases}))


if __name__ == '__main__':
    restore_text()
    poster(sys.argv[1])
    verify(sys.argv[1])
    print("C++ coincide en los casos de tráfico y repinta 4 encuadres de 320 x 144")
