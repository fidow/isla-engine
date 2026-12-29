"""Las seis permutaciones de la tripulación desde el mismo estado tras el secuestro."""
from argparse import ArgumentParser
from itertools import permutations
from pathlib import Path
import json

if __package__:
    from .partida_vga import Partida
    from .ruta_vga_tripulacion import jugar
else:
    from partida_vga import Partida
    from ruta_vga_tripulacion import jugar


def medir(g, orden):
    salas = []
    activos = set()
    roles = set()
    marcas = []
    plano = {}
    pares = set()

    def observar(p):
        if not salas or salas[-1][1] != p.room:
            salas.append((p.frame, p.room))
        if p.room in (37, 44, 50, 61, 70):
            guiones = {}
            for ranura, _, tipo, guion, _ in p.slots():
                if tipo == 2 and guion in (49, 60, 61, 118, 200, 201, 202):
                    activos.add((p.room, guion))
                    guiones[guion] = ranura
            if p.room == 50:
                plano.setdefault("entrada", p.frame)
                if 49 in guiones and 200 in guiones:
                    pares.add((guiones[200], guiones[49]))
                    plano.setdefault("ambos", p.frame)
                    plano["último"] = p.frame
            if p.room == 37 and "entrada" in plano:
                plano.setdefault("vuelta", p.frame)
                if p.control[1] and 49 in guiones:
                    plano.setdefault("control", p.frame)

    def marca(nombre):
        actuales = [i for i in (76, 88, 89) if g.bit(i)]
        if nombre.startswith("antes_"):
            roles.add(len(actuales))
        if nombre in ("meathook_noticia", "meathook_plan", "meathook_prueba", "meathook_loro"):
            base = "ruta_" + orden + "_" + nombre
            g.dump(base).snapshot(base)
        marcas.append([nombre, g.frame, g.room, g.hero, actuales, g.bit(447), g.control])

    observar(g)
    g.observers.append(observar)
    try:
        jugar(g, marca, orden)
    finally:
        g.observers.remove(observar)
    if roles != {0, 1, 2} or [r for f, r in salas].count(70) != 1:
        raise AssertionError((orden, roles, salas))
    if (37, 49) not in activos or (70, 118) not in activos or (44, 61) not in activos:
        raise AssertionError((orden, activos))
    if len(pares) != 1 or not plano.get("control") or plano["control"] < plano["vuelta"]:
        raise AssertionError((orden, pares, plano))
    plano["LS200_SC49"] = pares.pop()
    print(orden, plano, flush=True)
    return dict(orden=orden, salas=salas, marcas=marcas, guiones=sorted(activos),
                plano=plano, saldo=g.var(194), inventario=g.inventory, azar=g.rng)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=Path("build/partidas"))
    parser.add_argument("--desde", default="fin_inmersion")
    parser.add_argument("--orden", nargs="+", default=["".join(p) for p in permutations("OCM")])
    args = parser.parse_args()
    with Partida(files=Path("MONKEY"), out=args.salida) as g:
        for orden in args.orden:
            g.restore(args.desde)
            try:
                datos = medir(g, orden.upper())
            except Exception:
                g.dump("error_" + orden)
                raise
            nombre = "ruta_" + orden
            g.dump(nombre).snapshot(nombre)
            g.path(nombre + "_medidas.json").write_text(
                json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")
            print(orden, g.frame, g.hero, datos["saldo"], datos["guiones"], flush=True)


if __name__ == "__main__":
    main()
