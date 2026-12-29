"""Calibración eléctrica con un operador senoidal sin partitura."""
import argparse
from ctypes import CDLL
import json
from pathlib import Path

import numpy as np
from auditoria_sonido import RATE, render_effects


def probe(lib, fnum, block, scale, release=0):
    # La modulación se atenúa al máximo. Para medir la liberación se
    # mantiene la portadora un quinto de segundo y se apaga el bit de B0.
    key = block<<2 | fnum>>8
    writes = [(0,r,v) for r,v in [
        (1,32), (0x20,33), (0x23,35 if release else 33),
        (0x40,63), (0x43,scale<<6), (0x60,240), (0x63,240),
        (0x80,0), (0x83,release or 15), (0xc0,0),
        (0xa0,fnum&255), (0xb0,0x20|key)]]
    if not release:
        samples = render_effects(lib,writes,RATE//10)[120:,0]
        return np.sqrt(np.mean(samples**2))
    stop = RATE//5
    writes.append((stop,0xb0,key))
    x = abs(render_effects(lib,writes,RATE+stop)[:,0])[stop:]
    peaks = np.flatnonzero((x[1:-1] >= x[:-2]) & (x[1:-1] > x[2:]) & (x[1:-1] > .002))+1
    peaks = peaks[peaks>12]
    if len(peaks)<4:
        raise AssertionError(('sin máximos',release,block))
    return -float(np.polyfit(peaks/RATE,np.log(x[peaks]),1)[0])


def measure(lib):
    # El segundo código de escala da la curva básica en unidades de 1/32
    # de octava de amplitud. Para los otros códigos la escala es 2, 0 o 4.
    rows = []
    table = []
    for i in range(16):
        fnum = i*64+25
        reference = probe(lib,fnum,7,0)
        step = round(-32*np.log2(probe(lib,fnum,7,2)/reference))
        table.append(int(step))
    worst = 0.
    for block in range(8):
        for i in range(16):
            fnum = i*64+42
            reference = probe(lib,fnum,block,0)
            for scale, multiplier in ((1,2),(2,1),(3,4)):
                actual = -20*np.log10(probe(lib,fnum,block,scale)/reference)
                predicted = max(table[i]-8*(7-block),0)*multiplier*20*np.log10(2)/32
                worst = max(worst, abs(actual-predicted))
    if worst>.25:
        raise AssertionError(('atenuación',worst))
    for release in range(5,12):
        for block in (3,4):
            observed = probe(lib,93,block,0,release)
            predicted = 49716*np.log(2)/32/8192*2**release*(1+.25*(block//2))
            if abs(observed/predicted-1)>.02:
                raise AssertionError(('liberación',block,release,observed,predicted))
            rows.append([release,block,round(observed,4),round(float(predicted),4)])
    return dict(curve=table, comparisons=8*16*3, max_error_db=round(float(worst),4), release=rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--opl',type=Path,required=True)
    opt = parser.parse_args()
    print(json.dumps(measure(CDLL(str(opt.opl.resolve()))),indent=2))
