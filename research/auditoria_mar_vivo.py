"""Ramas del barco con la copia VGA completa y entradas normales.

Requiere las instantáneas de ruta_vga_mar. No altera datos de partida.
La restauración de la máquina no es la función Cargar del juego.
"""
import argparse
from collections import Counter
import json
from pathlib import Path

from partida_vga import Partida
from ruta_vga_mar import _comprobar, _escena, _libre, _mochila, _tiene, _usar


INGREDIENTES = (88, 105, 251, 182, 108, 409, 391, 904)
OPCIONALES = (80, 81, 91, 92, 175, 940)
PREGUNTAS = (328, 329, 330, 331, 333, 502)


def _ranura(g, numero):
    return next((s for s in g.slots() if s[3] == numero and s[2] == 2), None)


def _marcas(g):
    return sum(g.bit(n) << i for i, n in enumerate(PREGUNTAS))


def _lista(g):
    mochila = [g.w(0x34C4 + i * 2) for i in range(80)]
    return [i for i in mochila if i and _tiene(g, i)]


def fuego(g):
    registros = []
    for objeto in (91, 92, 81, 80):
        g.restore("despertar")
        _mochila(g, "u", objeto)
        g.step(94)
        inicio = [g.room, g.var(32), g.var(107), g.var(108), g.var(110)]
        voz = g.speech
        if objeto == 91:
            _comprobar(g, inicio == [84, 63, 10, 0, 0], "el papel abre la receta")
            g.click(160, 100, after=210)
        else:
            if objeto == 92:
                _comprobar(g, voz == "Eso no parece funcionar." and not g.var(110), "marcapágina")
            else:
                _comprobar(g, inicio == [14, 4, 8, objeto, 130], "espera de complemento")
            g.world(192, 116, after=460)
        _libre(g, 14)
        arde = objeto in (80, 81)
        _comprobar(g, _tiene(g, 951) == arde and _tiene(g, objeto) != arde, "combustible")
        registros.append([objeto, inicio, voz, arde])
    return registros


def _caldero_primero(g, objeto, ultimo=False):
    g.key("u", after=18).world(196, 94, after=18)
    _comprobar(g, g.var(108) == 176 and g.var(110) == 130, "selección del caldero")
    for tecla in ("q", "a"):
        for _ in range(55):
            if objeto in g.inventory:
                g.key(str(g.inventory.index(objeto) + 1), after=18)
                if not ultimo:
                    g.step(180)
                    _libre(g, 14)
                return
            anterior = g.var(118)
            g.key(tecla, after=18)
            if g.var(118) == anterior:
                break
    raise AssertionError(("fila del ingrediente", objeto, g.status()))


def opcionales(g):
    g.restore("antes_sopa")
    retirados = []
    for objeto in OPCIONALES:
        _comprobar(g, _tiene(g, objeto), ("disponible", objeto))
        _caldero_primero(g, objeto)
        _comprobar(g, not _tiene(g, objeto) and g.var(259) == 0 and g.bit(531),
                   ("descartado sin contar", objeto))
        retirados.append(objeto)
    _usar(g, 88, 196, 94)
    _comprobar(g, g.var(259) == 1 and g.bit(427), "receta aún conocida")
    return retirados


def finales(g):
    registros = []
    for n, ultimo in enumerate(INGREDIENTES):
        g.restore("antes_sopa")
        for i, objeto in enumerate(INGREDIENTES):
            if objeto == ultimo:
                continue
            _usar(g, objeto, 196, 94)
            _comprobar(g, g.bit(427 + i), ("ingrediente", objeto))
        _comprobar(g, g.var(259) == 7 and not g.bit(427 + n), ("séptimo", ultimo))
        _caldero_primero(g, ultimo, True)
        g.wait(lambda: g.var(259) == 8 and _ranura(g, 105) is not None, 1200, 2)
        inicio = g.frame
        g.wait(lambda: g.room == 14 and g.var(32) == 201 and g.control[1], 30000, 6).step(100)
        g.click(123, 93, after=180)
        _libre(g, 14)
        _comprobar(g, g.var(258) == 1 and all(g.bit(427+i) for i in range(8)), "despertar")
        registros.append([ultimo, g.frame - inicio, list(g.hero)])
    return registros


