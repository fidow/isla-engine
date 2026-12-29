"""Separa las marcas de recurso de los grupos de audio en ambos disparos."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

import numpy as np
from auditoria_mar_efectos import vacio, ocupado
from auditoria_sonido import native
from auditoria_sonido_mezcla import Monitor, ROUTES
from auditoria_sonido_rutas import Partida, ROOT, RATE, CORE, ms


def pickup(trace, number):
    # La marca de recurso puede caer un cuadro durante la asignación.
    # Anotar el intervalo completo y conservar aparte todas las transiciones.
    positions = [i for i, (_, _, ids) in enumerate(trace) if number in ids]
    return [trace[positions[0]][:2], trace[positions[-1]+1][:2]]


def db(values):
    value = np.sqrt(np.mean(np.asarray(values)**2))
    return round(float(20*np.log10(value)), 3) if value else None


def measure(g, case, probe):
    g.restore('canon_cargado')
    mon = Monitor(g)
    marks = []

    def record(machine):
        active = tuple(n for n in (29,30) if machine.b(0x5b18+n)&127)
        if not marks or marks[-1][2] != active:
            marks.append((g.frame-mon.start, g.a.samples-mon.origin, active))

    g.observers.append(record)
    (ocupado if case=='ocupado' else vacio)(g)
    g.observers.remove(record)
    mon.report(g)
    fm, cm = pickup(marks,30), pickup(marks,29)
    f, c = pickup(mon.fx,30), pickup(mon.fx,29)
    overlap = f[1][1]-c[0][1]
    if (case=='ocupado') != (overlap>0):
        raise AssertionError(('grupos', case, f, c))
    first = c[0][1]
    # Se alinea el comienzo del grupo de 29. En el motor la rama con
    # pasajero mantiene 30 desde report hasta flight, seis ciclos de tres.
    tick = round((first-f[0][1])*30/RATE)
    hold = 18 if case=='ocupado' else 0
    # Diez ventanas RMS de 1/300 s por paso de 30 Hz.
    limits = [-180,0,180,360,540,720,900,1080]
    width = tick+(limits[-1]+9)//10
    fx = native(probe,'--effects',f'{width} 3 0 30 {tick} 29 {tick+hold} -30\n')
    if not np.all(fx[tick:tick+hold,:2] == [29,30]) or fx[tick+hold,1]:
        raise AssertionError('fin de la mecha')
    mixed = fx[:,10:].reshape(-1)
    dry = native(probe,'--effects',f'{width} 1 {tick} 29\n')[:,10:].reshape(-1)
    if not hold and np.any(mixed[tick*10:]!=dry[tick*10:]):
        raise AssertionError('mecha presente en vacío')
    levels = []
    for a,b in zip(limits, limits[1:]):
        lo,hi = tick*10+a, tick*10+b
        block = mon.voltage[first+160*a:first+160*b].astype(float)/32768
        if len(block)!=(b-a)*160 or len(mixed[lo:hi])!=b-a or len(dry[lo:hi])!=b-a:
            raise AssertionError(('ventana incompleta', case, a, b))
        levels.append([db(block),db(mixed[lo:hi]),db(dry[lo:hi])])
    return dict(case=case, marked=[fm,cm], groups=[f,c], mark_changes=marks,
                logical_overlap_ms=ms(fm[1][1]-cm[0][1]), group_overlap_ms=ms(overlap),
                levels=levels, ticks=[tick,hold])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core',type=Path, default=CORE)
    parser.add_argument('--states',type=Path, required=True)
    parser.add_argument('--probe',type=Path, required=True)
    parser.add_argument('--case',choices=('vacio','ocupado'))
    args = parser.parse_args()
    if args.case:
        with TemporaryDirectory(dir=ROOT/'build') as folder:
            filename = 'canon_cargado.estado'
            shutil.copyfile(args.states/filename, Path(folder)/filename)
            with Partida(args.core, ROOT/'MONKEY',folder) as g:
                print(json.dumps(measure(g,args.case,args.probe),allow_nan=False))
        return
    results = {}
    for folder in ROUTES:
        results[folder] = {}
        for case in ('vacio','ocupado'):
            cmd = [sys.executable,'-B','-X','utf8',__file__,'--case',case,
                   '--core',args.core,'--states',args.states/folder,'--probe',args.probe]
            run = subprocess.check_output(cmd,text=True,encoding='utf8')
            results[folder][case] = json.loads(next(x for x in run.splitlines() if x.startswith('{')))
    print(json.dumps(results,indent=2,allow_nan=False))


if __name__ == '__main__':
    main()
