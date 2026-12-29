"""Mide señal en la partida original con y sin AdLib, sin conservar audio."""
import argparse
from collections import Counter
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from partida_vga import CORE, Partida
from ruta_vga_inicio import jugar
from ruta_vga_pueblo import hasta_tienda
from auditoria_sonido_rutas import db, ROOT


def observe_route(g):
    power, rooms, activity, cues, cards, marks = [], [], [], [], [], []
    def audio(_, raw):
        block = np.frombuffer(raw, dtype='<i2').astype(np.int32)
        if not len(block):
            return
        power.append((len(block)//2, int(np.max(abs(block))), int(np.sum(block**2,dtype=np.int64)),
                      int(block.sum()), int(np.ptp(block[::2])), int(np.ptp(block[1::2])),
                      int(block[0]), int(block[-2])))
    def watch(machine):
        if machine.frame < 730:
            return
        frame = machine.frame
        card = machine.w(0x2286), machine.var(48)
        if not cards or cards[-1][1] != card:
            cards.append((frame, card))
        if not rooms or rooms[-1][1] != g.room:
            rooms.append((frame, g.room, len(power)))
        q = tuple(machine.read(0x768e,machine.b(0x729e)))
        if not cues or cues[-1][1] != q:
            cues.append((frame,q))
        playing = tuple(i+1 for i,c in enumerate(machine.read(0x5b19,170)) if c&127)
        if not activity or activity[-1][1] != playing:
            activity.append((frame, playing))

    def mark(name):
        marks.append((g.frame, name))

    g.a.audio_sink = audio
    g.observers.append(watch)
    jugar(g, mark)
    hasta_tienda(g, callejón=True)
    g.observers.remove(watch)
    g.a.audio_sink = None

    blocks = np.asarray(power,dtype=np.int64)
    tracks = []
    for (f,n,i), (end,_,j) in zip(rooms, rooms[1:]+[(g.frame+1, 0, len(power))]):
        a = blocks[i:j]
        samples = int(a[:,0].sum())
        if not samples:
            continue
        changing = (np.maximum(a[:,4], a[:,5]) > 9)
        changing[1:] |= (abs(a[1:,6]-a[:-1,7]) > 9)
        mean = float(a[:,3].sum())/(samples*2)
        variance = max(0, float(a[:,2].sum())/(samples*2)-mean*mean)
        heard = Counter(x for k,q in cues if f <= k < end for x in q)
        active = Counter()
        for (u, ids), (v, _) in zip(activity, activity[1:]+[(g.frame+1,())]):
            size=min(v,end)-max(u,f)
            if size>0:
                for x in ids:
                    active[x] += size
        tracks.append(dict(room=n, begin=f, frames=end-f, samples=samples,
                           peak_db=db(int(a[:,1].max())),
                           rms_db=db(np.sqrt(int(a[:,2].sum())/(samples*2))),
                           commands=dict(heard), active=dict(active),
                           dc=round(mean, 3), ac_db=db(np.sqrt(variance)),
                           changing=int(changing.sum()),
                           nonzero=int((a[:,1]>9).sum())))
    if not any(t['room']==78 for t in tracks):
        raise AssertionError('no se ha alcanzado la iglesia')
    return dict(cards=cards, frames=g.frame, rooms=tracks, marks=marks)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core', type=Path, default=CORE)
    parser.add_argument('--profile', choices=('ad','speaker','tandy'), required=True)
    args = parser.parse_args()
    settings = {} if args.profile=='ad' else dict(
        sblaster_type='none',sblaster_adlib_mode='none',midi='disabled',
        tandysound='on' if args.profile=='tandy' else 'auto')
    with TemporaryDirectory(dir=ROOT/'build') as directory:
        with Partida(args.core, ROOT/'MONKEY',directory,config=settings) as g:
            data=observe_route(g)
    print(json.dumps(data))


if __name__ == '__main__':
    main()
