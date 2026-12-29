"""R39. Mantener Q/A y enviar cuatro órdenes de Usar sin reiniciar el historial."""
from argparse import ArgumentParser
import json
from pathlib import Path
from struct import unpack
import subprocess

from bloques import require, root
from partida_vga import Partida


def desplazar(g, tecla, bolsa):
    inicio = g.frame
    muestras = []
    páginas = [bolsa[i:i+6] for i in range(len(bolsa)-5)]
    esperado = list(range(len(páginas)))
    if tecla == "q":
        esperado.reverse()

    def observar(p):
        página = p.inventory
        # SC 9 reescribe las filas sucesivamente y puede quedar a medias
        # durante la interrupción. Solo contar ventanas completas de la bolsa.
        if página in páginas:
            índice = páginas.index(página)
            if not muestras or muestras[-1][1] != índice:
                muestras.append([p.frame-inicio, índice])

    observar(g)
    g.observers.append(observar)
    try:
        g.key(tecla, hold=350, after=120)
    finally:
        g.observers.remove(observar)
    require([i for f, i in muestras] == esperado, ("filas", tecla, muestras, esperado))
    print(tecla, muestras)
    return muestras


def usar(g, primero, segundo):
    y = [157+8*g.inventory.index(n) for n in (primero, segundo)]
    g.key("u", after=21).click(195, y[0], after=30)
    require(g.var(107) == 8 and g.var(108) == primero, ("selección", g.status()))
    inicio = g.frame
    cambios = []

    def observar(p):
        datos = (p.var(102), p.var(103), p.var(104), p.var(107), p.speech)
        if not cambios or datos != cambios[-1][1]:
            cambios.append((p.frame-inicio, datos))

    g.observers.append(observar)
    try:
        g.click(195, y[1], after=130)
        g.dump(f"uso_{primero}_{segundo}_{inicio}")
        g.step(220)
    finally:
        g.observers.remove(observar)
    ruta = []
    for (f, (v, a, b, verbo, texto)), (siguiente, _) in zip(cambios, cambios[1:]):
        if verbo != 10 or {a, b} != {primero, segundo} or siguiente-f < 2:
            continue
        if texto:
            require(texto == "Eso no parece funcionar.", ("rechazo", texto))
        ruta.append((f, v, a, b, int(bool(texto))))
    require(ruta and ruta[-1][-1] and g.var(107) == 10 and g.var(102) == 0
            and not g.speech and g.control == (1, 1), ("fin", cambios, g.status()))
    print(primero, segundo, ruta)
    return ruta


def medir(g, programa):
    bolsa = [n for n in unpack("<80H", g.read(0x34C4, 160))
             if 0 < n < 1000 and g.b(0x456A+n) & 15 == 1]
    require(g.room == 59 and bolsa.count(683) == 2 and bolsa[-6:] == g.inventory,
            ("venta", bolsa, g.status()))
    pares = [(497, 410), (497, 410), (410, 497), (410, 497)]
    observados = set()

    def registrar(p):
        observados.update(n for i, estado, tipo, n, pc in p.slots() if tipo == 2)

    g.observers.append(registrar)
    try:
        páginas = [desplazar(g, t, bolsa) for t in "qaq"]
        traza = [usar(g, *par) for par in pares]
    finally:
        g.observers.remove(registrar)
    require(13 not in observados, ("SC 13", observados))
    require(g.inventory == bolsa[:6], ("objetos alterados", g.inventory, bolsa))
    entrada = "".join(f"{a} {b}\n" for a, b in pares)
    líneas = subprocess.check_output([programa, "--continuo"], input=entrada, text=True)
    pasos = [tuple(map(int, línea.split())) for línea in líneas.splitlines()]
    copia = [dato[1:] for ruta in traza for dato in ruta]
    require(copia == [v[1:] for v in pasos], ("orden", copia, pasos))
    print("Despachos", len(copia), "rechazos en pasos", [p[0] for p in pasos if p[-1]])
    return dict(bolsa=bolsa, páginas=páginas, usos=traza, guiones=sorted(observados), motor=pasos)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--desde", default="astillero_stan_vendido")
    args = parser.parse_args()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore(args.desde)
        datos = medir(g, args.binario.resolve())
        g.path("ordenes_comercio.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
