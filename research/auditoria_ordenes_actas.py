"""R39. Usar 333 y 497 con las dos monedas de la calle baja antes del circo.

Desde la marca volver de partida_completa_vga. Se juega con teclado y ratón,
sin editar el estado. Se toma otra rama tras cobrar las actas para observar
el cambio de verbo dentro del reenvío. El reloj de vídeo no es el del guion.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

from bloques import require, root
from partida_vga import Partida
from ruta_vga_otis import calle


PARES = [(333, 497), (333, 497), (497, 333), (497, 333)]


def actas(g):
    require(g.room == 33 and g.inventory == [331, 333, 378] and not g.var(194),
            ("volver tras el bar", g.status()))
    calle(g)
    g.wait(lambda: g.control[1], 2300, 7).click(5, 130, after=495).click(10, 125, after=590)
    g.key("t", after=20).world(38, 106, after=725)
    require(any(n == 216 for _, _, t, n, _ in g.slots() if t == 2), ("LS 216", g.status()))
    for tecla in "334":
        g.key(tecla, after=145)
        g.wait(lambda: g.control[1] and not g.var(3), 10500, 7).step(110)
    require(g.room == 35 and g.inventory == [497, 331, 333, 378, 472] and g.var(194) == 2,
            ("actas y dos doblones", g.status()))
    g.dump("ordenes_actas").snapshot("ordenes_actas")


def orden(g, par, mirar):
    filas = [157 + 8*g.inventory.index(n) for n in par]
    g.key("u", after=21).click(195, filas[0], after=30)
    require((g.var(107), g.var(108)) == (8, par[0]), ("primer objeto", g.status()))
    inicio = g.frame
    cambios = []
    vistos = set()

    def observar(p):
        vistos.update(n for _, _, t, n, _ in p.slots() if t == 2)
        dato = (p.var(102), p.var(103), p.var(104), p.var(107), p.speech)
        if not cambios or dato != cambios[-1][1]:
            cambios.append((p.frame-inicio, dato))

    g.observers.append(observar)
    try:
        g.click(195, filas[1], after=0)
        if mirar:
            g.wait(lambda: g.var(102) in (1, 2) and g.var(107) == 10
                   and {g.var(103), g.var(104)} == set(par), 100)
            g.key("l", hold=5, after=0)
        g.step(350)
    finally:
        g.observers.remove(observar)

    # La interrupción de vídeo puede separar las escrituras de SC 2. Agrupar
    # estados persistentes aunque SC 4 cambie el verbo durante la misma orden.
    filas, hubo_mirar = [], False
    for (f, (v, a, b, verbo, texto)), (siguiente, _) in zip(cambios, cambios[1:]):
        if verbo not in (9, 10) or {a, b} != set(par) or siguiente-f < 2:
            continue
        if texto:
            require(texto == "Eso no parece funcionar.", ("rechazo", texto))
        elif verbo == 9:
            hubo_mirar = True
        fila = (v, a, b, int(bool(texto)))
        if not filas or filas[-1] != fila:
            filas.append(fila)
    require(hubo_mirar == mirar and filas and filas[-1][-1] and 13 not in vistos,
            ("interrupción y cola", par, mirar, cambios, vistos))
    require(g.var(107) == 10 and not g.var(102) and not g.speech and g.control == (1, 1)
            and g.inventory == [497, 331, 333, 378, 472] and g.var(194) == 2,
            ("final de la orden", par, g.status()))
    return dict(par=par, mirar=mirar, filas=filas, cambios=cambios, guiones=sorted(vistos))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    opciones = parser.parse_args()
    entrada = "".join(f"{a} {b}\n" for a, b in PARES)
    líneas = subprocess.check_output([opciones.binario.resolve(), "--continuo"], input=entrada, text=True)
    pasos = [tuple(map(int, línea.split())) for línea in líneas.splitlines()]
    require([p[0] for p in pasos if p[-1]] == [12, 9, 9, 12], ("motor", pasos))
    with Partida(files=root / "MONKEY", out=opciones.salida) as g:
        g.restore("volver")
        actas(g)
        informe = dict(motor=pasos)
        for mirar in (False, True):
            g.restore("ordenes_actas")
            casos = [orden(g, par, mirar) for par in PARES]
            copia = [fila for caso in casos for fila in caso["filas"]]
            require(copia == [p[1:] for p in pasos], ("orden", mirar, copia, pasos))
            informe["mirar" if mirar else "normal"] = casos
            print("Mirar", mirar, len(copia), "despachos con 333 y 497, saldo", g.var(194))
        g.path("ordenes_actas_medidas.json").write_text(
            json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
