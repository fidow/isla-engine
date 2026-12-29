"""Prueba Abrir en la transición a la iglesia, con controles positivo y negativo."""
from argparse import ArgumentParser
import subprocess
from pathlib import Path
from partida_vga import Partida
from ruta_vga_final import Final
from shutil import copyfile
import numpy as np
import json

def gate(g,folder,delay,visible):
    copyfile(folder/"invitacion.estado",g.path("inicio.estado"))
    g.restore("inicio")
    g.key("3",after=150)
    Final(g,lambda _:None).libre(35)
    g.step(delay)
    g.world(160,76,after=0)
    g.wait(lambda:g.room==34)
    for _ in range(220):
        if g.hero==(762,129) or g.hero==(757,128):
            a=np.asarray(g.a.rgb().convert("RGB"))[:144]>>2
            if np.count_nonzero(a)>90000 or (not visible and g.control==(0,1)):break
        g.step()
    else: raise AssertionError(g.status())
    if not visible and g.control!=(0,1):return None
    if g.control not in ((0,1),(1,1)):
        raise AssertionError(g.status())
    start=[folder.name,delay,g.frame,g.var(11),g.control,g.hero,int(np.count_nonzero(a))]
    # Partida.restore avanza un refresco. Conservar aquí la fase exacta.
    state=g.a.snapshot()
    samples=g.a.samples
    rows=[]
    for mode in ('early','none','late'):
        if rows:
            g.a.restore(state)
            g.a.frames=start[2]
            g.a.samples=samples
            g.locate()
        if (g.var(11),g.control,g.hero)!=tuple(start[3:6]):
            raise AssertionError(g.status())
        if mode=='late':g.step(45)
        if mode!='none':g.key("o",hold=1,after=40)
        else:g.step(41)
        g.world(544,95,after=720)
        rows.append([mode,g.room,g.hero,g.actor(1)["face"],g.b(0x456a+447)>>4])
    return [start,rows]

if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("motor")
    cli.add_argument("partidas",type=Path)
    cli.add_argument("--salida",type=Path,default=Path("build/privado/control_iglesia"))
    args=cli.parse_args()
    args.salida.mkdir(parents=True,exist_ok=True)
    results=[]
    motor={}
    for x in (762,757):
        motor[x]={}
        for mode in ("early","none","late"):
            fields=subprocess.check_output([args.motor,mode,str(x)],text=True).split()
            room,px,py,face,opened=map(int,fields)
            if room!=134:raise AssertionError(fields)
            motor[x][mode]=[34,(px,py),face,opened]
    with Partida(out=args.salida) as game:
        for folder in ("H-MCO-continua-k","H-MOC-continua-i"):
            for visible in (False,True):
                for delay in range(24):
                    sample=gate(game,args.partidas/folder,delay,visible)
                    if sample is not None:break
                else:raise AssertionError((folder,"No se observó la fase de transición"))
                start,rows=sample
                print(start,rows,flush=True)
                at=motor[start[5][0]]
                for mode,*actual in rows:
                    if actual!=at[mode] or actual[-1]!=int(mode!="none"):
                        raise AssertionError((start,mode,actual,at[mode]))
                results.append(dict(inicio=start,visible=visible,original=rows))
    (args.salida/"control.json").write_text(json.dumps(dict(motor=motor,casos=results),indent=2),encoding="utf-8")
