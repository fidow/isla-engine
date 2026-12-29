"""Órdenes sobre OC 449 y OC 91 desde partidas de la copia VGA completa.

Requiere --estados de partida_completa_vga. Cada fila restaura la misma
posición visible del inventario y pulsa botones o teclas. La observación
registra sala, verbo, objeto seleccionado y texto, sin inyectar memoria.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from partida_vga import Partida
from ruta_vga_mar import _comprobar, _libre, _mochila, _tiene


TECLAS = "ocsywptgulnf"
SALAS = {7: "receta", 19: "cubierta_receta", 14: "antes_sopa", 48: "antes_meathook"}


def abrir_sala(g, sala):
    g.restore(SALAS[sala])
    if sala == 7:
        g.click(160, 100, after=210)
        _libre(g, sala)
    elif sala == 48:
        g.click(219, 21, after=1650)
    _comprobar(g, g.room == sala and g.var(32) == 4, "inicio")


def estado(g):
    if g.actor(1)["suit"] == 68:
        g.wait(lambda: g.room == 63 and g.var(32) == 63, 1800, 3)
    _comprobar(g, g.var(32) == (63 if g.room in (63, 84) else 4), "guion")
    texto = g.speech.split("\x03", 1)[0].strip()
    return [g.room, g.var(107), g.var(108), texto]


def entrada(g, fila, modo):
    if modo == "tecla":
        g.key(str(fila + 1), after=67)
    else:
        g.click(181, 156 + fila * 8, right=modo == "derecho", after=67)


def capturar(g):
    filas = {}
    for sala in SALAS:
        for objeto in ((449,) if sala == 48 else (449, 91)):
            abrir_sala(g, sala)
            _mochila(g, "w", objeto)
            indice = g.inventory.index(objeto)
            g.snapshot("mar_documento")
            for modo in ("tecla", "izquierdo", "derecho"):
                for tecla in TECLAS:
                    g.restore("mar_documento")
                    g.key(tecla, after=18)
                    entrada(g, indice, modo)
                    filas[f"{sala} {objeto} {modo} {tecla}"] = estado(g)
            for caso in ("mismo", "distinto", "fondo"):
                g.restore("mar_documento")
                _mochila(g, "g", objeto)
                _comprobar(g, g.var(108) == objeto, "dar")
                if caso == "fondo":
                    g.click(25, 105, after=100)
                else:
                    n = indice if caso == "mismo" else (indice + 1) % len(g.inventory)
                    entrada(g, n, "tecla")
                filas[f"{sala} {objeto} dar {caso}"] = estado(g)
    return filas


def comparar(filas, exe):
    salida = subprocess.check_output([exe.resolve(), "--documentos"], text=True)
    diferencias = []
    vistos = set()
    for linea in salida.splitlines():
        datos = linea.split()
        llave = " ".join(datos[:4])
        if llave in vistos:
            raise AssertionError(("Repetida", llave))
        vistos.add(llave)
        isla = [*map(int, datos[4:7]), "".join(chr(int(c)) for c in datos[7:])]
        vga = filas[llave]
        if vga != isla:
            diferencias.append([llave, vga, isla])
    if vistos != filas.keys():
        raise AssertionError(("Faltan entradas", filas.keys() - vistos))
    return dict(muestras=len(vistos), diferencias=diferencias)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", required=True, type=Path)
    parser.add_argument("--exe", type=Path, help="Ejecutable de prueba_sopa")
    parser.add_argument("--releer", action="store_true", help="Reutilizar la captura privada")
    args = parser.parse_args()
    carpeta = args.salida.resolve()
    entrada = carpeta / "mar_documentos_fuente.json"
    if args.releer:
        filas = json.loads(entrada.read_text(encoding="utf-8"))
    else:
        with Partida(out=carpeta, files=Path(__file__).resolve().parents[1] / "MONKEY") as g:
            filas = capturar(g)
        entrada.write_text(json.dumps(filas, ensure_ascii=False, indent=2), encoding="utf-8")
    print("Órdenes por sala", dict(Counter(v[0] for v in filas.values())), flush=True)
    if args.exe:
        informe = comparar(filas, args.exe)
        (carpeta / "mar_documentos.json").write_text(json.dumps(informe, indent=2), encoding="utf-8")
        if informe["diferencias"]:
            raise AssertionError(informe["diferencias"][:3])
        print("Mapa y receta", informe["muestras"], "muestras iguales", flush=True)


if __name__ == "__main__":
    main()
