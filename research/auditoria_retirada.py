"""R89 y R151. Entradas físicas para la retirada y la persecución en casa de Meathook."""
from argparse import ArgumentParser
import json
from pathlib import Path

from partida_vga import Partida


def retirada(g, base, etapa):
    g.restore(base + etapa)
    inicio = g.frame
    hitos = {}
    datos = []
    activa = 49 if etapa == "loro" else 201

    def observar(p):
        if p.room != 37:
            return
        guiones = {n for i, estado, tipo, n, pc in p.slots() if tipo == 2}
        if activa in guiones:
            hitos.setdefault("origen", (p.frame-inicio, p.hero, p.camera))
        if p.camera != 160:
            hitos.setdefault("retroceso", (p.frame-inicio, p.hero, p.camera))
        if 207 in guiones:
            hitos.setdefault("LS207", (p.frame-inicio, p.hero, p.camera))
        if not p.control[1]:
            hitos.setdefault("bloqueo", (p.frame-inicio, p.hero, p.camera))
        if p.camera <= 111:
            hitos.setdefault("puerta", (p.frame-inicio, p.hero, p.camera))
        if p.control[1] and p.camera <= 111:
            raise AssertionError(("Puerta alcanzable", p.status()))
        if p.bit(322):
            hitos.setdefault("huida", (p.frame-inicio, p.hero, p.camera))
        dato = [p.hero, p.camera, p.control[1], 207 in guiones, 208 in guiones,
                p.bit(322), bool(p.speech)]
        if not datos or dato != datos[-1][1]:
            datos.append((p.frame-inicio, dato))

    g.observers.append(observar)
    try:
        g.click(0, 105, after=750)
        g.wait(lambda: g.room == 48 and g.control[1], 18500, 7).step(120)
    finally:
        g.observers.remove(observar)
    if not (hitos["origen"][2] == 160 and hitos["retroceso"][2] == 152
            and hitos["LS207"][2] == 152 and hitos["bloqueo"][0] < hitos["puerta"][0]
            and hitos["huida"][0] > hitos["bloqueo"][0] and g.bit(322)
            and g.hero == (240, 52) and not g.b(0x456A+477) >> 4):
        raise AssertionError((etapa, hitos, g.status()))
    print(etapa, hitos)
    return dict(hitos=hitos, cambios=datos, fin=g.frame-inicio)


def persecución(g, base):
    g.restore(base + "noticia")
    for tecla in "21":
        g.key(tecla, after=170)
        g.wait(lambda: g.control[1] and not g.var(3), 11000, 7).step(50)
    inicio = g.frame
    hitos = {}
    carrera = []

    def observar(p):
        a = p.actor(8)
        dato = [p.room, p.hero, (a["x"], a["y"]), p.control[1], bool(p.speech)]
        if not carrera or dato != carrera[-1][1]:
            carrera.append((p.frame-inicio, dato))
        if p.room == 37 and a["x"] < 155:
            if "avance" not in hitos:
                hitos["avance"] = p.frame-inicio
                p.capture("persecucion_arranque")
            if p.hero[0] < 105:
                hitos.setdefault("paso", p.frame-inicio)
            if p.hero == (94, 109) and dato[2] == (99, 112) and p.speech:
                if "umbral" not in hitos:
                    hitos["umbral"] = p.frame-inicio
                    p.capture("persecucion_umbral")
        if p.room == 48 and p.control[1]:
            hitos.setdefault("control", p.frame-inicio)

    g.observers.append(observar)
    try:
        g.key("1", after=360)
        g.wait(lambda: g.room == 48 and g.control[1], 10000, 7).step(110)
    finally:
        g.observers.remove(observar)
    if list(hitos) != ["avance", "paso", "umbral", "control"] or g.hero != (240, 52):
        raise AssertionError((hitos, carrera))
    print("persecución", hitos)
    return dict(hitos=hitos, cambios=carrera)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=Path("build/partidas"))
    parser.add_argument("--orden", default="OCM")
    args = parser.parse_args()
    base = "ruta_" + args.orden + "_meathook_"
    with Partida(files=Path("MONKEY"), out=args.salida) as g:
        datos = {etapa: retirada(g, base, etapa) for etapa in ("prueba", "loro")}
        datos["persecución"] = persecución(g, base)
        g.path("meathook_retirada.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
