"""R113. Contrastar las preguntas opcionales de LS 211 tras la primera incursión.

Se comparan el saldo, los indicadores de compra/preguntas, la propiedad de
889, las máscaras de cada menú y las páginas de voz posteriores a elegir.
"""
from argparse import ArgumentParser
import json
from pathlib import Path

from auditoria_comercio_ventas import claves, comparar
from bloques import require, root
from partida_vga import Partida
from ruta_vga_otis import carcel, objeto, sala, salir


def tendero(g):
    sala(g, 34)
    if not g.b(0x456A+446) >> 4:
        g.key("o", after=25).world(671, 107, hold=12, after=500)
    g.world(671, 107, hold=12, after=502)
    sala(g, 30)
    if g.actor(11)["room"] != 30:
        g.click(268, 117, True, after=2390)
    else:
        g.click(60, 174).click(289, 107, after=865)


def repetir_menta(g):
    """Tras la primera dádiva, probar OC 409 y volver a ofrecer una menta."""
    inicial = g.owned()
    require(inicial[-5:] == [892, 890, 891, 889, 409] and g.inventory[-1] == 409,
            ("orden al salir de la conversación", inicial))
    tienda = json.loads((root / "game/dialogues/tienda.json").read_bytes())
    cárcel = json.loads((root / "game/dialogues/carcel.json").read_bytes())
    g.snapshot("temas_primera_menta")
    for tecla, clave in [("u", "refreshing"), ("l", "mintLabel"), (None, "mintLabel")]:
        g.restore("temas_primera_menta")
        if tecla:
            g.key(tecla, after=22)
        g.click(191, 196, tecla is None, after=67)
        require(g.speech.replace("\x0f", "™") == tienda[clave][0] and g.owned() == inicial,
                (tecla, g.status()))
        g.dump("temas_menta_" + (tecla or "derecho"))
    g.restore("temas_primera_menta").click(60, 182)
    objeto(g, 409)
    g.click(54, 91, after=365)
    require(g.speech.split("\xa0\x03") == cárcel["fresh"] and inicial == g.owned(),
            ("segunda menta", g.status()))
    g.dump("temas_segunda_menta")
    g.step(1440).key("2", after=1268)
    require(g.var(32) == 4 and inicial == g.owned(), ("cierre", g.status()))
    g.click(60, 182)
    objeto(g, 889)
    g.click(54, 91, after=2192)
    pastel = [n for n in inicial if n != 889] + [893]
    require(g.owned() == pastel, ("pastel", g.owned(), pastel))
    g.key("o", after=21)
    objeto(g, 893)
    g.step(620)
    require(g.owned() == pastel and g.inventory == pastel[-6:], ("lima", g.status()))
    g.dump("temas_lima")
    g.restore("temas_primera_menta")
    print("Paquete de Otis", inicial, pastel)
    return dict(primera=inicial, segunda=inicial, pastel=pastel)


def temas(g):
    menús, páginas, marcas = {}, [], {}

    def panel(nombre, opciones):
        g.wait(lambda: g.control[1] and not g.var(3) and claves(g) == opciones, 9000, 7)
        g.move(290, 110).step(60)
        sala(g, 30)
        require(claves(g) == opciones, (nombre, claves(g), g.status()))
        g.dump("temas_" + nombre)
        colores = g.a.rgb().convert("RGB").crop((0, 144, 320, 200))
        píxeles = {p+144*320: r << 16 | v << 8 | b
                   for p, (r, v, b) in enumerate(colores.getdata()) if r+v+b}
        estado = [g.var(194), g.bit(312), g.bit(456), g.bit(457), int(g.b(0x456A+889) & 15 == 1)]
        menús[nombre] = (estado, píxeles)

    def elegir(tecla, nombre, opciones):
        inicio = g.frame
        cambios = []
        anterior = ""

        def observar(p):
            nonlocal anterior
            texto = p.speech
            if texto.strip() and texto != anterior:
                páginas.extend(texto.split("\xa0\x03"))
            anterior = texto
            datos = [texto, p.var(194), p.bit(312), p.bit(456), p.bit(457), p.control[1]]
            if not cambios or datos != cambios[-1][1]:
                cambios.append([p.frame-inicio, datos])

        g.observers.append(observar)
        try:
            g.key(tecla, after=120)
            panel(nombre, opciones)
        finally:
            g.observers.remove(observar)
        marcas[nombre] = cambios

    salir(g)
    carcel(g)
    g.click(66, 174).click(54, 91, after=1762).click(265, 93, after=438)
    tendero(g)
    panel("inicial", [2, 4, 5, 7])
    elegir("2", "menta", [2, 5, 7])
    require(g.var(194) == 172 and 409 in g.inventory, ("menta", g.status()))
    g.snapshot("temas_menta")
    elegir("2", "limas", [0, 1, 2, 3])
    g.snapshot("temas_limas")
    for tecla in "1234":
        g.restore("temas_limas")
        elegir(tecla, "respuesta"+tecla, [2, 5])

    # Volver a Otis sin haber preguntado por la lima y pedirle ayuda.
    g.restore("temas_menta").key("3", after=950).click(69, 102, after=584)
    if g.room == 30:
        if not g.b(0x456A+401) >> 4:
            g.click(75, 109, True, after=290)
        g.click(75, 109, after=490)
    carcel(g)
    g.click(60, 182)
    objeto(g, 409)
    g.click(54, 91, after=1628).click(66, 155, after=2320)
    require(g.bit(95) and not g.bit(85), ("Otis", g.status()))
    marcas["bolsa"] = repetir_menta(g)
    g.click(265, 93, after=438)
    tendero(g)
    panel("ayuda", [2, 5, 6, 7])
    elegir("2", "insecticida", [2, 5, 7])
    elegir("2", "segundas_limas", [0, 1, 2, 3])
    # Ya cotejado como «limas» y con la misma máscara.
    require(menús.pop("segundas_limas")[1] == menús["limas"][1], "segundo submenú")
    elegir("2", "ambas", [2, 5])
    g.key("2", after=920).click(290, 110, True, after=1100)
    panel("reabrir", [2, 5])
    return menús, páginas, marcas


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--desde", default="primer_robo")
    args = parser.parse_args()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore(args.desde)
        paneles, páginas, marcas = temas(g)
        medidas = comparar(args.binario.resolve(), paneles, {}, páginas)
        g.path("temas_medidas.json").write_text(json.dumps(dict(
            menús=medidas, páginas=páginas, marcas=marcas), ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
