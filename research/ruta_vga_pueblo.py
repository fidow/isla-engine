"""Del circo al Sword Master con entradas físicas en la copia VGA local.

El objeto g es una Partida. Solo se observan memoria y escenas. Las
decisiones, incluidos desplazamientos de menú, se ejecutan con el ratón o
el teclado. Los límites de espera se expresan en fotogramas del núcleo.
"""


def _comprobar(g, condición, descripción):
    if not condición:
        raise RuntimeError((descripción, g.status()))


def _sala(g, sala):
    _comprobar(g, g.room == sala, f'Se esperaba la sala {sala}')


def _guiones(g):
    return {slot[3] for slot in g.slots() if slot[1] == 2}


def _diálogo(g, límite=8000):
    return g.wait(lambda: g.control[1] and not g.var(3), límite, 7).step(40)


def _elegir(g, opción, límite=8000):
    g.key(str(opción), after=185)
    _diálogo(g, límite)


def _encontrar(g, objeto):
    # La interfaz de la copia VGA presenta seis filas en una sola columna.
    for fila in range(6):
        if g.var(134 + fila) == objeto:
            return 189, 158 + 8*fila
    raise RuntimeError(('Objeto fuera de las seis filas visibles', objeto, g.status()))


def _viajar(g, x, y, destino):
    # Un encuentro de camino (LF 49, LS 200) añade la opción de Roma a
    # partir de la tercera conversación. Después de entrenarse también
    # se puede retar al pirata. Aquí se elige la última opción, disculparse.
    for _ in range(16):
        if g.room == 85:
            g.click(x, y)
            g.wait(lambda: g.room != 85, 3700, 7).step(170)
        if g.room != 49:
            _sala(g, destino)
            return
        _diálogo(g)
        g.key(str(2 + (g.var(270) == 3) + g.bit(19)), after=126)
        g.wait(lambda: g.room == 85 and g.control == (1, 1), 3600, 7).step(40)
    raise RuntimeError(('Demasiados encuentros en el mapa', g.status()))


def _callejón(g):
    g.world(604, 85, True, after=600)
    _sala(g, 32)
    _diálogo(g)
    _elegir(g, 1)
    _elegir(g, 1)
    g.click(45, 99, True, after=590)
    _sala(g, 34)
    g.world(540, 93, True, after=350)
    g.world(540, 93, after=420)
    if g.room == 34:
        # El primer clic puede llegar entre dos consultas del ratón.
        # Si la iglesia sigue cerrada, reabrirla con el verbo explícito.
        g.click(14, 157, hold=12, after=22).world(540, 93, hold=12, after=355)
        g.world(540, 93, hold=12, after=420)
    _sala(g, 78)
    g.click(155, 104, after=290).click(308, 118, after=502)
    _sala(g, 34)
    g.world(540, 93, True, after=360)
    g.world(675, 131, after=520)


def hasta_tienda(g, callejón=True):
    """Desde el mapa tras el circo hasta abrir la puerta 446 por fuera."""
    _sala(g, 85)
    _comprobar(g, g.var(194) == 478, 'Cobrar el premio del circo')
    _viajar(g, 66, 124, 33)
    for _ in range(6):
        if g.camera == 688:
            break
        g.click(305, 138, after=400)
    g.world(997, 96, after=435)
    _sala(g, 35)
    g.world(324, 93, True, after=630)
    _diálogo(g)
    _elegir(g, 4)
    _elegir(g, 2)
    _comprobar(g, g.var(194) == 378, 'Pagar cien doblones por el mapa')
    g.click(*_encontrar(g, 449), True, after=1260)
    _comprobar(g, 120 in _guiones(g), 'Ver las instrucciones de baile')
    g.click(180, 45, after=360)
    g.click(25, 132, after=440)
    g.world(160, 72, after=660)
    _sala(g, 34)
    if callejón:
        _callejón(g)
    g.world(670, 107, True, after=450)
    return g


