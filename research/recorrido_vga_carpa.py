"""Inventario y retorno del control al ofrecer el casco en la carpa (LF 51)."""

import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess

from partida_vga import Partida
import ruta_vga_otis as pueblo
from ruta_vga_pueblo import _viajar


OBJETOS = [497, 331, 333, 378, 391, 670]


def exigir(condición, dato):
    if not condición:
        raise AssertionError(dato)


def preparar(g):
    """Desde el primer mapa con carne, cacerola y pescado. Solo teclado y ratón."""
    marcas = []

    def marca(nombre):
        marcas.append(dict(nombre=nombre, cuadro=g.frame, sala=g.room, xy=g.hero,
                           dirección=g.actor(1)["face"], inventario=g.inventory,
                           saldo=g.var(194), mentas=g.bit(420), visitas=g.var(289)))

    def pasar(x, y, destino):
        g.click(x, y)
        g.wait(lambda: g.room == destino, 1800, 7).step(120)
        g.wait(lambda: g.control[1] and not g.actor(1)["moving"], 1100, 7).step(30)

    g.restore("mapa")
    exigir(g.room == 85 and g.inventory == [331, 333, 378], g.status())
    pueblo.pueblo(g)
    pueblo.calle(g)
    g.world(219, 70, True, after=702)
    if g.room == 35:
        g.world(219, 70, after=540)
    pueblo.sala(g, 29)
    g.key("p", after=21).world(237, 111, after=925)
    exigir(391 in g.inventory, g.status())
    marca("pollo")
    g.world(100, 85, True, after=700)
    if g.room == 29:
        g.world(100, 85, after=444)
    pueblo.alta(g)
    pueblo.carcel(g)
    g.click(66, 174).click(54, 91, after=1762)
    exigir(g.bit(420), g.status())
    marca("aliento")
    g.click(265, 93, after=438)
    pueblo.sala(g, 34)
    if g.camera < 480:
        g.click(316, 120, after=500)
    g.world(780, 112, after=500)
    pueblo.muelle(g)
    pueblo.mapa(g)
    pasar(70, 87, 218)
    pasar(144, 40, 215)
    g.key("p", after=25).click(272, 120, after=585)
    exigir(670 in g.inventory, g.status())
    marca("pétalo")
    pasar(308, 72, 218)
    pasar(308, 72, 85)
    exigir(g.hero == (71, 86) and g.actor(1)["face"] == 2, g.status())
    marca("entrada 866")
    # EN 85 arranca LS 202 cuando Var[289] ya era mayor que dos al entrar.
    for _ in range(3):
        if g.var(289) > 3:
            break
        pasar(70, 87, 218)
        pasar(308, 72, 85)
    exigir(g.var(289) > 3, g.status())
    g.click(51, 86)
    g.wait(lambda: g.room == 49, 20000, 14).step(170)
    g.wait(lambda: g.control[1] and not g.var(3), 8000, 7).step(40)
    marca("pedir el préstamo")
    g.key("3" if g.var(270) == 3 else "2", after=126)
    g.wait(lambda: g.room == 85 and g.control == (1, 1), 4800, 7).step(40)
    exigir(g.var(194) == 2, g.status())
    marca("préstamo")
    _viajar(g, 135, 86, 52)
    g.step(485)
    g.click(0, 118, after=870).click(93, 60)
    g.wait(lambda: g.room == 51, 1700).step(120)
    for tecla in "212 ":
        g.wait(lambda: g.control[1], 19600, 9).step(20)
        if tecla != " ":
            g.key(tecla, after=115)
    exigir(g.inventory == OBJETOS, g.status())
    marca("entrega")
    g.dump("entrega").snapshot("entrega")
    return marcas


def texto(g):
    # Cubre el área de las dos líneas de texto. La antorcha queda a la izquierda.
    pixeles = g.a.rgb().load()
    h = 14695981039346656037
    for y in range(48, 82):
        for x in range(32, 320):
            r, v, a = pixeles[x, y]
            rgb = r << 16 | v << 8 | a
            h = ((h ^ (rgb & 0xfcfcfc)) * 1099511628211) & ((1 << 64) - 1)
    return str(h)


def nombre(g, objeto):
    # La fila del original usa tinta magenta. Se compara la forma de los glifos
    # con el nombre que dibuja el motor, sin depender de la columna elegida.
    g.move(130, 180).step(25)
    pixeles = g.a.rgb().load()
    h = 14695981039346656037
    y0 = 152 + 8 * g.inventory.index(objeto)
    for y in range(y0, y0 + 8):
        for x in range(176, 320):
            h = ((h ^ int(any(pixeles[x, y]))) * 1099511628211) & ((1 << 64) - 1)
    return str(h)


