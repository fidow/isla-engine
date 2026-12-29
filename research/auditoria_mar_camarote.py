"""LF 7. LS 200 desde la llegada al camarote y órdenes durante la marcha."""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from partida_vga import Partida


def local(g):
    return next((s[4] for s in g.slots() if s[2] == 2 and s[3] == 200), -1)


def capturar(g):
    g.restore("arenga")
    g.wait(lambda: g.room == 7 and local(g) == 1, 18000)
    g.snapshot("mar_entrada_lf7")
    todas = {}
    for modo in ("natural", "tecla", "andar", "andar_hablando", "abrir", "salir", "escape"):
        g.restore("mar_entrada_lf7")
        ciclos = {}

        def observar(g):
            a = g.actor(1)
            fila = (g.room, a["x"], a["y"], a["face"], int(bool(g.speech)),
                    int(g.var(107) == 9), (g.b(0x456A + 89) >> 4) & 1,
                    a["pose"], local(g), g.var(108), g.control[1], g.w(0x5978))
            ciclos.setdefault(g.var(11), Counter())[fila] += 1

        def hasta(ciclo):
            g.wait(lambda: len(ciclos) > ciclo, 750)

        observar(g)
        g.observers.append(observar)
        try:
            if modo == "tecla":
                hasta(5)
                g.key("l", after=1)
            if modo == "abrir":
                hasta(5)
                g.key("o", after=1)
                hasta(8)
                g.click(118, 104)
            if modo == "salir":
                hasta(8)
                g.click(14, 130)
            if modo in ("andar", "andar_hablando"):
                hasta(8 if modo == "andar" else 23)
                g.click(205, 115)
            if modo == "escape":
                hasta(8)
                g.key(27)
                hasta(23)
                g.key(27)
            hasta(51)
        finally:
            g.observers.remove(observar)
        todas[modo] = [[reloj, c.most_common()] for reloj, c in ciclos.items()]
    return todas


def final(grupo):
    # Durante la carga de LF 19, la sala ya cambió y el actor aún está en
    # la rampa de LF 7. El objeto de la orden vuelve a cero al finalizar.
    cubierta = [m for m, _ in grupo if m[0] == 19 and m[9] == 0]
    m = cubierta[0] if cubierta else grupo[0][0]
    return [*m[:7], m[10]]


def comparar(captura, exe):
    salida = subprocess.check_output([exe.resolve(), "--entrada-camarote"], text=True)
    diferencias = []
    vistos = set()
    for linea in salida.splitlines():
        modo, ciclo, *campos = linea.split()
        i = int(ciclo)
        if (modo, i) in vistos:
            raise AssertionError(("Repetida", modo, i))
        vistos.add((modo, i))
        vga = final(captura[modo][i][1])
        isla = list(map(int, campos))
        if vga != isla:
            diferencias.append([modo, i, vga, isla])
    if vistos != {(nombre, n) for nombre in captura for n in range(50)}:
        raise AssertionError("Faltan ciclos del camarote")
    return dict(muestras=len(vistos), diferencias=diferencias)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", required=True, type=Path)
    parser.add_argument("--exe", required=True, type=Path, help="Ejecutable de prueba_sopa")
    parser.add_argument("--releer", action="store_true", help="Reutilizar la captura privada")
    args = parser.parse_args()
    carpeta = args.salida.resolve()
    entrada = carpeta / "mar_camarote_fuente.json"
    if args.releer:
        captura = json.loads(entrada.read_text(encoding="utf-8"))
    else:
        with Partida(out=carpeta, files=Path(__file__).resolve().parents[1] / "MONKEY") as g:
            captura = capturar(g)
        entrada.write_text(json.dumps(captura), encoding="utf-8")
    informe = comparar(captura, args.exe)
    (carpeta / "mar_camarote.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
    if informe["diferencias"]:
        raise AssertionError(informe["diferencias"][:3])
    print("LF 7", informe["muestras"], "muestras iguales", flush=True)


if __name__ == "__main__":
    main()
