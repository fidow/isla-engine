"""Mide AD 47 en ambas rejas, el registro de voz y el final de la señal."""
import argparse
from ctypes import CDLL, string_at
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np

from auditoria_sonido_rutas import Partida, CORE, ROOT, RATE, driver_base
from ruta_vga_otis import vaso

DELAYS = (0, 3, 7, 10, 14, 17, 21, 24, 28, 33, 38, 43, 50, 59, 64)
ROUTES = ('T-CMO-continua-b', 'T-OMC-recargas-b', 'H-MCO-recargas-b')
QUIET = .0003
MAIN = .001


def span(signal, threshold):
    hot = np.flatnonzero(signal > threshold)
    return int(hot[0]), int(hot[-1])


def db(signal):
    return round(float(10*np.log10(1e-14+np.mean(signal**2))), 3)


def trial(g, cell, delay):
    g.restore('otis_grog')
    if delay:
        g.step(delay)
    if g.a.av.sample_rate != RATE or g.w(0x2286) != 3:
        raise AssertionError('perfil de referencia')
    base = driver_base(g)
    origin = g.a.samples
    pcm, rows = [], []

    def observe(machine):
        # Estado de asignación, caché de registros de voz y cola de efectos.
        assignment = string_at(base+0x176, 1)[0]
        address = int.from_bytes(string_at(base+0x1ce, 2), 'little')
        if assignment and address != 47*4:
            assignment = 0
        regs = string_at(base+0x48c, 256)
        queue = machine.read(0x768e, machine.b(0x729e))
        rows.append((machine.a.samples-origin, 47 in queue,
                     machine.b(0x5b18+47) & 127, assignment,
                     regs[0xb0] & 32, regs[0x43]))

    g.a.audio_sink = lambda _, raw: pcm.append(raw)
    g.observers.append(observe)
    if cell == 2:
        g.key('u', after=21)
    else:
        g.click(60, 182)
    vaso(g, 375)
    if cell == 2:
        g.click(160, 84, after=910)
    else:
        g.click(54, 91, after=1200)
    g.observers.remove(observe)
    g.a.audio_sink = None
    if (g.bit(76), g.bit(134)) != (cell == 1, cell == 2):
        raise AssertionError(('celda', cell, delay, g.bit(76), g.bit(134)))
    signal = np.frombuffer(b''.join(pcm), dtype='<i2').astype(float).reshape(-1, 2)/32768
    if len(signal) != g.a.samples-origin:
        raise AssertionError('captura PCM incompleta')

    mark = next(i for i, row in enumerate(rows) if row[2])
    start = rows[mark][0]
    queued = [row[0]-start for row in rows if row[1]]
    on = next(i for i in range(mark, len(rows)) if rows[i][4])
    if not rows[on][3] or not rows[on][2]:
        raise AssertionError(('asignación', cell, delay, rows[on]))
    off = next(i for i in range(on+1, len(rows)) if not rows[i][4])
    end = next(row[0] for row in rows[off:] if not row[2])
    release = rows[off][0]
    segment = signal[start:release+14400]
    peak = np.max(abs(segment), axis=1)
    first, last = span(peak, QUIET)
    first_strong, last_strong = span(peak, MAIN)
    if np.max(abs(signal[start-960:start])) > QUIET:
        raise AssertionError(('sonido previo', cell, delay))
    if last >= len(peak)-480 or not 54000 < last_strong-first_strong < 62500:
        raise AssertionError(('ventana de AD 47', cell, delay, last, last_strong))
    # Una pérdida de la marca durante la asignación no significa un apagado.
    blocks = segment[:len(segment)//160*160].reshape(-1, 160, 2)
    rms = np.sqrt(np.mean(blocks**2, axis=(1, 2)))
    return dict(cell=cell, delay=delay, queue=queued,
                pending=[t-start for t, _, _, state, *_ in rows[mark:on] if state == 1],
                gap=sum(not row[2] for row in rows[mark:on]),
                key_on=[rows[on-1][0]-start, rows[on][0]-start],
                first=first, last=last, strong=[first_strong, last_strong],
                key_off=[rows[off-1][0]-start, release-start], end=end-start,
                carrier=rows[off-1][5],
                rms_strong=list(span(rms, MAIN)),
                rms_after_db=db(signal[release:release+9600]),
                rms_160=list(span(rms, QUIET)))


def single(args):
    with TemporaryDirectory(dir=ROOT/'build') as folder:
        filename = 'otis_grog.estado'
        shutil.copyfile(args.states/filename, Path(folder)/filename)
        with Partida(args.core, ROOT/'MONKEY', folder) as g:
            return trial(g, args.cell, args.delay)


def isolated(path):
    """Efecto de la copia sin mezclador. Se varía solo el instante de soltar la voz."""
    from auditoria_sonido import Queue, run_case, render_effects, STEP, RATE as HZ

    _, _, writes = run_case(Queue(), 75, [(0, 47), (45, -47)])
    onset = next(p for p, r, value in writes if r == 0xb0 and value & 32)
    stop = writes[-1][0]
    if writes[-2:] != [(stop, 0xa0, 0), (stop, 0xb0, 0)]:
        raise AssertionError('fin de la voz')
    library = CDLL(str(path.resolve()))
    tests = []
    for delayed in (False, True):
        for delta in range(-360, 361, 24):
            at = stop+delta
            if at <= writes[-3][0]:
                raise AssertionError('orden de escrituras')
            sequence = writes[:-2]+[(at, 0xa0, 0), (at, 0xb0, 0)]
            signal = render_effects(library, sequence, 58*STEP, delayed)
            peak = np.max(abs(signal), axis=1)
            first, last = span(peak, QUIET)
            _, main = span(peak, MAIN)
            if main >= at or last <= at:
                raise AssertionError(('cola de laboratorio', delayed, delta))
            tests.append(dict(buffered=delayed, delta=delta, attack=first-onset,
                              tail=last-at, strong_end=main-at,
                              rms_after_db=db(signal[at:at+HZ//5])))
    return dict(rate=HZ, writes=len(writes), key_on=onset, key_off=stop, tests=tests)


def engine(path):
    """Usa la sonda de Isla con ventanas de 1/300 s y la parada original."""
    from auditoria_sonido import native, RATE as HZ, STEP

    series = native(path, '--effects', '75 2 0 47 45 -47\n')
    if series.shape != (75, 20):
        raise AssertionError('longitud de la sonda')
    rms = series[:, 10:].reshape(-1)
    start = int(series[0, 6])
    tick = int(np.flatnonzero(series[:, 3] != 47)[0])
    stop = tick*STEP+int(series[tick, 7])+1
    if start < 0 or stop <= start or np.max(rms[450:]) != 0:
        raise AssertionError('referencia AD 47')
    return dict(rate=HZ, first_above_0001=start, end_above_0001=stop,
                rms_147=span(rms, QUIET), rms_strong=span(rms, MAIN))


def gather(args):
    output = {}
    for route in (('.',) if (args.states/'otis_grog.estado').exists() else ROUTES):
        trials = []
        for cell in (1, 2):
            for delay in DELAYS:
                cmd = [sys.executable, '-B', '-X', 'utf8', __file__, '--core', args.core,
                       '--states', args.states/route, '--cell', str(cell), '--delay', str(delay)]
                proc = subprocess.run(cmd, encoding='utf8', text=True, capture_output=True)
                if proc.returncode:
                    raise RuntimeError((route, cell, delay, proc.stdout, proc.stderr))
                trials.append(json.loads(next(s for s in proc.stdout.splitlines()
                                              if s.startswith('{'))))
        output[route] = trials
    return output


def assemble(output, previous=None, opl=None, probe=None):
    """Los límites conservan la incertidumbre de un cuadro en cada encendido."""
    report = dict(rate=RATE, thresholds=[QUIET, MAIN], trials=output)
    if previous:
        report['previous_onsets'] = {
            k: [[x['cell'], x['delay'], *x['key_on'], x['first']] for x in rows]
            for k, rows in previous.items()}
    for key, batch in (('current', output), ('previous', previous)):
        if not batch:
            continue
        rows = [x for group in batch.values() for x in group]
        lower = max(x['first']-x['key_on'][1] for x in rows)
        upper = min(x['first']-x['key_on'][0] for x in rows)
        report[key+'_lag_bounds'] = [lower, upper]
    if opl:
        report['opl'] = isolated(opl)
    if probe:
        reference = report['engine'] = engine(probe)
        first, last = reference['rms_strong']
        for route, trials in output.items():
            for case in trials:
                begin, end = case['rms_strong']
                if abs((last-first)-(end-begin)) > 1:
                    raise AssertionError(('desfase de más de una ventana', route, case))
    return report


def run(args):
    previous = gather(args) if args.repeat else None
    return assemble(gather(args), previous, args.opl, args.probe)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--states', type=Path, default=ROOT/'build/partidas')
    parser.add_argument('--core', type=Path, default=CORE)
    parser.add_argument('--probe', type=Path)
    parser.add_argument('--opl', type=Path)
    parser.add_argument('--repeat', action='store_true', help='segunda pasada de los mismos clics')
    parser.add_argument('--cell', type=int, choices=(1, 2))
    parser.add_argument('--delay', type=int, default=0)
    args = parser.parse_args()
    print(json.dumps(single(args) if args.cell else run(args), ensure_ascii=False))