def tripulacion(g):
    resultados = []
    g.restore("cubierta_receta")
    for nombre, respuesta, bandera in (
            ("saludo", 120, 1), ("ayuda", 123, 9), ("tiempo", 121, 11),
            ("mapa", 125, 27), ("motín", 122, 31), ("agotado", 0, 63), ("repetir", 0, 63)):
        g.key("t", after=21).world(172, 113, after=60)
        if not respuesta:
            g.step(180)
            _libre(g, 19)
            _comprobar(g, _marcas(g) == bandera, nombre)
            resultados.append([nombre, _marcas(g)])
            continue
        def menu(pc):
            slot = _ranura(g, 204)
            return slot is not None and slot[4] == pc and g.var(32) == 14 and g.control[1]

        g.wait(lambda: menu(0x449), 3000, 3).step(35)
        trip = _ranura(g, 204)
        _comprobar(g, _ranura(g, 205)[1] & 128, "LS 205 en pausa")
        g.key("1", after=0)
        g.wait(lambda: _ranura(g, 14) is not None and g.var(3), 600)
        orden = _ranura(g, 14)
        _comprobar(g, orden[0] < trip[0], "orden de las ranuras")
        g.wait(lambda: not g.var(3), 3000)
        fin_texto = g.frame
        g.wait(lambda: g.var(193) != 0, 200)
        entrega = g.frame - fin_texto
        _comprobar(g, g.var(193) == respuesta, ("respuesta", nombre))
        if nombre == "motín":
            g.wait(lambda: menu(0x667), 6000, 3).step(35)
            g.key("2", after=50)
        g.wait(lambda: _ranura(g, 204) is None and g.var(32) == 4, 8000, 3)
        _libre(g, 19)
        _comprobar(g, not _ranura(g, 205)[1] & 128 and _marcas(g) == bandera, nombre)
        resultados.append([nombre, _marcas(g), orden[0], trip[0], entrega])
    return resultados


def camarote(g):
    """F5 real, control negativo al cerrar el baúl y volver a cubierta."""
    import hashlib
    from guardado_vga import cargar, grabar

    def estado():
        directorio = [g.w(0x4126 + 2*i) for i in range(g.b(0x3EAC))]
        ids = (83, 84, 85, 86, 87, 91, 904)
        return {
            "sala": g.room, "actor": g.actor(1), "inventario": _lista(g),
            "directorio": directorio, "objetos": [g.b(0x456A + i) for i in ids],
            "receta": g.bit(531),
        }

    def escanear():
        # El ciclo del cursor es independiente de la fase de la boca.
        # Conservamos todas las muestras con texto, también las no coincidentes.
        g.key("l", after=21).world(150, 121, after=65)
        g.wait(lambda: g.speech == "El baúl está vacío." and g.actor(1)["pose"] == 4, 220)
        huellas = {}
        for i in range(90):
            if g.speech == "El baúl está vacío." and g.mouse == (150, 121):
                cuadro = g.a.rgb()
                _comprobar(g, cuadro.size == (320, 200), cuadro.size)
                esquina = Counter(cuadro.crop((8, 8, 16, 16)).getdata())
                _comprobar(g, esquina == {(16, 4, 0): 64}, esquina)
                clave = hashlib.sha256(cuadro.tobytes()).hexdigest()
                huellas.setdefault(clave, [i, g.actor(1)["pose"]])
            g.step()
        return huellas

    g.restore("receta")
    g.click(160, 100, after=210)
    _libre(g, 7)
    previo = estado()
    archivo = grabar(g, 4)
    a = escanear()
    _libre(g, 7)
    _escena(g, "c", 150, 121)
    cambiado = estado()
    _comprobar(g, cambiado["objetos"][:2] == [31, 15], "baúl cerrado")
    _escena(g, "w", 14, 130, 19)
    _comprobar(g, estado()["directorio"] != previo["directorio"], "cambio de sala")
    cargar(g, 4)
    _libre(g, 7)
    _comprobar(g, estado() == previo and previo["objetos"] == [15, 31, 31, 31, 16, 17, 17],
               "restauración del camarote")
    b = escanear()
    iguales = {k: [a[k], b[k]] for k in sorted(a.keys() & b.keys())}
    _comprobar(g, iguales, "actor, baúl, cursor y frase tras cargar")
    return {"bytes": archivo.stat().st_size, "estado": previo, "antes": len(a),
            "después": len(b), "iguales": iguales}


