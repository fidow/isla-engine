"""Petición y recogida del pagaré tras la recomendación de Stan."""
from itertools import groupby

if __package__:
    from .ruta_vga_otis import calle, mapa, muelle, pasar_a_alta, sala
else:
    from ruta_vga_otis import calle, mapa, muelle, pasar_a_alta, sala


def pagare(g, marca):
    sala(g, 85)
    g.click(67, 126, after=2100)
    calle(g)
    pasar_a_alta(g)
    if g.b(0x456a+447) == 15:
        g.key('o', after=21)
        g.world(671, 107, after=482)
    g.world(671, 107, after=569)
    sala(g, 30)
    marca('credito_tienda')
    if g.actor(11)['room'] == 30:
        g.click(60, 174)
        g.click(289, 107, after=746)
    else:
        g.key('u', after=21)
        g.click(267, 115, after=1722)
    g.click(65, 156, after=1157)
    # LS 201 dibuja los cuatro ángulos 404–407. El retorno a 404 de
    # LS 203 no forma parte de la combinación que muestra el tendero.
    angulos = [g.var(224)]

    def observar(partida):
        actual = partida.var(224)
        if actual == angulos[-1] or not 404 <= actual <= 407:
            return
        if any(n == 201 for _, _, _, n, _ in partida.slots()):
            angulos.append(actual)

    g.observers.append(observar)
    try:
        g.click(25, 148, after=4380)
    finally:
        g.observers.remove(observar)
    giros = ''.join({1: 's', 3: 'y'}[(b-a) % 4] for a, b in zip(angulos, angulos[1:]))
    grupos = [(k, len(list(v))) for k, v in groupby(giros)]
    if [k for k, _ in grupos] != list('ysys') or any(n > 4 for _, n in grupos):
        raise AssertionError(('manija', angulos, g.status()))
    marca('credito_giros_' + giros)
    g.click(38, 148, after=4369)
    g.click(38, 148, after=2561)
    if g.actor(11)['room'] == 30:
        raise AssertionError(('tendero', g.status()))
    for i, turno in enumerate(giros):
        g.key(turno, after=19)
        g.click(190, 66, after=115 if i else 870)
    g.step(755)
    if 411 not in g.inventory:
        raise AssertionError(('pagaré', g.status()))
    marca('credito_nota')
    g.key('o', after=21)
    g.click(75, 109, after=993)
    g.click(75, 109, after=439)
    sala(g, 34)
    g.world(773, 114, after=607)
    muelle(g)
    mapa(g)
    marca('fin_credito')
