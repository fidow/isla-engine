"""Dar el recoge-plátanos a Herman desde la partida VGA tras salir de la choza."""
from argparse import ArgumentParser
import json
from pathlib import Path
from shutil import copyfile
from subprocess import check_output


def capture(g,folder,pause):
    from ruta_vga_isla import Isla
    copyfile(folder/"isla_recoge.estado",g.path("inicio.estado"))
    g.restore("inicio")
    route=Isla(g,lambda _:None)
    for _ in range(5):
        if g.camera+319>=521:break
        route.paso(307,136,25)
        if pause:g.step(pause)
    route.objeto(321,"g")
    def state():
        return [*g.hero,g.actor(1)["face"],g.camera]
    start=state()
    rows={}
    def sample(game):
        rows[game.var(11)]=state()
    g.observers.append(sample)
    try:
        route.paso(521,110,25,mundo=True,espera=390)
    finally:
        g.observers.remove(sample)
    # El objeto 277 (llave) figura en la mochila tras entregar el 321.
    if g.room!=25 or 277 not in g.inventory:raise AssertionError(g.status())
    return dict(partida=folder.name,inicio=start,pasos=changes(rows.values(),start),
                fin=state(),llave=277 in g.inventory)


def changes(rows,previous):
    track=[]
    for row in rows:
        if row!=previous:
            track.append(row)
            previous=row
    return track


def compare(exe,data):
    failed=[]
    traces={}
    for case in data:
        source=case["inicio"]
        key=tuple(source)
        if key not in traces:
            text=check_output([exe],text=True,input=" ".join(map(str,source))+"\n")
            traces[key]=[list(map(int,line.split())) for line in text.splitlines()]
        rows=traces[key]
        steps=changes((r[:4] for r in rows),source)
        if (steps!=case["pasos"] or rows[-1][:4]!=case["fin"]
                or rows[-1][4:]!=[0,1,1] or not case["llave"]):
            failed.append((case["partida"],case["pasos"],steps))
    print("Entregas",len(data),"inicios",len(traces),"distintas",len(failed),flush=True)
    if not data or failed:raise AssertionError(failed[:2])


if __name__=="__main__":
    cli=ArgumentParser(description=__doc__)
    cli.add_argument("motor")
    group=cli.add_mutually_exclusive_group(required=True)
    group.add_argument("--partidas",type=Path)
    group.add_argument("--repetir",type=Path)
    cli.add_argument("--salida",type=Path,default=Path("build/privado/llave"))
    cli.add_argument("--pausa",type=int,default=0,help="Refrescos adicionales después de cada tramo a pie")
    args=cli.parse_args()
    if args.repetir:
        data=json.loads(args.repetir.read_text("utf8"))
    else:
        from partida_vga import Partida
        data=[]
        args.salida.mkdir(parents=True,exist_ok=True)
        with Partida(out=args.salida) as game:
            for mark in sorted(args.partidas.glob("*/creditos.estado")):
                data.append(dict(capture(game,mark.parent,args.pausa),pausa=args.pausa))
                print(data[-1],flush=True)
                (args.salida/"llave.json").write_text("[\n"+",\n".join(
                    "  "+json.dumps(row) for row in data)+"\n]\n",encoding="utf-8",newline="\n")
    compare(args.motor,data)