def canon(g):
    filas = []
    for accion in ("vacío", "salir", "hablar", "entrar"):
        g.restore("canon_cargado")
        _mochila(g, "u", 951)
        g.world(242, 76, after=3)
        g.wait(lambda: _ranura(g, 251) is not None, 800, 2)
        inicio = g.frame
        for modo, verbo, x, y in (("salir", "w", 158, 71), ("hablar", "t", 172, 113),
                                  ("entrar", "u", 303, 63)):
            if accion == modo:
                g.key(verbo, after=18).world(x, y, after=140)
        g.wait(lambda: _ranura(g, 251) is None, 1800)
        filas.append([accion, g.frame - inicio, g.room, list(g.hero), g.bit(399)])
        if accion == "salir":
            _libre(g, 9)
            _escena(g, "w", 271, 55, 19)
            _comprobar(g, g.bit(399) and g.var(356) == 1 and g.actor(6)["pose"] == 6
                       and _ranura(g, 251) is None, "salir sin disparar")
        elif accion == "entrar":
            _comprobar(g, not g.bit(399) and _ranura(g, 104) and g.actor(7)["room"] != 19,
                       "SC 104 no dispara en vacío")
            g.wait(lambda: g.room == 20 and g.var(32) == 201, 20000, 6)
            g.step(120).wait(lambda: g.control[1] and not g.var(3), 15000, 6).step(60)
            g.click(160, 100, after=210)
            _libre(g, 20)
            mochila = _lista(g)
            g.restore("llegada_isla")
            _comprobar(g, g.room == 20 and _lista(g) == mochila, "misma bolsa por ambas entradas")
        else:
            _comprobar(g, not g.bit(399) and g.actor(7)["room"] == 19
                       and g.actor(7)["suit"] == 82, "humo al disparar en vacío")
            if accion == "hablar":
                _comprobar(g, _ranura(g, 204) and _ranura(g, 205)[1] & 128, "mecha durante el diálogo")
                g.wait(lambda: _ranura(g, 204) is None, 15000, 3)
                _libre(g, 19)
                _comprobar(g, g.bit(503), "regreso tras el avistamiento")
    return filas


