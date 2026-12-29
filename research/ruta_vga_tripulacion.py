"""Reclutamiento de Carla, Meathook y Otis en cualquier orden, en la copia VGA.

Las posiciones y condiciones se leen de la partida. Todas las acciones de
juego son clics y pulsaciones. Cada marca acepta un único nombre.
"""

if __package__:
    from .ruta_vga_otis import otis, sala
else:
    from ruta_vga_otis import otis, sala


def _mapa(g):
    g.wait(lambda: g.room == 85 and g.control == (1, 1)
           and not any(s[3] == 203 for s in g.slots()), 30000, 7).step(120)
    # Durante un refresco puede estar oculto el cursor aunque continúe la entrada.
    g.wait(lambda: g.control == (1, 1), 140, 1)
    sala(g, 85)


def carla(g, marca):
    sala(g, 85)
    g.click(96, 48, after=1500)
    sala(g, 61)
    for _ in range(3):
        if g.camera >= 144:
            break
        g.click(315, 95, after=550)
    g.click(240, 66, True, after=1450)
    sala(g, 44)
    marca('carla_noticia')
    g.key('3', after=120)
    g.wait(lambda: g.bit(89) and g.room == 61 and g.control[1]
           and not any(s[3] == 61 for s in g.slots()), 15000, 7).step(300)
    if g.actor(5)['room'] != 0:
        raise AssertionError(('Carla', g.status()))
    marca('carla_reclutada')
    g.click(15, 118, after=1260)
    if g.camera and g.room == 61:
        g.click(20, 118, after=1150)
    if g.room == 61:
        g.click(9, 119, after=450)
    _mapa(g)
    marca('fin_carla')


def _cable(g, x, y):
    if 391 not in g.inventory:
        raise AssertionError(('Falta el pollo', g.status()))
    fila = g.inventory.index(391)
    g.click(110, 156, after=29).click(195, 157+8*fila, after=30)
    g.click(x, y, after=1660)


def meathook(g, marca):
    sala(g, 85)
    g.click(219, 21, after=1650)
    sala(g, 48)
    _cable(g, 234, 28)
    g.click(155, 62, after=550)
    if not g.b(0x456A + 596) >> 4:
        g.key('o', after=29).click(238, 46, after=200)
        g.wait(lambda: g.b(0x456A + 596) >> 4, 2400, 7).step(110)
    g.click(238, 46, after=1500)
    sala(g, 37)
    marca('meathook_noticia')
    g.key('1', after=180)
    g.wait(lambda: g.room == 37 and g.control[1]
           and not g.var(3) and not g.var(193), 11000, 7).step(40)
    marca('meathook_plan')
    g.key('3', after=220)
    g.wait(lambda: g.room == 37 and g.control[1]
           and not g.var(3) and g.var(32) == 4, 22000, 7).step(130)
    marca('meathook_prueba')
    g.key('o', after=25).click(215, 80, after=1500)
    if not any(s[3] == 49 for s in g.slots()):
        raise AssertionError(('No se abrió el panel del loro', g.status()))
    marca('meathook_loro')
    g.click(215, 80, True, after=750)
    g.wait(lambda: g.bit(88) and g.room == 48 and g.control == (1, 1),
           25000, 7).step(165)
    marca('meathook_reclutado')
    _cable(g, 173, 51)
    g.click(264, 122, after=550).click(8, 138, after=480)
    _mapa(g)
    marca('fin_meathook')


RECLUTAS = {'C': (carla, 89), 'M': (meathook, 88), 'O': (otis, 76)}


def reclutar(g, marca, letra):
    """Desde el mapa antes de una incorporación hasta el regreso al mapa."""
    función, bit = RECLUTAS[letra]
    sala(g, 85)
    anteriores = {k for k, (_, n) in RECLUTAS.items() if g.bit(n)}
    if letra in anteriores or bool(g.bit(447)) != bool(anteriores):
        raise AssertionError((letra, anteriores, g.status()))
    marca('antes_' + función.__name__)
    función(g, marca)
    sala(g, 85)
    if not g.bit(bit) or not g.bit(447) or g.control != (1, 1):
        raise AssertionError((letra, 'recluta', g.status()))
    actuales = {k for k, (_, n) in RECLUTAS.items() if g.bit(n)}
    if actuales != anteriores | {letra}:
        raise AssertionError((letra, anteriores, actuales, g.status()))
    marca('después_' + función.__name__)


def jugar(g, marca, orden='OCM'):
    """Recluta a los tres, en una permutación de las letras C, M y O."""
    if sorted(orden) != sorted(RECLUTAS):
        raise ValueError(orden)
    for letra in orden:
        reclutar(g, marca, letra)
    marca('fin_tripulacion')
