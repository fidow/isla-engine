"""R37 y R39. Dos destinos de Dar sobre Herman, con y sin clase 133.

El oeste parte de la ruta Herman al recoger los tres plátanos. La costa
norte usa la ruta de tripulación con 321 y sin la visita de playa previa.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
from shutil import copyfile

from bloques import root, require
from partida_vga import Partida
from ruta_vga_isla import Isla


def presente(g, sc):
    return any(s[3] == sc and s[2] == 2 for s in g.slots())


def receptor(g):
    return bool(g.b(0x228A+3*7) & 16)


def entrar(g, i, norte):
    if norte:
        for _ in range(5):
            if g.camera+319 >= 550:
                break
            i.paso(307, 136, 25)
        i.paso(550, 90, 6, mundo=True)
        i.paso(266, 157, 132)
        g.click(278, 115, after=95)
    else:
        i.paso(145, 116, 2, tecla="u", mundo=True)
        i.paso(3, 83, 3)
        i.paso(106, 174, 130)
        g.click(289, 118, True, after=95)
    g.wait(lambda: presente(g, 92) and g.var(32) == 14 and g.control[1] and not g.var(3)
           and not g.var(193) and 50 <= g.var(229) <= 58, 9500, 3).step(40)
    require(g.var(116) == 93 and receptor(g), ("llegada", g.status()))
    g.key(chr(g.var(229)-1), after=18)
    g.wait(lambda: g.control == (1, 1) and g.var(32) == 4 and presente(g, 95 if norte else 94),
           6000, 1)
    require(receptor(g) == norte, ("clase 133", norte, g.status()))
    g.dump("herman_norte" if norte else "herman_oeste")


def señalar(g, objeto, x, y):
    require(objeto in g.inventory, ("inventario", objeto, g.status()))
    g.key("g", after=7).key(str(g.inventory.index(objeto)+1), after=10)
    g.move(x, y).step(12)
    require(g.var(107) == 3 and g.var(108) == objeto, ("Dar", objeto, g.status()))


def oeste(g, i):
    entrar(g, i, False)
    inicio = g.frame
    bolsa = g.owned()
    señalar(g, 273, 243, 99)
    require(not g.var(109) and g.actor(7)["room"] == 130, ("retirada", g.status()))
    g.dump("herman_retirada")
    g.click(243, 99, after=14)
    g.wait(lambda: g.actor(7)["room"] == 0, 1100, 1)
    retirada = g.frame-inicio
    g.step(60)
    require(g.hero == (273, 120) and g.var(107) == 3 and g.var(108) == 273 and not g.var(109)
            and bolsa == g.owned(), ("selección 273", g.status()))
    g.key("w", after=25)
    señalar(g, 274, 195, 120)
    g.click(195, 120, after=204)
    require(g.hero == (273, 120) and g.var(107) == 3 and g.var(108) == 274 and not g.var(109)
            and bolsa == g.owned(), ("selección 274", g.status()))
    g.dump("herman_ausente")
    return dict(pies=g.hero, retirada=retirada, objetos=[273, 274])


def norte(g, i):
    entrar(g, i, True)
    g.snapshot("herman_pausa")
    resultados = []
    diálogo = json.loads((root / "game/dialogues/playa.json").read_bytes())["villageExchange"]
    for destino in (None, (214, 117), (296, 139)):
        g.restore("herman_pausa")
        if destino:
            g.click(*destino, after=206)
        antes = g.hero
        bolsa = g.owned()
        inicio = g.frame
        cambios = []
        textos = []
        marcha = []
        def observar(p):
            guiones = [sc for sc in (2, 10, 93, 94, 95) if presente(p, sc)]
            datos = [p.hero, p.b(0x456A+321) & 15, p.b(0x456A+277) & 15,
                     receptor(p), p.actor(1)["pose"], guiones, p.speech]
            if not cambios or datos != cambios[-1][1]:
                if p.speech.strip() and (not cambios or p.speech != cambios[-1][1][-1]):
                    textos.extend(p.speech.split("\xa0\x03"))
                cambios.append([p.frame-inicio, datos])
            if not marcha or p.hero != marcha[-1]:
                marcha.append(p.hero)
        g.observers.append(observar)
        try:
            señalar(g, 321, 248, 100)
            require(g.var(109) == 7, ("destino", g.status()))
            g.click(248, 100, after=17)
            g.wait(lambda: (g.b(0x456A+321) & 15) == 0 and bool(g.speech.strip()), 1600)
            g.dump(f"herman_gracias_{antes[0]}")
            g.wait(lambda: (g.b(0x456A+277) & 15) == 1, 1700)
            g.wait(lambda: g.actor(7)["room"] == 0 and g.control == (1, 1), 2000)
        finally:
            g.observers.remove(observar)
        require(g.hero == (212 if antes[0] < 248 else 284, 115), ("aproximación", marcha))
        require(textos == diálogo, ("páginas SC 93", textos))
        require(not any(10 in d[5] for _, d in cambios) and any(93 in d[5] for _, d in cambios),
                ("guiones", cambios))
        require(any(uno == 0 and dos == 14 for _, (_, uno, dos, *_) in cambios),
                ("propietarios", cambios))
        require(g.owned() == bolsa[:bolsa.index(292)] + [277] + bolsa[bolsa.index(292):-1],
                ("llave reservada", bolsa, g.owned()))
        resultados.append(dict(inicio=antes, marcha=marcha, bolsa=g.owned(), traza=cambios))
        print("Norte", antes, marcha, len(textos), "páginas")
    return resultados


def otras_ofertas(g, i):
    líneas = json.loads((root / "game/dialogues/playa.json").read_bytes())
    datos = {}
    for objeto, clave in ((312, "neck017A"), (409, "hermanMints"),
                          (497, "hermanGiftMoney"), (846, "hermanGiftOther")):
        g.restore("herman_pausa")
        antes = g.owned()
        i.objeto(objeto, "g")
        páginas, secuencia = [], []
        anterior = ""
        inicio = g.frame
        def observar(p):
            nonlocal anterior
            voz = p.speech
            if voz.strip() and anterior != voz:
                páginas.extend(voz.split("\xa0\x03"))
            anterior = voz
            cambio = [p.hero, p.b(0x456A+objeto) & 15, voz,
                      [[s[2], s[3]] for s in p.slots() if s[3] in (2, 10, 93, 94, 95, objeto)]]
            if not secuencia or secuencia[-1][1] != cambio:
                secuencia.append([p.frame-inicio, cambio])
        g.observers.append(observar)
        try:
            g.click(248, 100, after=980)
        finally:
            g.observers.remove(observar)
        require(páginas == líneas[clave], ("réplica", objeto, páginas))
        require(any([2, 93] in cambio[-1] for _, cambio in secuencia) == (objeto != 312),
                ("prioridad", objeto, secuencia))
        if objeto == 312:
            require(any([0, 312] in cambio[-1] for _, cambio in secuencia), ("OC 312", secuencia))
        después = [k for k in antes if k != 409 or objeto != 409]
        require(g.owned() == después and g.hero == (284, 115), ("oferta", objeto, g.status()))
        datos[objeto] = secuencia
        print("Oferta", objeto, páginas)
    return datos


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--oeste", type=Path, default=root / "build/partidas/isla_tres_platanos.estado")
    parser.add_argument("--norte", type=Path, default=root / "build/partidas_t/isla_recoge.estado")
    parser.add_argument("--salida", type=Path, default=root / "build/dar_herman")
    args = parser.parse_args()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        i = Isla(g, lambda _: None)
        copyfile(args.oeste, g.path("entrada_oeste.estado"))
        copyfile(args.norte, g.path("entrada_norte.estado"))
        a = oeste(g.restore("entrada_oeste"), i)
        print("Oeste", a)
        b = norte(g.restore("entrada_norte"), i)
        más = otras_ofertas(g, i)
        g.path("dar_herman.json").write_text(json.dumps(
            dict(oeste=a, norte=b, ofertas=más), indent=2, ensure_ascii=False), encoding="utf-8")


if __name__ == "__main__":
    main()
