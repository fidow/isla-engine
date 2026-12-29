"""R141. Contrastar las tres salidas de espaldas en vídeo de la partida.

Requiere ventas_espada.estado de auditoria_comercio_ventas y el programa
contraste_comercio_seguimiento. Se cotejan todos los píxeles de un rectángulo
que engloba las cuatro posturas del tendero sobre la vegetación de cada salida.
"""
from argparse import ArgumentParser
import itertools
import json
from pathlib import Path
import subprocess

from PIL import Image

from auditoria_avisos import cambio, DAC
from auditoria_seguimiento import seguir
from bloques import require, root
from partida_vga import Partida


POSICIONES = {218: (154, 74), 215: (257, 78), 217: (154, 74)}


def capas(programa):
    with Image.open(next((root / "src/salas").glob("*/LE/LF_0058/RO/BM.png"))) as fondo:
        paleta = fondo.getpalette()
    datos = {sala: [] for sala in POSICIONES}
    for línea in subprocess.check_output([programa], text=True).splitlines():
        sala, _, *resto = map(int, línea.split())
        if sala not in datos or not resto:
            continue
        paso, *píxeles = resto
        valores = iter(píxeles)
        capa = {p: bytes(paleta[3*v:3*v+3]).translate(DAC) for p, v in zip(valores, valores, strict=True)}
        if paso % 3 == 1:
            datos[sala].append(capa)
        require(capa and 1 <= paso <= 12 and datos[sala][-1] == capa, ("capa", sala, paso))
    require(all(len(c) == 4 for c in datos.values()), "cuatro posturas por salida")
    return datos


def medir(g):
    muestras = {}

    def observar(p):
        s = p.room
        if s not in POSICIONES:
            return
        x, y = POSICIONES[s]
        if s not in muestras:
            a = p.actor(11)
            if (a["room"], a["pose"], a["x"], a["y"]) != (s, 6, x, y):
                return
            muestras[s] = []
        if len(muestras[s]) < 48:
            # El rectángulo mínimo de las cuatro poses mide 35 x 43.
            # En 217 hay luciérnagas animadas a su izquierda, en X 135–136.
            imagen = p.a.rgb().convert("RGB").crop((x-17, y-43, x+18, y))
            muestras[s].append((p.frame, imagen.tobytes().translate(DAC)))

    g.observers.append(observar)
    try:
        seguir(g)
    finally:
        g.observers.remove(observar)
    require(set(muestras) == set(POSICIONES), ("salidas observadas", muestras.keys()))
    return muestras


def comparar(s, muestras, poses):
    x, y = POSICIONES[s]
    # Tras desaparecer el actor, el mismo encuadre proporciona el fondo real.
    fondo = muestras[-1][1]
    require(len(muestras) == 48 and all(rgb == fondo for _, rgb in muestras[-6:]), ("fondo", s))
    esperado = []
    for pose in poses:
        imagen = bytearray(fondo)
        for pos, valor in pose.items():
            i, j = pos%320 - (x-17), pos//320 - (y-43)
            require(0 <= i < 35 and 0 <= j < 43, ("fuera del recorte", i, j))
            k = 3*(j*35+i)
            imagen[k:k+3] = valor
        esperado.append(bytes(imagen))
    esperado.append(fondo)
    require(len(set(esperado)) == 5, ("cuatro poses y fondo", s))
    estados = [esperado.index(rgb) if rgb in esperado else None for _, rgb in muestras]
    inicio = estados.index(0)
    require(inicio < 7, ("inicio", s, estados))
    secuencia = [v for v, _ in itertools.groupby(i for i in estados[inicio:] if i is not None)]
    require(secuencia == list(range(5)), ("secuencia", s, secuencia))
    fases = [estados.index(i) for i in range(5)]
    duraciones = [b-a for a, b in zip(fases, fases[1:])]
    require(all(5 <= n <= 9 for n in duraciones), ("cadencia", s, duraciones))
    parciales = []
    for i in range(inicio, len(estados)):
        if estados[i] is not None:
            continue
        require(estados[i-1] is not None and estados[i+1] is not None, ("vecinos", s, i))
        parciales.append([i, cambio(muestras[i-1][1], muestras[i][1], muestras[i+1][1])])
    print("Salida", s, "inicios", fases, "cuadros por postura", duraciones, "parciales", parciales)
    return dict(inicio=muestras[0][0], fases=fases, duración=duraciones, parciales=parciales,
                tinta=sum(map(len, poses)), cuadros=estados)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    opciones = parser.parse_args()
    motor = capas(opciones.binario.resolve())
    with Partida(files=root / "MONKEY", out=opciones.salida) as g:
        g.restore("ventas_espada")
        trazas = medir(g)
        informe = {s: comparar(s, trazas[s], motor[s]) for s in POSICIONES}
        g.path("salidas_bosque.json").write_text(
            json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
