"""Menús completos de Stan y Meathook y áreas de clic en la copia VGA.

Los puntos de partida se generan con auditoria_tripulacion y auditoria_astillero.
El binario auditoria_comercio_menus reproduce los mismos menús del motor.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

from PIL import Image

from bloques import require, root
from partida_vga import Partida


def prefijo(orden, nombre):
    return ("ruta_" + orden + "_" if nombre.startswith("meathook") else "astillero_") + nombre


def medir(g, binario, orden):
    prueba = subprocess.run([binario], capture_output=True, text=True)
    require(not prueba.returncode, (binario, prueba.returncode, prueba.stderr))
    medidas = {}
    for línea in prueba.stdout.splitlines():
        nombre, *valores = línea.split()
        archivo = prefijo(orden, nombre)
        # La punta vertical del cursor de Stan entra desde (204,142)
        # hasta (204,149). Su color cambia sin alterar la frase.
        x, y = json.loads(g.path(archivo + ".json").read_bytes())["mouse"]

        def visible(p):
            return abs(p % 320 - x) > 9 or abs(p // 320 - y) > 9

        valores = iter(map(int, valores))
        motor = {p: color for p, color in zip(valores, valores, strict=True) if visible(p)}
        with Image.open(g.path(archivo + ".png")) as imagen:
            require(imagen.size == (320, 200), imagen.size)
            panel = imagen.convert("RGB").crop((0, 144, 320, 200))
            original = {p: r << 16 | v << 8 | b
                        for p, (r, v, b) in enumerate(panel.getdata(), 144*320)
                        if visible(p) and r+v+b}
        require(original.keys() == motor.keys() and original,
                (nombre, len(original), len(motor), sorted(original.keys() ^ motor.keys())[:10]))
        require(all((color ^ motor[p]) & 0xFCFCFC == 0 for p, color in original.items()),
                (nombre, set(original.values()), set(motor.values())))
        medidas[nombre] = dict(tinta=len(original), original=sorted(set(original.values())),
                               motor=sorted(set(motor.values())))
        print(nombre, medidas[nombre])
    require(len(medidas) == 7, medidas)
    return medidas


def elegir(g, orden, nombre, punto, final):
    g.restore(prefijo(orden, nombre))
    opciones = [i for i in range(10) if g.bit(384+i)]
    g.click(314, 146, after=130)
    require(g.control[1] and not g.speech and opciones == [i for i in range(10) if g.bit(384+i)],
            ("clic fuera de las letras", g.status()))
    g.click(*punto, after=180)
    g.wait(lambda: g.control[1] and not g.var(3), 12000, 7).step(75)
    g.move(30, 70).step(52)
    # Comparar el menú de destino con el obtenido por teclado en la misma visita.
    with Image.open(g.path(prefijo(orden, final) + ".png")) as imagen:
        caja = (0, 144, 320, 200)
        teclado = imagen.convert("RGB").crop(caja)
        ratón = g.a.rgb().convert("RGB").crop(caja)
        tinta = (0, 170, 0)
        a = {i for i, color in enumerate(teclado.getdata()) if color == tinta}
        b = {i for i, color in enumerate(ratón.getdata()) if color == tinta}
        require(a and a == b, (nombre, final, len(a), len(b), g.status()))
        print("Teclado y ratón", final, len(a))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--orden", default="OCM")
    args = parser.parse_args()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        medidas = medir(g, args.binario.resolve(), args.orden)
        elegir(g, args.orden, "stan_primera_visita", (65, 164), "stan_medio_de_pago")
        elegir(g, args.orden, "meathook_noticia", (5, 146), "meathook_plan")
        g.path("comercio_menús.json").write_text(
            json.dumps(medidas, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