def postes(g):
    """LS 203 no activa la clase 8 del poste de llegada."""
    datos = []

    def observar(nombre, pies, lado, clase, texto=None):
        actor = g.actor(1)
        estado = [list(g.hero), actor["face"], actor["box"], g.var(32),
                  g.b(0x228A + 3*598) >> 7, g.b(0x228A + 3*599) >> 7]
        _comprobar(g, g.room == 48 and g.hero == pies and estado[4:] == clase, (nombre, estado))
        if lado is not None:
            _comprobar(g, actor["face"] == lado, nombre)
        if texto is not None:
            _comprobar(g, g.speech == texto, nombre)
        datos.append([nombre, *estado, g.speech])

    def cruzar(vuelta):
        _mochila(g, "u", 391)
        g.click(173 if vuelta else 234, 51 if vuelta else 28, after=1640)
        _comprobar(g, g.var(32) == 206 and g.control[1] and _tiene(g, 391), "cable")

    cerca, lejos = (248, 73), (153, 51)
    igual = "Es igual al del otro lado."
    g.restore("hook_1")
    g.click(264, 96, after=1280)
    observar("subida", cerca, 0, [0, 1])
    g.key("l", after=25).click(264, 96, after=93)
    observar("poste 599", cerca, 1, [0, 1], igual)
    g.step(390).click(196, 109, after=310)
    observar("límite 109", cerca, 1, [0, 1])
    g.key("l", after=25).click(132, 110, after=435)
    observar("pie 599", (264, 129), 2, [0, 0])
    g.click(264, 96, after=580).click(196, 135, after=1060)
    observar("andar tras bajar", (196, 135), None, [0, 0])
    cruzar(False)
    observar("cable de ida", lejos, 2, [0, 1])
    for verbo in ("w", "l", "u", "o", "s"):
        g.restore("hook_2")
        g.key(verbo, after=18).click(155, 62, after=95)
        observar("598 sin clase, " + verbo, lejos, 1, [0, 1], "No puedo llegar.")
        g.step(510)
        _comprobar(g, g.var(32) == 206 and g.actor(1)["box"] == 9, "permanece arriba")
    g.click(132, 55, after=310)
    observar("límite 55", lejos, 1, [0, 1])
    g.click(220, 32, True, after=1220)
    observar("abrir casa", (240, 52), 3, [0, 1])
    _comprobar(g, g.b(0x456A + 596) >> 4 == 1 and g.var(32) == 4, "puerta abierta")

    g.restore("hook_2")
    cruzar(True)
    observar("vuelta sin bajar", cerca, 2, [0, 1])
    cruzar(False)
    g.key("l", after=25).click(155, 62, after=98)
    observar("otra ida sin bajar", lejos, 1, [0, 1], "No puedo llegar.")
    g.step(390).key("l", after=25).click(132, 56, after=435)
    observar("pie 598", (154, 67), 2, [0, 1])
    g.key("w", after=25).click(155, 62, after=760).key("l", after=25).click(155, 62, after=93)
    observar("598 subiendo", lejos, 0, [1, 1], igual)
    g.step(390)
    cruzar(True)
    observar("vuelta tras subir", cerca, 2, [1, 1])
    cruzar(False)
    g.key("l", after=25).click(155, 62, after=98)
    observar("598 tras subir y cruzar dos veces", lejos, 2, [1, 1], igual)
    g.step(390).click(155, 62, after=620)
    observar("bajar pulsando el poste", (154, 67), 2, [0, 1])
    return datos


def vapor(g):
    g.restore("antes_canela")
    _mochila(g, "u", 904)
    g.world(196, 94, after=3)
    g.wait(lambda: g.var(259) == 8 and _ranura(g, 105) is not None, 1200)
    inicio = g.frame
    marcas, reseteos = {}, []
    anterior = g.w(0x2ED0)
    for _ in range(1100):
        slot = _ranura(g, 105)
        if slot is None or g.room != 14:
            break
        t = g.frame - inicio
        if g.w(0x2ED0) < anterior:
            reseteos.append(t)
        anterior = g.w(0x2ED0)
        if g.b(0x5B34):
            marcas.setdefault("inicio28", t)
        elif "inicio28" in marcas:
            marcas.setdefault("fin28", t)
        for pc, nombre in ((0xDC, "consulta"), (0xE8, "música"), (0x10D, "mareo")):
            if slot[4] == pc:
                marcas.setdefault(nombre, t)
        g.step()
    _comprobar(g, list(marcas) == ["inicio28", "fin28", "consulta", "música", "mareo"],
               ("orden del efecto y el guion", marcas))
    marcas["descensos_muestreados_2ED0"] = sum(x <= marcas["consulta"] for x in reseteos)
    return marcas
