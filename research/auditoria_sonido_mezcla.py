"""Mide la señal, las órdenes y la actividad de las voces sin guardar audio."""
import argparse
from ctypes import string_at
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from auditoria_sonido_rutas import Partida, Capture, driver_base, ROOT, RATE, CORE, db, ms, replay

# Inicio, última entrada repetida y cuadros adicionales de observación.
CASES = {
    'creditos': ('cerveza', 'creditos', 3700),
    'inicio': (None, None, 0),
    'juramento': ('agua', 'fin_inmersion', 0),
    'mar': ('cubierta_fantasma', 'con_raiz', 1200),
    'iglesia': ('postcirco', None, 0),
    'bar': ('puerta', 'mesa', 9100),
    'circo': ('vigia', 'opcion1', 9300),
    'bosque': ('compras', 'tesoro218', 9500),
    'zarpar': ('zarpar_carla', 'arenga', 9600),
    'isla': ('canon_cargado', 'isla_presa', 9700),
    'regreso': ('regreso_9', 'melee', 900),
    'tendero': ('ventas_espada', None, 0),
    'calle': ('invitacion', 'iglesia', 900),
    'calle_larga': ('invitacion', 'iglesia_ext', 9800),
    'mapa': ('vigia', 'mapa', 9400),
    'camarote': ('collar', 'cubierta_fantasma', 9400),
    'vapores': ('antes_canela', 'dormido', 9500),
}


