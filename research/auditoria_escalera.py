"""Contrasta LS 205 y EN 34 al regresar a la iglesia tras la invitación."""
from argparse import ArgumentParser
from hashlib import sha256
import subprocess
import numpy as np
from pathlib import Path
from shutil import copyfile
from partida_vga import Partida
from ruta_vga_final import Final
import json

def capture(g,folder):
    copyfile(folder/"invitacion.estado",g.path("inicio.estado"))
    g.restore("inicio")
    g.key("3",after=150)
    Final(g,lambda _:None).libre(35)
    g.world(160,76,after=0)
    rows={}
    frames=[]
    controls=[]
    times={}
    seen=0
    for _ in range(2200):
        frames.append(np.asarray(g.a.rgb().convert("RGB"))[:144] >> 2)
        controls.append(g.control)
        times[g.var(11)]=(len(frames)-1,g.mouse)
        a=g.actor(1)
        rows[g.var(11)]=[g.room,a["x"],a["y"],a["face"],g.w(0x38c4),a['pose'],a['moving'],g.camera,*g.control]
        if g.room==34:
            seen+=1
            if seen>=250:
                values=list(rows.values())
                start=next(i for i,row in enumerate(values) if row[0]==35 and row[4]==85)
                end=next(i for i,row in enumerate(values) if row[0]==34 and row[6]==0)
                return values[start:end+1],list(times.values())[start:end+1],frames,controls
        g.step()
    raise AssertionError(g.status())

if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("motor")
    cli.add_argument("partida",type=Path)
    cli.add_argument("--salida",type=Path,default=Path("build/privado/escalera"))
    args=cli.parse_args()
    args.salida.mkdir(parents=True,exist_ok=True)
    with Partida(out=args.salida) as game:
        data,times,frames,controls=capture(game,args.partida)
    raw=args.salida/"escalera.rgba"
    actual=subprocess.check_output([args.motor,str(raw)],text=True)
    pixels=np.fromfile(raw,dtype=np.uint8).reshape(-1,144,320,4)[:,:,:, [2,1,0]] >> 2
    crops=[]
    for i,((t,(mx,my)),row,model) in enumerate(zip(times,data,pixels,strict=True)):
        x,y=row[1]-row[7],row[2]
        mask=np.zeros((144,320),dtype=bool)
        mask[y-24:y+2,x-10:x+11]=True
        mask[max(0,my-8):my+9,max(0,mx-8):mx+9]=False
        # Al entrar en LF 34 la pantalla se presenta después del cambio de sala.
        delay=0
        if i and data[i-1][0]!=row[0]:
            # Excluir negro y refrescos parciales por las dos bandas fijas
            # del fondo de la propia copia, sin consultar la imagen de Isla.
            def bands(frame):
                return frame[:144,245:260].tobytes()+frame[:144,298:312].tobytes()
            stable=bands(frames[times[-1][0]])
            delay=next(k for k in range(4) if bands(frames[t+k])==stable)
        source=frames[t+delay]
        different=int(np.count_nonzero(mask & (model!=source).any(axis=2)))
        def digest(image):
            return sha256(image[mask].tobytes()).hexdigest()
        crops.append(dict(offset=delay,control=controls[t+delay],pixels=int(mask.sum()),different=different,
                          original=digest(source),motor=digest(model)))

    engine=[list(map(int,line.split())) for line in actual.splitlines()]
    expected=[row[:5]+[row[7],int(crop["control"]==(1,1))]
              for row,crop in zip(data,crops,strict=True)]
    (args.salida/"escalera.json").write_text(json.dumps(dict(original=data,motor=engine,crops=crops),indent=2),encoding="utf-8")
    print("Ciclos",len(expected),len(engine),"píxeles",sum(c["pixels"] for c in crops),"distintos",sum(c["different"] for c in crops))
    for k,(a,b) in enumerate(zip(expected,engine,strict=True)):
        if a!=b:print(k,a,b)
    if len(data)!=32 or expected!=engine or any(c["different"] for c in crops):raise AssertionError("Escalera")
