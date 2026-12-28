"""Compara el divisor, los efectos largos y las órdenes solapadas del barco.

Uso: python -B -X utf8 research/contraste_sonidos.py ruta/al/ejecutable/de/la/sonda
Instrucciones de compilación en fidelidad/cierre-sonidos.md. No requiere que
el juego cargue los discos. El controlador de referencia sí los necesita.
"""
from collections import Counter
import math
import subprocess
import sys

from unicorn import UC_HOOK_INSN
from unicorn.x86_const import UC_X86_INS_OUT

from audio_ad import BASE, numbers
from bloques import require
from indice_audio import ad, resources
from mezcla_ad import Driver
from reloj_sonidos import Clock, trace


class Reference(Driver):
    def __init__(self):
        super().__init__()
        self.cpu.hook_add(UC_HOOK_INSN, self.out, None, 1, 0, UC_X86_INS_OUT)

    def reset(self):
        super().reset()
        self.reg = bytearray(256)
        self.index = None
        self.hits = set()

    def out(self, cpu, port, size, value, user):
        if port == 0x388:
            self.index = value
        elif port == 0x389:
            require(self.index is not None, 'escritura sin dirección')
            self.reg[self.index] = value
            if 0xb0 <= self.index <= 0xb8 and value & 32:
                self.hits.add(self.index-0xb0)
            self.index = None

    def snapshot(self):
        # Área de datos del controlador AD y marcas de recursos de la máquina
        # de guiones. Los dinámicos del chip y su salida analógica quedan fuera.
        return (bytes(self.cpu.mem_read(BASE, 0x5b0)),
                bytes(self.cpu.mem_read(0x197b0+0x5b18, 119)), bytes(self.reg))

    def update(self, group):
        self.hits.clear()
        for _ in range(4):
            self.irq()
        r = self.reg
        states = self.cpu.mem_read(BASE+0x176, 18)[::2]
        voices = []
        for i in range(group*3, group*3+3):
            if states[i] == 0:
                voices.append('-')
            else:
                m = (i//3)*8+i%3
                c = m+3
                fields = (states[i], r[160+i], r[176+i], (r[192+i] >> 1) & 7,
                          63-(r[64+c] & 63), r[32+c] & 15, 63-(r[64+m] & 63),
                          r[32+m] & 15, int(i in self.hits))
                voices.append(','.join(map(str, fields)))
        return ' '+' '.join(voices)


def phases(binary, driver, ids):
    output = subprocess.check_output([binary, '--fases'], text=True).splitlines()
    require(len(output) == len(ids)*4, 'número de fases')
    for phase in range(4):
        onsets = Counter()
        for index, n in enumerate(ids):
            driver.reset()
            for _ in range(phase):
                driver.irq()
            driver.play(n)
            require(driver.phase() == 4-phase and not driver.hits, ('fase', n, phase))
            for irq in range(1, 5-phase):
                driver.irq()
                require(bool(driver.hits) == (irq == 4-phase), ('ataque AD', n, phase, irq))
            skip, first = map(int, output[index*4+phase].split())
            require(skip == math.ceil(phase*44100*2521/1193182), ('reloj', phase, skip))
            # El primer valor PCM por encima del umbral no es el ataque del puerto.
            initial = 746 if n in (14, 50) else 375 if n == 48 else 374
            require(first == initial-skip, ('inicio PCM', n, phase, first))
            onsets[first] += 1
        print('IRQ previas', phase, 'hasta ataque', 4-phase, 'inicio PCM', dict(onsets))


def pour(binary, driver):
    rows = subprocess.check_output([binary, '--vertido'], text=True).splitlines()
    require(len(rows) == 4, 'fases de SC 67')
    for phase, row in enumerate(rows):
        driver.reset()
        for _ in range(phase):
            driver.irq()
        driver.play(47)
        irq = 0
        while driver.active() and irq < 600:
            driver.irq()
            irq += 1
        require(irq == 149*4-phase and not driver.active(), ('fin de AD 47', phase, irq))
        first, above, last, active, stop = map(int, row.split())
        skip = math.ceil(phase*44100*2521/1193182)
        samples = math.ceil((phase+irq)*44100*2521/1193182)-skip
        require(active == samples < stop == 66150, ('duración de AD 47', phase, row))
        require(first == 374-skip < above <= last < active, ('cola del vertido', phase, row))
        print('AD 47 fase', phase, 'IRQ', irq, 'inicio', first, 'última sobre 1e-4', above,
              'última no nula', last, 'fin', active, 'silencio hasta SC 67', stop-last-1)


def cycles(binary, driver, ids):
    # Primer estado observado de la recurrencia y duración en actualizaciones.
    # Exigir tres coincidencias del área de datos y de los registros. Comprobar
    # además cada paso de al menos dos vueltas y extender la prueba de 1.200.
    loops = {4:(9, 8820), 15:(556, 1020), 26:(2, 10), 27:(2, 67), 30:(2, 173),
             32:(2, 173), 36:(9, 8820), 48:(2, 52), 66:(4873, 2772)}
    total = 0
    for n, (start, period) in loops.items():
        count = max(1200, start)+2*period
        rows = subprocess.check_output([binary, '--ciclos'], text=True,
                                       input=f'{ids.index(n)} {count}\n').splitlines()
        require(len(rows) == count, ('longitud', n))
        driver.reset()
        driver.play(n)
        group = ad(resources()[n])[1]
        for t, row in enumerate(rows, 1):
            original = driver.update(group)
            require(row == original, ('control', n, t, row, original))
            if t == start:
                first = driver.snapshot()
            if t in (start+period, start+2*period):
                require(driver.snapshot() == first, ('estado', n, t))
            if t > start+period:
                require(row == rows[t-period-1], ('período', n, t))
        require(driver.active() == {n}, ('activo', n))
        driver.stop(n)
        require(not driver.active(), ('parada', n))
        print('AD', n, 'desde', start, 'período', period, 'observadas', count, flush=True)
        total += count
    print('Actualizaciones de los nueve efectos', total, 'nuevas', total-1200*len(loops))


def music_cues():
    from partituras_ad import ScoreDriver
    clock = Clock()
    # La orden de marcha y la espera de llegada se marcan sin simular el paseo.
    # Se ejecutan la condición sobre Var[276], la llamada a SC 140 y el sonido.
    require(clock.data(83, 203)[0x5ad:0x5bb] == bytes.fromhex(
        '9e 01 00 a0 00 79 00 2a 8c ff ae 81 01 00'), 'marcha del juramento')
    for origin in (2, 5):
        stop = 0x5bb if origin == 5 else 0x703
        events, marks = trace(83, 203, 2, {203:{0x5a3:0x5a6, 0x5ad:0x5b4, 0x5b7:0x5bb}},
                              start=0x5a3, stop=(203, stop), variables={276:origin, 96:117, 97:118})
        route = [0x5a3, 0x5ad, 0x5b7, stop] if origin == 5 else [0x5a3, stop]
        require([m[2] for m in marks] == route, ('rama del muelle', origin))
        require(events == ([(0, 117)] if origin == 5 else []), ('promesa', origin, events))
        # La consulta del salto se sustituye por cada estado de AD 118.
        require(clock.data(83, 203)[0x714:0x719] == bytes.fromhex('fc 00 00 61 00'), 'consulta 118')
        for active in (False, True):
            events, marks = trace(83, 203, 2, {203:{0x714:0x719}}, start=0x70d, stop=(203, 0x721),
                                  variables={276:origin, 97:118}, music=lambda _: (0, active))
            require(events == ([(0, 118)] if origin == 5 and not active else []),
                    ('salto de la promesa', origin, active, events))
            require(marks[-1] == (0, 203, 0x721), 'fin del salto')
    events, marks = trace(83, 201, 2, {201:{0x415:0x428}}, start=0x415, stop=(201, 0x42b),
                          variables={96:117, 97:118})
    require(events == [(0, 117)] and marks[-1] == (0, 201, 0x42b), 'reencuentro')
    print('Muelle, LS 201 y 203, dos orígenes y cuatro estados de salto')

    # Se fija el resultado de la selección de tarjeta. El planificador ejecuta
    # la demora y la llamada musical de la tienda.
    for theme in (115, 165):
        events, marks = trace(29, 200, 13, {}, start=0x1d, stop=(200, 0x24), variables={94:theme})
        require(events == [(33, theme)] and marks[-1] == (33, 200, 0x24), ('tienda', theme))
    print('LS 200, activación de 115 y 165 a los 33 pasos')

    # El fin de cada tema procede del controlador, medido por separado.
    # Sustituir solo isSoundRunning y conservar la espera en el planificador.
    scores = ScoreDriver()
    for room, script, begin, query, stop, var, theme, end in [
        (96, 200, 9, 0xd, 0x17, 81, 104, 276),
        (19, 104, 0xe6, 0xea, 0xf4, 83, 106, 276),
        (83, 140, 0, 4, 17, 96, 117, 1689)]:
        raw = clock.data(room, script)
        require(raw[query:query+5] == bytes((0xfc, 0, 0, var, 0)), ('consulta', room, script))
        finish = scores.measure(theme)[0][1]
        events, marks = trace(room, script, end//3+2, {script:{query:query+5}}, start=begin,
                              stop=(script, stop), variables={var:theme, 97:118},
                              music=lambda units: (0, units*735 < finish))
        expected = [(0, theme)]
        if theme == 117:
            expected.append((end, 118))
        require(events == expected and marks[-1] == (end, script, stop), ('música', room, events))
        require([m[0] for m in marks[:-1]] == list(range(3, end+1, 3)), ('esperas', theme))
        print('AD', theme, 'muestras', finish, 'consultas', len(marks)-1, 'salida', end)


def ship(binary, driver):
    # Mismas semillas y omisiones de dibujo que reloj_sonidos.ships. Registrar
    # también 3C (parada directa) y BC (variable local) antes de reiniciar.
    timer = Clock()
    stops = {(201, 0x1f):b'\x3c\x34', (201, 0x3b):b'\x3c\x33', (205, 0x5a):b'\xbc\x00\x40'}
    for (script, pc), data in stops.items():
        room = 71 if script == 201 else 75
        require(timer.data(room, script)[pc:pc+len(data)] == data, ('parada', script, pc))
    rows = subprocess.check_output([binary, '--barco'], text=True).splitlines()
    require(len(rows) == 540, 'pasos de ambiente')
    records = iter(rows)

    def mask():
        return sum(1 << (n-51) for n in driver.active())

    for room, script, steps, skips in [
        (71, 201, 300, {201:{4:0x12, 0x1f:0x21, 0x2d:0x30, 0x3b:0x3d, 0x4d:0x50}}),
        (75, 202, 150, {}),
        (75, 200, 90, {200:{0:0x28, 0x5c:0xec, 0x7b:0xec, 0x99:0xec, 0xb6:0xec,
                            0xd5:0xec}, 205:{0x5a:0x5d}})]:
        starts, marks = trace(room, script, steps//3, skips)
        ends = [(t, local if s == 205 else stops[s, pc][1])
                for t, s, pc, local, *_ in marks if (s, pc) in stops]
        driver.reset()
        irq = sounding = 0
        power = peak = 0.0
        for t in range(steps):
            for tick, n in ends:
                if tick == t:
                    driver.stop(n)
            for tick, n in starts:
                if tick == t:
                    driver.play(n)
            before, after, level, energy = next(records).split()
            require(int(before) == mask(), ('inicio', room, script, t, before, mask()))
            # 1470 muestras por paso, incluidas las pausas sin efectos activos.
            while irq < (t+1)*1193182//(30*2521):
                driver.irq()
                irq += 1
            require(int(after) == mask(), ('fin', room, script, t, after, mask()))
            power += float(energy)
            peak = max(peak, float(level))
            sounding += float(energy) > 0
        require(0 < peak < 1 and 0 < power, ('nivel', room, script))
        print('Sala', room, 'LS', script, len(starts), 'inicios', len(ends), 'paradas',
              sounding, 'pasos con señal de', steps, 'pico', round(peak, 6),
              'RMS', round(math.sqrt(power/(1470*steps)), 6))


if __name__ == '__main__':
    driver = Reference()
    ids = numbers()
    require(ids == [n for n in range(1, 72) if n != 53], 'banco AD')
    phases(sys.argv[1], driver, ids)
    pour(sys.argv[1], driver)
    ship(sys.argv[1], driver)
    music_cues()
    cycles(sys.argv[1], driver, ids)