def pulsar(g, objeto):
    g.click(189, 158 + 8 * g.inventory.index(objeto), after=25)


def combinar(g, primero, segundo):
    g.key("u", after=20)
    pulsar(g, primero)
    clase = {497: 129, 391: 131}.get(primero, 130)
    exigir([g.var(i) for i in range(107, 111)] == [8, primero, 0, clase], g.status())
    pulsar(g, segundo)
    exigir([g.var(i) for i in range(107, 111)] == [10, 0, 0, 0], g.status())
    return clase


def medir(g):
    usos, descripciones = [], []
    for primero in OBJETOS:
        if primero == 333:
            continue
        for segundo in OBJETOS:
            g.restore("entrega")
            clase = combinar(g, primero, segundo)
            # OC 391 y OC 497 reenvían la orden. La respuesta llega tras otra cesión.
            g.step(30)
            comida = (primero if segundo == 670 else segundo if primero == 670 else 0)
            condimento = comida in (331, 378)
            rechazo = not condimento and primero != segundo
            exigir(g.inventory == (OBJETOS[:-1] if condimento else OBJETOS), g.status())
            exigir(g.var(194) == 2 and g.control[1], (primero, segundo, g.var(194), g.status()))
            exigir(bool(g.speech.strip()) == rechazo, g.status())
            dueño = g.b(0x456a + 670) & 15
            carne = bool(g.b(0x228a + 3 * 331) & 32)
            exigir(dueño == (15 if condimento else 1) and carne == (comida == 331), g.status())
            huella = texto(g) if rechazo else "0"
            efecto = "condimentar" if condimento else "rechazo" if rechazo else "cancelar"
            etiqueta = nombre(g, comida) if condimento else "0"
            usos.append([primero, segundo, clase, efecto, dueño, int(carne), huella, etiqueta])
            if rechazo:
                exigir(g.speech == "Eso no parece funcionar.", g.status())
                anterior = g.speech
                combinar(g, 331, 670)
                exigir(g.speech == anterior and 670 not in g.inventory, (primero, segundo, g.status()))
            elif condimento:
                g.capture(f"condimento_{primero}_{segundo}")

    for objeto in OBJETOS:
        g.restore("entrega")
        g.key("l", after=20)
        pulsar(g, objeto)
        anterior = g.speech
        exigir(anterior.strip() and bool(g.control[1]) == (objeto != 391), g.status())
        páginas = [texto(g)]
        g.capture(f"mirar_{objeto}")
        g.key("u", after=21)
        pulsar(g, 331)
        pulsar(g, 670)
        exigir((670 in g.inventory) == (objeto == 391), g.status())
        exigir(g.speech == anterior, g.status())
        if objeto == 391:
            g.step(35)
            páginas.append(texto(g))
            g.step(245)
            páginas.append(texto(g))
            g.wait(lambda: g.control[1], 500)
        descripciones.append([objeto, páginas])
    return usos, descripciones


def comparar(motor, usos, descripciones):
    salida = subprocess.check_output([motor, "--inventario-carpa"], text=True).splitlines()
    esperado = []
    for a, b, _, _, dueño, carne, h, etiqueta in usos:
        esperado.append(f"USO {a} {b} {int(dueño == 1)} {carne} {h} {etiqueta}")
    for obj, páginas in descripciones:
        for i, h in enumerate(páginas):
            esperado.append(f"MIRAR {obj} {i} {h}")
    exigir(salida == esperado, [(a, b) for a, b in zip(salida, esperado, strict=True) if a != b])
    return len(salida)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inicio", type=Path, help="Carpeta del primer mapa de captura_vga.py --estados")
    parser.add_argument("salida", type=Path)
    parser.add_argument("--motor", type=Path)
    parser.add_argument("--reutilizar", action="store_true", help="Releer carpa.json")
    parser.add_argument("--discos", type=Path, default=Path(__file__).resolve().parents[1] / "MONKEY")
    opt = parser.parse_args()
    informe = opt.salida / "carpa.json"
    if opt.reutilizar:
        datos = json.loads(informe.read_text(encoding="utf-8"))
    else:
        opt.salida.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(opt.inicio / "mapa.estado", opt.salida / "mapa.estado")
        with Partida(files=opt.discos, out=opt.salida) as g:
            marcas = preparar(g)
            usos, descripciones = medir(g)
        datos = dict(marcas=marcas, usos=usos, descripciones=descripciones)
        informe.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(Counter(fila[3] for fila in datos["usos"]))
    if opt.motor:
        datos["pruebas_nativas"] = comparar(opt.motor, datos["usos"], datos["descripciones"])
        informe.write_text(json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(datos["pruebas_nativas"], "comprobaciones nativas")


if __name__ == "__main__":
    main()