class Monitor(Capture):
    def __init__(self, g):
        self.packets, self.voices = [], []
        super().__init__(g)

    def signal(self, frame, raw):
        self.packets.append(raw)
        super().signal(frame, raw)

    def observe(self, g):
        super().observe(g)
        base = driver_base(g)
        count = sum(bool(v & 32) for v in string_at(base+0x48c+0xb0, 9))
        self.voices.append(count)

    def window(self, a, b):
        a = max(0, a)
        b = min(b, len(self.voltage))
        if b <= a:
            return []
        v = self.voltage[a:b].astype(float)
        peak = int(np.max(abs(v)))
        rms = np.sqrt(np.mean(v**2))
        high = np.sqrt(np.mean(np.diff(v, axis=0)**2)) if len(v)>1 else 0
        start = int(np.searchsorted(self.times, a, side='right'))+1
        finish = int(np.searchsorted(self.times, b, side='right'))+1
        count = self.voices[start:finish]
        return [db(peak), db(rms), db(high),
                round(float(np.mean(count)), 2) if count else None,
                max(count, default=0)]

    def edge(self, frame, pos, a, b, loop=False):
        # 500 ms a cada lado. Las ventanas centrales aíslan 100 y 20 ms.
        limits = [-500, -100, -20, 0, 20, 100, 500]
        windows = [self.window(pos+i*48, pos+j*48) for i, j in zip(limits, limits[1:])]
        return dict(frame=frame, source=a, target=b, loop=loop, levels=windows,
                    voices=self.voices[max(0, frame-3):frame+4])

    def report(self, g):
        result = super().report(g)
        self.voltage = np.frombuffer(b''.join(self.packets), dtype='<i2').reshape(-1, 2)
        self.packets.clear()
        if len(self.voltage) != self.samples or len(self.voices) != len(self.times)+1:
            raise AssertionError((len(self.voltage), self.samples, len(self.voices), len(self.times)))
        edges, tracks, effects = [], [], []
        for i, (frame, pos, n) in enumerate(self.songs):
            if i:
                edges.append(self.edge(frame, pos, self.songs[i-1][2], n))
            if not n:
                continue
            end = self.songs[i+1][1] if i+1 < len(self.songs) else self.samples
            periods = []
            prior = pos
            for f, p, num in self.loops:
                if pos <= p < end:
                    if num != n:
                        raise AssertionError('índice de pista')
                    edges.append(self.edge(f, p, n, n, True))
                    periods.append([ms(p-prior), *self.window(prior, p)])
                    prior = p
            first = result['music'][len(tracks)]
            finish = self.songs[i+1][0] if i+1 < len(self.songs) else len(self.voices)
            attacks = [f for f in range(frame, finish) if self.voices[f]]
            if not attacks:
                raise AssertionError(('sin voces', n, frame, finish))
            tracks.append(dict(number=n, frame=frame, ms=ms(end-pos), levels=self.window(pos, end),
                               first_ms=first['first_ms'], key_on_frame=attacks[0]-frame,
                               key_off_frames=finish-1-attacks[-1],
                               initial=(not i), ongoing=end == self.samples, periods=periods))
        for (frame, pos, ids), (_, end, _) in zip(self.fx, self.fx[1:]+[(0, self.samples, [])]):
            if not ids:
                continue
            if len(ids) != 1 and not ({17, 18, 19, 20} & set(ids)):
                continue
            effects.append(dict(frame=frame, ids=list(ids), ms=ms(end-pos),
                                levels=self.window(pos, end),
                                head=self.window(pos, min(pos+RATE//2, end))))
        return dict(frames=result['frames'], samples=result['samples'], tracks=tracks,
                    edges=sorted(edges, key=lambda x:x['frame']), effects=effects,
                    music_effect_frames=self.overlaps, suppressed=result['during_music'],
                    rooms=result['rooms'], silence=result['silence_ms'])


def original(args):
    with TemporaryDirectory(dir=ROOT/'build') as directory:
        name, finish, extra = CASES[args.case]
        if name:
            file = name+'.estado'
            shutil.copyfile(args.states/file, Path(directory)/file)
        with Partida(args.core, ROOT/'MONKEY', directory) as g:
            if name:
                g.restore(name)
            else:
                g.start()
            monitor = Monitor(g)
            if args.case == 'inicio':
                g.wait(lambda: g.room == 33 and g.control == (1, 1)
                       and g.hero[0] > 300 and g.camera == 184, 30000, 2).step(50)
            elif args.case == 'iglesia':
                from ruta_vga_pueblo import hasta_tienda
                hasta_tienda(g, callejón=True)
            elif args.case == 'tendero':
                from auditoria_seguimiento import seguir
                seguir(g)
            elif finish:
                data = json.loads((args.states/'original.json').read_text(encoding='utf8'))
                replay(g, data, name, finish, extra)
            else:
                g.step(extra)
            return monitor.report(g)


ROUTES = ('T-CMO-continua-b', 'T-OMC-recargas-b', 'H-MCO-recargas-b')
TRACKS = {53: 'mar', 100: 'creditos', 101: 'bar', 102: 'zarpar',
          103: 'calle_larga', 104: 'inicio', 105: 'zarpar', 106: 'isla',
          107: 'regreso', 108: 'inicio', 109: 'bosque', 110: 'inicio',
          111: 'camarote', 112: 'mapa', 113: 'circo', 114: 'tendero',
          115: 'vapores', 116: 'isla', 117: 'creditos', 118: 'creditos'}


def compare(cases, probe):
    # La ventana empieza en la marca del controlador. Para las carreras con
    # espera de usuario se selecciona la visita continua de mayor duración.
    measured = {}
    credits = ['creditos', *ROUTES[1:]]
    events = []
    commands = []
    for number, name in TRACKS.items():
        scene = cases[name]
        track = max((x for x in scene['tracks'] if x['number'] == number), key=lambda x:x['ms'])
        if track['initial'] or not track['periods'] and track['ongoing']:
            raise AssertionError(('pista parcial', number))
        measured[number] = track
        commands.append(f'T {number}')
        if track['periods']:
            if len(track['periods']) < 2:
                raise AssertionError(('segunda vuelta', number))
            for n in (1, 2):
                commands.append(f'B {number} {n} 0 {number}')
                events.append((name, number, number, n))
        else:
            commands.append(f'B {number} 1 0 0')
            events.append((name, number, 0, 0))
    for name in credits:
        track = next(x for x in cases[name]['tracks'] if x['number'] == 118)
        elapsed = track['ms'] - sum(p[0] for p in track['periods'])
        end = next(e for e in cases[name]['edges'] if e['source']==118 and not e['loop'])
        commands.append(f"B 118 {len(track['periods'])} {round(elapsed*44.1)} {end['target']}")
        events.append((name, 118, end['target'], 0))
    for n in (17, 18, 19, 20):
        commands.append(f'E {n} {44100//2}')
    reply = subprocess.check_output([probe], text=True, input='\n'.join(commands)+'\n')
    levels, checks, fireworks = [], [], []
    for row in reply.splitlines():
        p = row.split()
        n = int(p[1])
        if p[0] == 'T':
            track = measured[n]
            k = int(p[2])
            span = (track['periods'][k-1] if track['periods'] else [track['ms'], *track['levels']])
            levels.append(dict(ad=n, case=TRACKS[n], part=k, original_ms=span[0],
                               engine_ms=round(int(p[4])/44.1, 3),
                               original=span[1:4], engine=list(map(float, p[5:])),
                               onsets=[track['first_ms'], track['key_on_frame'],
                                       round(int(p[3])/44.1, 3)] if k==1 else []))
        elif p[0] == 'B':
            name, a, b, q = events[len(checks)]
            if a!=n or b!=int(p[4]):
                raise AssertionError(('relevo', a, b, p))
            edges = [e for e in cases[name]['edges'] if e['source']==a and e['target']==b]
            if not edges:
                raise AssertionError(('ausencia de cambio', name, a, b))
            edge = edges[max(0, q-1)]
            values = np.asarray(list(map(float, p[5:]))).reshape(-1, 3)
            checks.append(dict(case=name, source=a, target=b, loop=q, at_frame=edge['frame'],
                               offset_samples=int(p[3]), voices=edge['voices'],
                               original=[v[1] for v in edge['levels']],
                               engine=values[:, 1].tolist()))
        elif p[0] == 'E':
            samples = [[f['head'][i] for name in credits for f in cases[name]['effects']
                        if f['ids']==[n] and f['ms']>=500] for i in range(3)]
            if not samples[0]:
                raise AssertionError(('faltan fuegos', n))
            fireworks.append(dict(ad=n, n=len(samples[0]),
                                  original=[[min(v), round(float(np.median(v)), 3), max(v)]
                                            for v in samples],
                                  engine=list(map(float, p[3:6]))))
        else:
            raise AssertionError(('sonda', p))
    if (len(levels),len(checks),len(fireworks)) != (32,35,4):
        raise AssertionError(('cobertura', len(levels),len(checks),len(fireworks)))
    delta = np.asarray([x['engine'] for x in levels])-np.asarray([x['original'] for x in levels])
    if not np.isfinite(delta).all():
        raise AssertionError('nivel no finito')
    return dict(levels=levels, mean_absolute_db=np.round(np.mean(abs(delta),axis=0),4).tolist(),
                edges=checks, fireworks=fireworks,
                suppressed={name:cases[name]['suppressed'] for name in credits},
                simultaneous_frames=sum(scene['music_effect_frames'] for scene in cases.values()),
                follow=dict(rooms=cases['tendero']['rooms'], tracks=cases['tendero']['tracks'],
                            edges=cases['tendero']['edges']),
                frames={name:scene['frames'] for name,scene in cases.items()})


def full(args):
    cases = {}
    for i, folder in enumerate(ROUTES):
        for name in (CASES if i==0 else ('creditos',)):
            states = args.tendero if name=='tendero' else args.states/folder
            cmd = [sys.executable, '-B', '-X', 'utf8', __file__, '--core', args.core,
                   '--case', name, '--states', states]
            proc = subprocess.run(cmd, encoding='utf8', text=True, capture_output=True)
            if proc.returncode:
                raise RuntimeError((folder, name, proc.stdout, proc.stderr))
            key = name if i==0 else folder
            cases[key] = json.loads(next(s for s in proc.stdout.splitlines() if s.startswith('{')))
    return compare(cases, args.probe)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--states', type=Path, required=True)
    parser.add_argument('--core', type=Path, default=CORE)
    parser.add_argument('--case', choices=CASES)
    parser.add_argument('--probe', type=Path, help='Ejecutable de auditoria_sonido_mezcla.cpp')
    parser.add_argument('--tendero', type=Path, help='Carpeta con ventas_espada.estado')
    args = parser.parse_args()
    if not args.case and (not args.probe or not args.tendero):
        parser.error('El informe de las veinte pistas requiere --probe y --tendero')
    report = original(args) if args.case else full(args)
    print(json.dumps(report, ensure_ascii=False))


if __name__ == '__main__':
    main()
