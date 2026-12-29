"""Compara el reloj AD, el divisor del manejador de IRQ y la salida PCM."""
import argparse
from collections import Counter
from ctypes import string_at
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

from auditoria_sonido_rutas import Partida, driver_base, ROOT, RATE, CORE

PIT = 1193182
DIV = 2521
PROFILES = ('2500','2750','3000','3500')


def read(g):
    data = string_at(driver_base(g), 0x3d2)
    def word(address):
        return struct.unpack_from('<H', data, address)[0]
    song = word(0x160)//4 if word(0) else 0
    pulse = word(0x16a)*120 + word(0x16c)
    # 12D74 y 12F72 delimitan la interrupción. En 12F77 el divisor de la
    # llamada al reloj del sistema desciende incluso cuando no hay pista.
    return (g.frame, g.a.samples, g.room, song, data[0x3d1], data[0x3d0],
            pulse, word(0xc), data[0x3cf], g.w(0x2ed0))


def segment(rows):
    # Se evitan los dos extremos cuando el manejador aún no ha retornado.
    points = [i for i, r in enumerate(rows) if not r[5] and r[4]]
    if not points:
        raise AssertionError('sin muestras estables del divisor')
    lo, hi = points[0], points[-1]
    first, last = rows[lo], rows[hi]
    irqs = Counter((a[4]-b[4]) % 26 for a,b in zip(rows[lo:hi], rows[lo+1:hi+1]))
    ticks = sum(k*v for k,v in irqs.items())
    distance = last[1]-first[1]
    result = dict(frame=[first[0], last[0]], trim=[lo,len(rows)-1-hi], frames=hi-lo,
                  counter=[first[4],last[4]], ticks=ticks,
                  irq_counts=dict(sorted(irqs.items())), samples=distance,
                  pcm_ms=round(distance/48,3), nominal_ms=round(ticks*DIV*1000/PIT,3),
                  pcm_as_ticks=round(distance*PIT/RATE/DIV,4))
    if first[3]:
        result.update(tempo=first[8], start=first[6:8], last=last[6:8])
        # Solo tiene sentido restar pulsos dentro de una pista sin bucle.
        if first[3] in (104,110):
            step = (last[6]-first[6])*256+last[7]-first[7]
            result['score_ticks'] = round(step/first[8],4)
            result['unaccounted'] = round(ticks-step/first[8],4)
    return result


def summarize(rows):
    output = {}
    for ad in (110,108,104):
        indices = [i for i,r in enumerate(rows) if r[3]==ad]
        begin, end = indices[0], indices[-1]+1
        if end-begin != len(indices) or end>=len(rows):
            raise AssertionError(('intervalo de pista', ad))
        record = output[ad] = segment(rows[begin:end])
        record.update(first_frame=rows[begin][0], next_frame=rows[end][0],
                      observed_ms=round((rows[end][1]-rows[begin][1])/48,3),
                      final_counter=rows[end][6:8])
    control = [r for r in rows if r[2]==33 and not r[3]]
    if len(control)<675:
        raise AssertionError('ventana de control')
    output['idle'] = segment(control[-650:])
    info = output[104]
    at = next(i for i,r in enumerate(rows) if r[2]==96)
    dock = next(i for i,r in enumerate(rows) if r[2]==33)
    info.update(room_frames=dock-at, enter=info['first_frame']-rows[at][0],
                leave=rows[dock][0]-info['next_frame'])
    nominal = (2462*256+144)//145
    sample = (nominal*DIV*44100+PIT-1)//PIT
    info['isla'] = dict(ticks=nominal, samples=sample, ms=round(sample/44.1,3))
    # Separar el alargamiento de las IRQ contadas de los dos extremos del muestreo.
    info['clock_ms'] = round(info['pcm_ms']-info['nominal_ms'],3)
    info['edges_ms'] = round((info['observed_ms']-info['pcm_ms'])-
                             (sample/44.1-info['nominal_ms']),3)
    if abs(info['unaccounted'])>1 or info['final_counter'][0]!=2462:
        raise AssertionError(('reloj incompleto', info))
    return output


def take(args):
    with TemporaryDirectory(dir=ROOT/'build') as folder:
        with Partida(args.core, ROOT/'MONKEY',folder,config={'cycles':args.cycles}) as g:
            g.start()
            rows = []
            def tick(machine):
                rows.append(read(machine))
            g.observers.append(tick)
            g.wait(lambda:g.room==33 and g.control==(1,1) and g.hero[0]>300 and g.camera==184,
                   30000,2).step(735)
            g.observers.remove(tick)
            if g.a.av.sample_rate!=RATE or g.w(0x2286)!=3:
                raise AssertionError('perfil de referencia')
            return summarize(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core', type=Path, default=CORE)
    parser.add_argument('--cycles', choices=PROFILES)
    args = parser.parse_args()
    if args.cycles:
        print(json.dumps(take(args)))
        return
    results = {}
    for profile in PROFILES:
        cmd = [sys.executable,'-B','-X','utf8',__file__,'--core',args.core,'--cycles',profile]
        out = subprocess.check_output(cmd,text=True,encoding='utf8')
        results[profile] = json.loads(next(s for s in out.splitlines() if s.startswith('{')))
    print(json.dumps(results,indent=2))


if __name__ == '__main__':
    main()