def compras(g, callejón=True):
    """Desde el mapa tras el circo hasta volver a él con pala y espada."""
    hasta_tienda(g, callejón)
    g.world(670, 107, after=502)
    if g.room == 34:
        g.click(14, 157, hold=12, after=22).world(670, 107, hold=12, after=355)
        g.world(670, 107, hold=12, after=502)
    # Un transeúnte puede interceptar el primer clic sobre la puerta 446.
    for _ in range(4):
        if g.room != 34:
            break
        g.world(670, 107, True, hold=10, after=334)
        if g.room == 34:
            g.world(670, 107, hold=10, after=334)
    _sala(g, 30)
    for x, y, objeto, saldo in ((143, 60, 410, 303), (226, 95, 402, 203)):
        g.key('p', after=25).click(x, y, after=550)
        _encontrar(g, objeto)
        if g.actor(11)['room'] != 30:
            # La primera visita puede encontrar la tienda vacía. La
            # campanilla invoca LS 211 con el mismo artículo pendiente.
            g.click(268, 117, True, after=680)
            g.wait(lambda: g.actor(11)['room'] == 30 and 211 in _guiones(g)
                   and g.control[1] and g.bit(389), 4800, 5)
        else:
            g.click(290, 110, True, after=670)
        _diálogo(g)
        _elegir(g, 1)
        _elegir(g, 1)
        _comprobar(g, g.var(194) == saldo, f'Pagar el objeto {objeto}')
        # LS 211 vuelve al menú general tras cada venta.
        _elegir(g, 2)
    g.click(75, 109, after=460)
    if g.room == 30:
        # Al volver con la campanilla, el tendero puede cerrar la puerta 401.
        if not (g.b(0x456A + 401) >> 4):
            g.click(75, 109, True, after=290)
        g.click(75, 109, after=490)
    _sala(g, 34)
    g.world(780, 112, after=500)
    _sala(g, 35)
    g.click(299, 130, after=460)
    if g.camera < 145:
        g.click(313, 132, after=385)
    g.world(437, 85, after=440)
    if g.room == 35 and not g.control[1]:
        g.wait(lambda: g.room == 33 and g.control[1], 2300, 5).step(60)
    _sala(g, 33)
    for _ in range(6):
        if g.camera == 0:
            break
        g.click(10, 137, after=390)
    g.click(15, 75, after=810)
    _sala(g, 38)
    g.click(300, 72, after=290)
    _sala(g, 85)


def _entrenar(g):
    _viajar(g, 70, 87, 218)
    g.step(550)
    for x, y, sala in ((144, 40, 215), (256, 40, 203), (308, 72, 202),
                       (308, 72, 205), (8, 72, 217), (144, 40, 209)):
        g.click(x, y, after=815)
        _sala(g, sala)
    g.key('s', after=29).click(184, 112, after=720)
    g.click(308, 72, after=820)
    _sala(g, 61)
    _salir(g)
    _viajar(g, 271, 104, 57)
    g.step(890)
    g.key('g', after=21).click(*_encontrar(g, 378), after=26)
    _comprobar(g, (g.var(107), g.var(108)) == (3, 378), 'Dar el arenque')
    g.click(135, 99, after=950)
    g.wait(lambda: g.room == 85 and g.control == (1, 1), 4200, 7).step(40)
    _viajar(g, 271, 104, 43)
    g.step(550)
    g.click(135, 73, True, after=770)
    _diálogo(g)
    for opción in '111111':
        _elegir(g, opción, 28000)
    _sala(g, 60)
    _elegir(g, 2, 28000)
    _elegir(g, 4, 28000)
    _sala(g, 43)
    _comprobar(g, g.bit(19) and g.var(194) == 173 and _respuestas(g) == [2, 8],
               'Completar la lección de esgrima')
    g.click(95, 139, after=480)
    _sala(g, 85)


def _salir(g):
    g.click(9, 119, after=295)
    g.wait(lambda: g.room == 85 and g.control == (1, 1) and g.hero == (72, 86), 4700, 7).step(40)


def _respuestas(g):
    return [i for i in range(1, 17) if g.bit(222 + i)]


def _menú_listo(g):
    # PC 0x23 en SC 76/77, después de breakHere(), con las seis filas
    # ya montadas. El control por sí solo vuelve antes de acabar SC 72/86.
    return (g.control[1] and not g.var(3) and not g.var(193) and
            any(estado == 2 and script in (76, 77) and pc == 0x23
                for _, estado, _, script, pc in g.slots()))


