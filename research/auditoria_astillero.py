"""R123/R159. Observar cada cuadro del astillero antes, durante y después de SC 56."""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from struct import unpack

from partida_vga import Partida
from ruta_vga_stan import jugar


def medir(g):
    cortes = {}
    escenas = []
    globales = Counter()
    precios = Counter()
    luces = Counter()
    banderines = Counter()
    sala_anterior = None

    def observar(p):
        nonlocal sala_anterior
        sala = p.room
        if sala == 59 and sala_anterior != sala:
            escenas.append(dict(inicio=p.frame, cuadros=0, puerta=[], guiones=Counter(), cambios=[]))
        sala_anterior = sala
        activos = [(i, s, n) for i, s, tipo, n, pc in p.slots() if tipo == 2]
        globales.update(n for i, s, n in activos if n in (10, 13))
        if sala != 59:
            return
        visita = escenas[-1]
        visita["cuadros"] += 1
        visita["guiones"].update(n for i, s, n in activos)
        if not visita["cambios"] or visita["cambios"][-1][1] != activos:
            visita["cambios"].append((p.frame, activos))
        estados = [a >> 4 for a in p.read(0x456a+682, 29)]
        puerta = estados[0]
        if not visita["puerta"] or visita["puerta"][-1][1] != puerta:
            visita["puerta"].append((p.frame, puerta))
        luces[tuple(estados[2:8])] += 1
        banderines[tuple(estados[11:])] += 1
        precios[p.var(208)] += 1

    def marca(nombre):
        if nombre.startswith("stan_") or nombre.startswith("fin_"):
            g.dump("astillero_" + nombre)
        if nombre in ("stan_primera_visita", "stan_vendido"):
            g.snapshot("astillero_" + nombre)
        # 24 bits de clases seguidos del propietario y el estado de cada objeto.
        objetos = {n: [int.from_bytes(g.read(0x228a+3*n, 3), "little"), g.b(0x456a+n)]
                   for n in (411, 683, 800, 859, 860, 861)}
        bolsa = [n for n in unpack("<80H", g.read(0x34C4, 160))
                 if 0 < n < 1000 and g.b(0x456A+n) & 15 == 1]
        if bolsa.count(683) != g.var(277) or bolsa.count(800) > 1:
            raise AssertionError((nombre, bolsa, g.var(277)))
        cortes[nombre] = dict(cuadro=g.frame, sala=g.room, inventario=g.inventory,
                              bolsa=bolsa, objetos=objetos, tarjetas=g.var(277), precio=g.var(202),
                              base=g.var(201), oferta=g.var(204), saldo=g.var(194))
        print(nombre, g.frame, g.room, g.inventory, g.var(201), g.var(204), flush=True)

    g.observers.append(observar)
    try:
        jugar(g, marca)
    finally:
        g.observers.remove(observar)
    if len(escenas) != 3:
        raise AssertionError(escenas)
    for escena in escenas:
        cuentas = escena["guiones"]
        if not cuentas[56] or not cuentas[205] or cuentas[202]:
            raise AssertionError(cuentas)
        print(escena["inicio"], escena["cuadros"], cuentas, escena["puerta"])
    if globales or set(precios) != {0} or set(luces) != {(0,)*6} or len(banderines) < 2:
        raise AssertionError((globales, precios, luces, len(banderines)))
    print("Banderines", len(banderines), "Luces", luces, "Var[208]", precios)
    return dict(cortes=cortes, visitas=escenas, globales=globales, precios=precios,
                luces=list(luces.items()), banderines=list(banderines.items()))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=Path("build/partidas"))
    parser.add_argument("--desde", default="ruta_OCM")
    args = parser.parse_args()
    with Partida(files=Path("MONKEY"), out=args.salida) as g:
        g.restore(args.desde)
        datos = medir(g)
        g.path("astillero_medidas.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
