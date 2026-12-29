"""Ruta original de Mêlée desde el tesoro hasta la fuga de Otis.

Requiere la copia local y Partida de partida_vga. Se juega con el cursor
y el teclado. Cada marca se hace con el nombre del punto de control.
"""


def sala(g, numero):
    if g.room != numero:
        raise AssertionError((numero, g.status()))


def objeto(g, numero):
    for cambio in "qqqqqqqqaaaaaaaaaaaaaaaa":
        if numero in g.inventory:
            break
        g.key(cambio, after=17)
    if numero not in g.inventory:
        raise AssertionError((numero, g.status()))
    g.click(181, 156 + 8*g.inventory.index(numero), after=17)


def pueblo(g):
    sala(g, 85)
    g.click(67, 126, after=1095)
    if g.room == 49:
        if __package__:
            from .ruta_vga_pueblo import _viajar
        else:
            from ruta_vga_pueblo import _viajar
        _viajar(g, 67, 126, 33)
        g.step(820)
    sala(g, 33)


def calle(g):
    sala(g, 33)
    for _ in range(7):
        if g.camera >= 680 or g.room != 33:
            break
        g.click(316, 132, after=266)
    if g.room == 33:
        g.world(992, 109, after=425)
    sala(g, 35)


def pasar_a_alta(g, espera=910):
    sala(g, 35)
    # LS 202 puede retener el control en la entrada a 35 e ignorar el primer clic.
    g.wait(lambda: g.control[1], 2000, 5)
    g.world(164, 74, after=espera)
    sala(g, 34)


def alta(g):
    pasar_a_alta(g)
    if g.camera >= 470:
        g.world(487, 100, after=535)


def patio(g):
    sala(g, 34)
    if g.camera >= 300:
        g.world(378, 102, after=680)
    g.world(48, 27, after=815)
    sala(g, 36)


def carcel(g):
    sala(g, 34)
    if g.camera == 0:
        g.world(280, 70, after=1020)
    if g.camera > 455:
        g.world(487, 100, after=535)
    g.world(463, 73, after=495)
    sala(g, 31)


def salir(g):
    sala(g, 53)
    for _ in range(3):
        if g.camera <= 72:
            break
        g.click(5, 130, after=595)
    g.world(90, 72, after=535)
    sala(g, 36)
    g.click(306, 113, after=535)
    sala(g, 34)


def ayuda(g, marca):
    carcel(g)
    marca('otis_primera_visita')
    g.click(66, 174)
    g.click(54, 91, after=1762)
    g.click(265, 93, after=438)
    sala(g, 34)
    g.world(671, 107, True, after=545)
    if g.room == 34:
        g.world(671, 107, after=351)
    if g.room == 34:
        if not (g.b(0x456A + 446) >> 4):
            g.key('o', after=25).world(671, 107, hold=12, after=500)
        g.world(671, 107, hold=12, after=502)
    sala(g, 30)
    if g.actor(11)['room'] != 30:
        g.click(268, 117, True, after=2390)
    else:
        g.click(60, 174)
        g.click(289, 107, after=865)
    g.wait(lambda: g.actor(11)['room'] == 30 and g.control[1] and g.bit(388), 3200, 5)
    # En la ruta sin compras, la menta es la primera fila del menú.
    fila = 8*g.bit(386)
    g.click(72, 148 + fila, after=2565)
    if 409 not in g.owned():
        raise AssertionError(('Comprar las mentas', g.status()))
    marca('menta')
    g.click(32, 156 + fila, after=715)
    g.click(69, 102, after=584)
    if g.room == 30:
        if not (g.b(0x456A + 401) >> 4):
            g.click(75, 109, True, after=290)
        g.click(75, 109, after=490)
    carcel(g)
    g.click(60, 182)
    objeto(g, 409)
    g.click(54, 91, after=1628)
    marca('otis_menta')
    g.click(66, 155, after=2320)
    g.click(60, 182)
    objeto(g, 889)
    g.click(54, 91, after=2192)
    marca('otis_pastel')
    g.key('o', after=21)
    objeto(g, 893)
    g.step(616)
    g.click(265, 93, after=470)


def dos_robos(g, marca):
    pueblo(g)
    calle(g)
    alta(g)
    patio(g)
    marca('perros')
    g.click(107, 156)
    objeto(g, 670)
    objeto(g, 331)
    g.step(135)
    g.click(60, 182)
    g.click(182, 156 + 8*g.inventory.index(331))
    g.click(90, 125, after=1038)
    marca('aviso')
    g.key('o', after=21)
    g.click(108, 90, after=377)
    g.click(108, 90, after=610)
    sala(g, 53)
    marca('despacho')
    g.key('o', after=21)
    g.click(188, 82, after=225)
    if g.control == (1, 1):
        g.click(188, 82, after=70)
    for _ in range(26):
        g.step(955)
        if g.control == (1, 1) and g.hero[0] > 270 and 889 in g.owned():
            break
        # Según el ciclo de llegada, el segundo clic solo ha abierto la
        # puerta. No abandonar la mansión hasta tener el repelente.
        if g.hero == (169, 98) and g.control == (1, 1) and not g.actor(1)['moving']:
            g.click(188, 82, after=70)
    else:
        raise AssertionError(('Primer robo incompleto', g.status()))
    marca('primer_robo')
    salir(g)
    ayuda(g, marca)
    patio(g)
    g.click(108, 90, after=772)
    sala(g, 53)
    marca('despacho_lima')
    g.click(284, 63, after=675)
    for _ in range(20):
        g.step(580)
        if g.control == (1, 1) and not g.speech:
            break
    marca('segundo_robo')


