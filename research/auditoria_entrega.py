"""R37. Entrar en la carpa con el selector de Dar heredado del patio (EX 36)."""
from argparse import ArgumentParser
import json
from pathlib import Path

from bloques import require, root
from partida_vga import Partida
from ruta_vga_otis import alta, calle, mapa, muelle, patio, sala
from ruta_vga_pueblo import _viajar


def acercarse(g):
    sala(g, 33)
    calle(g)
    alta(g)
    patio(g)
    sala(g, 36)
    antes = g.var(116)
    g.click(306, 113, after=550)
    sala(g, 34)
    require(g.var(116) == 10, ("EX 36", g.status()))
    print("Selector en el patio y al salir", antes, g.var(116))
    for _ in range(7):
        if g.camera >= 460 or g.room != 34:
            break
        g.click(312, 132, after=540)
    g.world(773, 114, after=607)
    muelle(g)
    mapa(g)
    g.wait(lambda: g.control == (1, 1) and not g.actor(1)["moving"], 1700, 7).step(420)
    _viajar(g, 135, 86, 52)
    g.step(500)
    g.click(0, 118, after=870)
    g.click(93, 60)
    g.wait(lambda: g.room == 51, 1700).step(120)
    for tecla in "212 ":
        g.wait(lambda: g.control[1], 19600, 9).step(20)
        if tecla != " ":
            g.key(tecla, after=115)
    require(g.var(116) == 10 and g.var(32) == 200 and g.control[1], ("carpa", g.status()))
    g.dump("entrega_carpa").snapshot("entrega_carpa")


def probar(g, actor, objeto):
    g.restore("entrega_carpa")
    fila = g.inventory.index(objeto)
    g.key("g", after=25).click(189, 156+8*fila, after=29)
    require(g.var(108) == objeto and g.var(107) == 3, ("Dar", g.status()))
    receptor = g.actor(actor)
    distancia = abs(g.hero[0] - receptor["x"])
    anchos = [g.w(0x4fe2+2*k) for k in (1, actor)]
    clase = g.b(0x228a+3*actor) & 16
    require(anchos == [24, 24] and distancia == {3: 31, 4: 40}[actor]
            and distancia <= anchos[0] + anchos[1]//2 + 4 and clase
            and g.var(116) == 10 and g.var(32) == 200 and receptor["room"] == 51,
            ("alcance y selector", actor, distancia, anchos, clase, g.status()))
    inicio = g.frame
    cambios = []
    activos = set()

    def observar(p):
        guiones = [n for i, estado, tipo, n, pc in p.slots() if tipo == 2]
        activos.update(guiones)
        dato = [p.room, p.var(116), p.var(32), p.control[1], guiones, p.bit(103),
                p.b(0x456a+333) & 15]
        if not cambios or cambios[-1][1] != dato:
            cambios.append((p.frame-inicio, dato))

    g.observers.append(observar)
    try:
        g.click(receptor["x"]-g.camera, 105, after=66)
        nombre = f"dar_{objeto}_a_{actor}"
        g.dump(nombre)
        if objeto == 333:
            g.step(300)
            g.wait(lambda: g.control[1] and not g.var(3), 18300, 6).step(30)
            require(g.bit(103) and 333 not in g.inventory and 203 in activos, (nombre, g.status()))
        else:
            require("casco" in g.speech and not g.bit(103), (nombre, g.status()))
            g.step(500)
            require(333 in g.inventory and objeto in g.inventory, (nombre, g.inventory))
    finally:
        g.observers.remove(observar)
    require(200 in activos and not activos & {10, 13}, ("despacho", nombre, activos))
    print(nombre, distancia, sorted(activos), g.inventory)
    return dict(objeto=objeto, actor=actor, distancia=distancia, anchos=anchos,
                cambios=cambios, guiones=sorted(activos), inventario=g.inventory)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--desde", default="volver")
    args = parser.parse_args()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore(args.desde)
        acercarse(g)
        muestras = [probar(g, actor, objeto) for objeto in (331, 333) for actor in (3, 4)]
        g.path("entrega_medidas.json").write_text(
            json.dumps(muestras, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
