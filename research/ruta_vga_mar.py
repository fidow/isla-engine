"""Cruza desde el puerto hasta el primer control normal en la playa.

Los cambios de sala, el inventario y los guiones se observan en la copia
en ejecución. Solo se envían teclas, movimientos y pulsaciones de ratón.
"""


def _comprobar(g, valor, detalle):
    if not valor:
        raise AssertionError((detalle, g.status()))


def _tiene(g, objeto):
    return g.b(0x456A + objeto) & 15 == 1


def _libre(g, sala, limite=5000):
    def listo():
        return (g.room == sala and g.var(32) == 4 and g.control[1]
                and not g.var(3) and not g.actor(1)["moving"])

    g.wait(listo, limite, 6).step(36)
    g.wait(listo, limite, 6)


def _escena(g, verbo, x, y, sala=None):
    if sala is None:
        sala = g.room
    g.key(verbo, after=18).world(x, y, after=210)
    _libre(g, sala)


def _mochila(g, verbo, objeto):
    # SC 9 desplaza una sola fila. La posición depende de partidas anteriores.
    _comprobar(g, _tiene(g, objeto), ("falta en inventario", objeto))
    for tecla in ("q", "a"):
        for _ in range(55):
            if objeto in g.inventory:
                fila = g.inventory.index(objeto)
                g.key(verbo, after=18).key(str(1 + fila), after=18)
                return
            anterior = g.var(118)
            g.key(tecla, after=18)
            if g.var(118) == anterior:
                break
    raise AssertionError(("fila de inventario", objeto, g.status()))


def _usar(g, objeto, x, y):
    _mochila(g, "u", objeto)
    _comprobar(g, g.var(108) == objeto and g.var(110), ("selección", objeto))
    g.world(x, y, after=180)
    _libre(g, g.room)


def _zarpar(g, marca):
    for nombre in ("otis", "carla"):
        g.wait(lambda: g.room == 83 and g.var(32) == 14 and g.control[1]
               and not g.var(193) and g.bit(387), 24000, 6).step(32)
        marca("zarpar_" + nombre)
        g.key("4", after=180)
    g.wait(lambda: g.room == 19 and g.actor(1)["room"] == 19, 30000, 6).step(160)
    marca("arenga")
    g.wait(lambda: g.room == 7, 24000, 6).step(360)
    _libre(g, 7)
    marca("camarote")


def _provisiones(g, marca):
    _escena(g, "o", 118, 104)
    _escena(g, "l", 118, 104)
    _mochila(g, "l", 80)
    g.step(180)
    _libre(g, 7, 24000)
    _escena(g, "p", 157, 74)
    _escena(g, "p", 149, 86)
    _comprobar(g, all(_tiene(g, i) for i in (92, 81, 88)), "diario, pluma y tinta")
    marca("escritorio")
    _escena(g, "w", 14, 130, 19)
    marca("cubierta")
    _escena(g, "w", 192, 35, 17)
    _escena(g, "p", 155, 20)
    _comprobar(g, _tiene(g, 251), "bandera")
    marca("mastil")
    _escena(g, "w", 145, 130, 19)
    _escena(g, "w", 158, 71, 9)
    _escena(g, "w", 205, 124, 8)
    _escena(g, "o", 285, 123)
    _escena(g, "l", 285, 123)
    _escena(g, "p", 216, 129)
    _escena(g, "p", 102, 105)
    _comprobar(g, all(_tiene(g, i) for i in (108, 95, 105)), "vino, cuerda y pólvora")
    marca("bodega")
    _escena(g, "w", 201, 56, 9)
    _escena(g, "w", 235, 78, 14)
    _escena(g, "p", 96, 99)
    _escena(g, "o", 59, 64)
    _escena(g, "p", 78, 75)
    _mochila(g, "o", 182)
    g.step(180)
    _libre(g, 14)
    _comprobar(g, all(_tiene(g, i) for i in (183, 182, 175)), "cacerola, cereal y premio")
    marca("premio")


def _receta(g, marca):
    _escena(g, "w", 25, 92, 9)
    _escena(g, "w", 271, 55, 19)
    _escena(g, "w", 109, 60, 7)
    _mochila(g, "l", 175)
    g.step(120)
    _libre(g, 7)
    _comprobar(g, g.bit(367), "llave identificada")
    _usar(g, 175, 272, 92)
    _escena(g, "p", 287, 110)
    _escena(g, "o", 150, 121)
    _escena(g, "l", 150, 121)
    _comprobar(g, g.bit(531) and _tiene(g, 904), "receta y canela")
    _mochila(g, "l", 91)
    g.wait(lambda: g.room == 84 and g.var(32) == 63 and g.control[1], 1200, 6).step(60)
    marca("receta")
    g.click(160, 100, after=210)
    _libre(g, 7)
    _escena(g, "w", 14, 130, 19)
    marca("cubierta_receta")
    _escena(g, "w", 158, 71, 9)
    _escena(g, "w", 235, 78, 14)
    marca("antes_sopa")


def _caldero(g, marca):
    for n, objeto in enumerate((88, 105, 251, 182, 108, 409, 391), 1):
        _usar(g, objeto, 196, 94)
        _comprobar(g, g.bit(426 + n) and g.var(259) == n, ("ingrediente", n, objeto))
    marca("antes_canela")
    _mochila(g, "u", 904)
    g.world(196, 94, after=3)
    g.wait(lambda: g.var(259) == 8, 1200)
    _comprobar(g, all(g.bit(i) for i in range(427, 435)), "ocho ingredientes")
    marca("vapores")
    g.wait(lambda: g.room == 14 and g.var(32) == 201 and g.control[1], 30000, 6).step(100)
    marca("dormido")
    g.click(123, 93, after=180)
    _libre(g, 14)
    _comprobar(g, g.var(258) == 1 and g.actor(1)["suit"] == 1, "despertar")
    marca("despertar")


def _canon(g, marca):
    _usar(g, 81, 192, 116)
    _comprobar(g, _tiene(g, 951) and not _tiene(g, 81), "prender la pluma")
    _escena(g, "w", 25, 92, 9)
    _escena(g, "w", 205, 124, 8)
    _escena(g, "p", 102, 105)
    _comprobar(g, _tiene(g, 105), "segundo puñado de pólvora")
    _escena(g, "w", 201, 56, 9)
    _escena(g, "w", 271, 55, 19)
    _comprobar(g, g.var(258) == 2, "avistar la isla")
    marca("avistamiento")
    _usar(g, 95, 272, 85)
    _comprobar(g, g.var(356) == 1, "mecha")
    _usar(g, 105, 303, 63)
    _comprobar(g, g.bit(399) and not _tiene(g, 105), "cañón cargado")
    marca("canon_cargado")
    # OC 183 enciende la mecha y ordena entrar en la boquilla.
    _mochila(g, "u", 183)
    g.wait(lambda: g.actor(1)["suit"] == 80, 2400, 2)
    marca("canon_disparo")
    g.wait(lambda: g.room == 20 and g.var(32) == 201, 30000, 6).step(120)
    marca("playa_herman")
    g.wait(lambda: g.control[1] and not g.var(3), 15000, 6).step(60)
    g.click(160, 100, after=210)
    _libre(g, 20)
    _comprobar(g, g.actor(1)["suit"] == 1 and not _tiene(g, 183), "tierra firme")
    marca("llegada_isla")


def jugar(g, marca):
    _zarpar(g, marca)
    _provisiones(g, marca)
    _receta(g, marca)
    _caldero(g, marca)
    _canon(g, marca)