def jugar(g, marca):
    dos_robos(g, marca)
    g.step(45)
    g.click(74, 148, after=7126)
    sala(g, 23)
    marca('elaine')
    for _ in range(3):
        g.click(10, 148, after=2859)
    g.step(1650)
    sala(g, 53)
    marca('regreso_elaine')
    g.click(5, 130, after=550)
    g.world(90, 72, after=2408)
    g.key('o', after=21)
    g.click(90, 72, after=1395)
    marca('arresto')
    g.click(75, 148, after=10)
    g.wait(lambda: g.room == 42, 10000, 1)
    marca('entrada_42')
    g.step(112)
    g.wait(lambda: g.control[1] == 1, 1500, 2)
    g.step(35)
    marca('agua')
    g.key('p', after=21)
    g.click(127, 120, after=5805)
    sala(g, 83)
    marca('secuestro')
    g.click(83, 172, after=5230)
    marca('carta')
    g.click(315, 120, after=591)
    calle(g)
    g.world(219, 70, True, after=702)
    if g.room == 35:
        g.world(219, 70, after=540)
    sala(g, 29)
    g.key('p', after=21)
    g.world(237, 111, after=925)
    if 391 not in g.inventory:
        raise AssertionError(('pollo', g.status()))
    marca('pollo')
    g.world(100, 85, True, after=700)
    if g.room == 29:
        g.world(100, 85, after=444)
    muelle(g)
    mapa(g)
    marca('fin_inmersion')


def muelle(g):
    sala(g, 35)
    if g.camera < 110:
        g.click(312, 126, after=476)
    g.world(430, 101, after=712)
    sala(g, 33)


def mapa(g):
    for _ in range(8):
        if g.camera == 0 or g.room != 33:
            break
        g.click(5, 134, after=384)
    if g.room == 33:
        g.world(8, 76, after=692)
    sala(g, 38)
    g.click(313, 90, after=225)
    sala(g, 85)


def vaso(g, item):
    if item not in g.inventory:
        raise AssertionError(('jarra', item, g.status()))
    g.click(181, 156 + 8*g.inventory.index(item), after=13)


def trasvase(g, primera, segunda):
    g.key('u', after=12)
    vaso(g, primera)
    vaso(g, segunda)
    g.step(56)


def otis(g, marca):
    pueblo(g)
    for _ in range(6):
        if 690 - g.camera < 306:
            break
        g.click(316, 132, after=266)
    if g.b(0x456a+437) == 15:
        g.key('o', after=21)
        g.world(713, 99, after=517)
    g.world(713, 99, after=571)
    sala(g, 28)
    for x, y in ((110, 102), (185, 120), (272, 100), (392, 110), (480, 111)):
        if x >= g.camera+320:
            g.click(306, 131, after=385)
        g.key('p', after=21)
        g.world(x, y, after=319)
    if g.camera < 304:
        g.click(312, 132, after=475)
    if g.b(0x456a+323) == 15:
        g.key('o', after=21)
        g.world(604, 103, after=336)
    g.world(604, 103, after=687)
    sala(g, 41)
    marca('jarras')
    g.key('u', after=21)
    vaso(g, 373)
    g.click(17, 124, after=289)
    g.click(42, 94, after=379)
    sala(g, 28)
    g.world(330, 132, after=393)
    if g.camera > 64:
        g.click(6, 132, after=350)
    g.world(52, 104, after=522)
    sala(g, 33)
    trasvase(g, 373, 374)
    g.click(314, 132, after=272)
    g.world(992, 109, after=455)
    pasar_a_alta(g, 872)
    trasvase(g, 374, 375)
    g.world(487, 100, after=483)
    g.world(463, 73, after=340)
    sala(g, 31)
    marca('otis_grog')
    g.click(60, 182)
    vaso(g, 375)
    g.click(54, 91, after=6217)
    if not (g.bit(76) and g.bit(476) and g.bit(532)):
        raise AssertionError(('fuga', g.status()))
    marca('otis_libre')
    g.click(265, 93, after=591)
    # La primera incorporación puede intercalar la escena del escondite.
    g.wait(lambda: g.room == 34 and g.control == (1, 1), 12000, 7)
    g.step(63)
    g.world(671, 131, after=551)
    g.world(773, 114, after=605)
    muelle(g)
    mapa(g)
    marca('fin_otis')