def _turno(g):
    # SC 77 y 76 construyen dos menús distintos. SC 72 y 86 escriben
    # en Var[166..171] los identificadores de las seis filas visibles.
    guiones = _guiones(g)
    ataque = 77 in guiones
    _comprobar(g, ataque or 76 in guiones, 'Esperar el turno del jugador')
    opciones = [g.var(309 + i) for i in range(g.var(307 if ataque else 308))]
    rival = g.var(239)
    objetivo = rival - 16 if 17 <= rival <= 32 else rival  # SC 87, cadena 29
    conocidas = _respuestas(g)
    fila = next((i for i, frase in enumerate(opciones)
                 if 1 <= frase <= 16 and (frase not in conocidas if ataque else frase == objetivo)), 0)
    desplazamiento = 237 if ataque else 238
    for _ in range(24):
        posición = fila - g.var(desplazamiento)
        if 0 <= posición < 6:
            break
        # SC 17 asocia los verbos de desplazamiento 109 y 110 a Q y A.
        g.key('q' if posición < 0 else 'a', after=25)
        g.wait(lambda: _menú_listo(g), 500, 2)
    else:
        raise RuntimeError(('Desplazamiento de esgrima', fila, opciones, g.status()))
    _comprobar(g, g.var(166 + posición) == opciones[fila], 'Comprobar la fila antes de responder')
    g.key(str(1 + posición), after=125)


def _duelo(g, carla=False):
    def listo():
        if not carla and g.room == 85:
            return True
        if not g.control[1] or g.var(3):
            return False
        return _menú_listo(g) or (carla and g.room == 61)

    for _ in range(12):
        g.wait(listo, 9300, 7).step(30)
        if 87 not in _guiones(g):
            _sala(g, 61 if carla else 85)
            return
        g.wait(lambda: _menú_listo(g), 500, 2)
        _turno(g)
    raise RuntimeError(('Duelo demasiado largo', g.status()))


def _practicar(g):
    for _ in range(100):
        if g.room == 85:
            g.wait(lambda: g.control[1], 2000, 7).step(40)
            if g.var(281) >= 3 and len(_respuestas(g)) >= 10:
                return
            # LS 202 exige que Guybrush esté parado a menos de dos
            # unidades de un caminante. Este cruce tiene tráfico en ambos
            # sentidos y evita dirigir a Guybrush a una salida del mapa.
            x, y = g.hero
            if not (48 <= x <= 52 and 84 <= y <= 86):
                g.click(51, 86)
            g.wait(lambda: g.room == 49, 20000, 14).step(170)
        _sala(g, 49)
        _diálogo(g)
        g.key('3' if g.var(270) == 3 else '2', after=126)
        _duelo(g)
    raise RuntimeError(('Demasiados duelos', g.status()))


def _carla(g):
    for _ in range(50):
        _viajar(g, 96, 48, 61)
        g.step(355)
        g.click(315, 95, after=1150)
        g.world(384, 68, True, after=585)
        _diálogo(g, 12000)
        _sala(g, 44)
        g.key('2', after=126)
        g.wait(lambda: 87 in _guiones(g), 6500, 7)
        _duelo(g, True)
        g.wait(lambda: g.room == 61 and g.control[1] and 113 not in _guiones(g), 12000, 7).step(112)
        g.click(15, 118, after=1260)
        if g.camera:
            g.click(20, 118, after=1150)
        _salir(g)
        if g.bit(20):
            _comprobar(g, g.var(282) == 1, 'Victoria de Guybrush según SC 113')
            return
    raise RuntimeError(('No se obtuvo la camiseta', g.status()))


def esgrima(g):
    """Desde el mapa con la espada hasta volver tras ganar a Carla."""
    _entrenar(g)
    _practicar(g)
    _carla(g)
    return g


def jugar(g, tesoro=None):
    """Ruta de Herman o, con tesoro(g), ruta de la tripulación."""
    compras(g, callejón=tesoro is None)
    if tesoro is not None:
        tesoro(g)
    return esgrima(g)
