"""Observa LS 215 en LF 35 al acercar el cursor a la rata cinco veces."""
import argparse
import json
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
from partida_vga import CORE, Partida
from ruta_vga_inicio import jugar
from ruta_vga_pueblo import _viajar
from auditoria_sonido_rutas import db, ROOT, RATE, ms


def route(g):
    jugar(g,lambda name: None)
    _viajar(g, 66, 124, 33)
    for _ in range(6):
        if g.camera == 688:
            break
        g.click(305, 138, after=400)
    g.world(997, 96, after=435)
    if g.room != 35 or g.var(234):
        raise AssertionError(('inicio de la calle', g.status()))


def measure(g):
    start, zero = g.frame, g.a.samples
    blocks, cursor, activity, commands = [], [], [], []
    def record(track, value):
        if not track or track[-1][2]!=value:
            track.append((g.frame-start, g.a.samples-zero, value))
    def watch(g):
        record(cursor,g.var(234))
        record(activity,tuple(n for n,v in enumerate(g.read(0x5b19,170),1) if v&127))
        record(commands,tuple(g.read(0x768e,g.b(0x729e))))

    g.a.audio_sink=lambda _, raw: blocks.append(raw)
    g.observers.append(watch)
    watch(g)
    g.click(32,132,after=460)
    g.click(25,132,after=440)
    g.move(30,75).step(850)
    for _ in range(5):
        if g.var(234)==5:
            break
        g.move(68,131).step(300).move(30,75).step(1100)
    g.observers.remove(watch)
    g.a.audio_sink=None
    if [v for _,_,v in cursor]!=list(range(6)) or g.actor(2)['room']:
        raise AssertionError(('cinco reacciones',cursor,g.status()))

    signal=np.frombuffer(b''.join(blocks),dtype='<i2').reshape(-1,2).astype(float)
    if len(signal)!=g.a.samples-zero:
        raise AssertionError('tamaño del bloque de audio')
    def window(a,b):
        values=signal[a:b]
        if len(values)!=b-a:
            raise AssertionError(('ventana de la rata',a,b,len(values)))
        values=values-values.mean(axis=0)
        return [db(np.max(abs(values))),db(np.sqrt((values**2).mean()))]

    reactions=[]
    for (_,pos,n),(_,end,_) in zip(cursor[1:],cursor[2:]+[(0,len(signal),0)]):
        queued=[ms(p-pos) for f,p,q in commands if pos<=p<end and 68 in q]
        active=[[ms(p-pos),ms(v-pos)] for (_,p,q),(_,v,_) in
                zip(activity,activity[1:]+[(0,len(signal),())]) if pos<=p<end and 68 in q]
        reactions.append(dict(number=n,sample=pos,queued_ms=queued,active_ms=active,
                              before=window(pos-RATE//2,pos),after=window(pos,pos+RATE//2),
                              result=window(pos,pos+(3 if n==5 else 1)*RATE)))
    counts=[len(r['queued_ms']) for r in reactions]
    card=g.w(0x2286)
    if card not in (0,3) or counts!=([1,1,1,1,6] if card==0 else [0]*5):
        raise AssertionError(('órdenes de 68',card,counts))
    return dict(cards=[card,g.var(48)],frames=g.frame-start,samples=len(signal),
                reactions=reactions,commands=commands,activity=activity)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--core',type=Path,default=CORE)
    parser.add_argument('--profile',choices=('ad','speaker'),required=True)
    args=parser.parse_args()
    settings={} if args.profile=='ad' else dict(
        sblaster_type='none',sblaster_adlib_mode='none',midi='disabled',tandysound='auto')
    with TemporaryDirectory(dir=ROOT/'build') as d:
        with Partida(args.core, ROOT/'MONKEY',d,config=settings) as g:
            route(g)
            report=measure(g)
    print(json.dumps(report,allow_nan=False))


if __name__=='__main__':
    main()
