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


def bodega(g):
    """Entradas ordinarias en LF 8. Muestreo continuo del bit 321 y de la voz."""
    filas = []
    for nombre in ("cubierta", "bodega", "premio", "antes_sopa", "antes_canela", "despertar",
                   "avistamiento", "canon_cargado"):
        g.restore(nombre)
        fase = [g.var(258), g.var(259), g.bit(399)]
        visita = []
        inicio = g.frame

        def observar(g):
            if g.room == 8:
                visita.append((g.frame - inicio, g.bit(321), g.speech.strip()))

        g.observers.append(observar)
        try:
            if g.room == 19:
                for _ in range(3):
                    if g.camera <= 158:
                        break
                    _escena(g, "w", g.camera + 12, 120)
                _escena(g, "w", 158, 71, 9)
            elif g.room == 14:
                _escena(g, "w", 25, 92, 9)
            elif g.room == 8:
                _escena(g, "w", 201, 56, 9)
                visita.clear()
            _comprobar(g, g.room == 9, (nombre, "pasillo"))
            _escena(g, "w", 205, 124, 8)
            g.step(180)
        finally:
            g.observers.remove(observar)
        textos = sorted(set(v for _, _, v in visita if v))
        activos = sum(bool(v) for _, v, _ in visita)
        _comprobar(g, len(visita) >= 180 and not activos and not textos and g.hero == (202, 106),
                   (nombre, "entrada en bodega", activos, textos, g.hero))
        filas.append([nombre, fase, len(visita), activos, textos, list(g.hero)])
    return filas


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


def _preparar_postes(g):
    from ruta_vga_tripulacion import _cable
    g.restore("antes_meathook")
    g.click(219, 21, after=1650)
    _comprobar(g, g.room == 48, "llegada al cable")
    g.snapshot("mar_poste_1")
    _cable(g, 234, 28)
    _comprobar(g, g.room == 48 and g.var(32) == 206, "llegada a la casa")
    g.snapshot("mar_poste_2")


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
    g.restore("mar_poste_1")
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
        g.restore("mar_poste_2")
        g.key(verbo, after=18).click(155, 62, after=95)
        observar("598 sin clase, " + verbo, lejos, 1, [0, 1], "No puedo llegar.")
        g.step(510)
        _comprobar(g, g.var(32) == 206 and g.actor(1)["box"] == 9, "permanece arriba")
    g.click(132, 55, after=310)
    observar("límite 55", lejos, 1, [0, 1])
    g.click(220, 32, True, after=1220)
    observar("abrir casa", (240, 52), 3, [0, 1])
    _comprobar(g, g.b(0x456A + 596) >> 4 == 1 and g.var(32) == 4, "puerta abierta")

    g.restore("mar_poste_2")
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


def _reloj_vapor(g):
    g.wait(lambda: g.var(259) == 8 and _ranura(g, 105) is not None, 1200)
    inicio, contador = g.frame, g.var(11)
    marcas, ciclos = {}, []

    def anotar(nombre):
        if nombre not in marcas:
            marcas[nombre] = [g.frame-inicio, len(ciclos), (g.var(11)-contador) & 65535, g.w(0x2ED0)]

    anterior = contador
    for _ in range(1100):
        slot = _ranura(g, 105)
        if slot is None or g.room != 14:
            break
        if g.var(11) != anterior:
            ciclos.append((g.var(11)-anterior) & 65535)
            anterior = g.var(11)
        if g.b(0x5B34):
            anotar("inicio28")
        elif "inicio28" in marcas:
            anotar("fin28")
        for pc, nombre in ((0xDC, "consulta"), (0xE8, "música"), (0x10D, "mareo")):
            if slot[4] == pc:
                anotar(nombre)
        if "mareo" in marcas:
            break
        g.step()
    _comprobar(g, list(marcas) == ["inicio28", "fin28", "consulta", "música", "mareo"],
               ("orden del efecto y el guion", marcas))
    marcas["incrementos"] = ciclos
    return marcas


def vapor(g, esperas=(0,)):
    informe = []
    for espera in esperas:
        g.restore("antes_canela")
        _mochila(g, "u", 904)
        g.step(espera)
        g.world(196, 94, after=3)
        informe.append(dict(espera=espera, **_reloj_vapor(g)))
    return informe


def ordenes_poste(g):
    filas = []
    for limite in (55, 56):
        for derecha in (False, True):
            for verbo in ("w", "l", "o", "s", "u", "t", "g", "cable"):
                if derecha and verbo not in ("w", "l", "cable"):
                    continue
                g.restore("mar_poste_2")
                if verbo == "cable":
                    _mochila(g, "u", 391)
                else:
                    g.key(verbo, after=18)
                orden = g.var(107)
                g.click(132, limite, derecha, after=465)
                esperado = [8, 391, 0, 131] if verbo == "cable" else [orden, 0, 0, 0]
                _comprobar(g, [g.var(i) for i in range(107, 111)] == esperado, ("orden", verbo))
                _comprobar(g, g.var(32) == (206 if limite == 55 else 4), ("umbral", limite))
                filas.append([limite, derecha, verbo, *esperado])
    return filas


def _preparar_catalejo(g):
    from ruta_vga_isla import Isla
    ruta = Isla(g, g.snapshot)
    g.restore("isla_fuerte")
    ruta.paso(238, 124, 80, tecla="p")
    ruta.paso(315, 120, 3)
    ruta.paso(316, 123, 4)
    ruta.paso(116, 131, 15)
    g.snapshot("mar_catalejo_rio")
    ruta.paso(125, 40, 16, tecla="u")
    g.snapshot("mar_catalejo_terraza")
    ruta.paso(269, 45, 11)
    g.snapshot("mar_catalejo_cima")


def tinta(g, exe):
    import subprocess
    _preparar_catalejo(g)
    tablas = {}
    for linea in subprocess.check_output([exe.resolve(), "--tinta"], text=True).splitlines():
        sala, objeto, variante, guia, collar, vista, *texto = map(int, linea.split())
        voz = "".join(map(chr, texto)).lstrip("\0").split("\0") if texto else []
        tablas[sala, objeto, variante] = [guia, collar, vista, voz]

    def preparar(nombre, objeto, variante):
        g.restore(nombre)
        if nombre == "isla_fuerte":
            g.key("p", after=21).click(238, 124, after=550)
        if objeto == 843 and variante:
            _mochila(g, "o", 843)
            g.step(1100)
        if objeto != 843 and variante < 2 and g.bit(426) != variante:
            _mochila(g, "u", 311)
            g.step(500)
            _comprobar(g, g.bit(426) == variante, ("equipar", nombre))
        _comprobar(g, _tiene(g, 88) and _tiene(g, objeto), (nombre, objeto))
        _mochila(g, "u", 88)
        anterior = -1
        for _ in range(55):
            if objeto in g.inventory:
                break
            _comprobar(g, anterior != g.var(118), ("buscar", objeto))
            anterior = g.var(118)
            g.key("a", after=21)
        _comprobar(g, g.var(108) == 88 and g.var(110) == 130, "tinta seleccionada")
        g.key(str(g.inventory.index(objeto) + 1), after=95)

    casos = []
    for nombre in ("isla_fuerte", "mar_catalejo_rio", "mar_catalejo_terraza", "mar_catalejo_cima"):
        for lente in (0, 1):
            casos.append((nombre, 843, lente))
    for objeto in (311, 312):
        casos.append(("isla_cabeza", objeto, 0))
        for equipado in (0, 1):
            casos.append(("laberinto", objeto, equipado))
            casos.append(("acantilado", objeto, equipado))
        casos.extend([("cubierta_fantasma", objeto, 0), ("permiso", objeto, 2), ("collar", objeto, 3)])
    filas = []
    for nombre, objeto, variante in casos:
        preparar(nombre, objeto, variante)
        clave = (g.room, objeto, variante)
        comparar = objeto != 311 or g.room == 77 or variante == 3
        voz = g.speech.split("\u00a0\x03") if g.speech and comparar else []
        resultado = [g.bit(426), g.bit(357), int(_ranura(g, 154) is not None), voz]
        _comprobar(g, _tiene(g, 88) and _tiene(g, objeto), ("conservar", clave))
        _comprobar(g, resultado == tablas[clave], ("tinta", clave, resultado, tablas[clave]))
        filas.append([*clave, *resultado])
        if variante >= 2:
            g.step(800)
            _libre(g, 70)
            clave = (70, objeto, variante + 2)
            fin = [g.bit(426), g.bit(357), int(_ranura(g, 154) is not None), []]
            _comprobar(g, fin == tablas[clave] and _tiene(g, 88) and _tiene(g, objeto),
                       ("control tras usar tinta", clave, fin))
            filas.append([*clave, *fin])
    return filas


def petalo(g):
    from ruta_vga_mar import _zarpar, _provisiones, _receta

    g.restore("stan_vendido")
    for n in (750, 750, 870):
        g.click(12, 121, after=n)
    _comprobar(g, g.room == 85 and not _tiene(g, 670), "mapa sin pétalo")
    g.click(70, 87, after=1690).click(144, 40, after=510)
    g.key("p", after=25).click(272, 120, after=660)
    _comprobar(g, g.room == 215 and _tiene(g, 670), "recoger la flor de nuevo")
    g.click(308, 72, after=740).click(308, 72, after=740).click(70, 126, after=1150)

    def paso(nombre):
        if nombre == "antes_sopa":
            g.snapshot("petalo_antes_sopa")

    _zarpar(g, paso)
    _provisiones(g, paso)
    _receta(g, paso)
    return _petalo_cocina(g)


def _petalo_cocina(g):
    filas = []
    for objeto in (179, 176):
        for inverso in (False, True):
            g.restore("petalo_antes_sopa")
            _comprobar(g, _tiene(g, 670) and _tiene(g, 904) and g.bit(531), "flor y receta")
            x, y = (192, 116) if objeto == 179 else (196, 94)
            if not inverso:
                _mochila(g, "u", 670)
                _comprobar(g, [g.var(i) for i in range(107, 111)] == [8, 670, 0, 130], "pétalo")
                g.world(x, y, after=4)
                esperado = "Eso no parece funcionar."
            elif objeto == 179:
                g.key("u", after=21).world(x, y, after=4)
                _comprobar(g, not g.var(110), "usar fuego no solicita otro objeto")
                esperado = "¡Ayy! Está caliente."
            else:
                _caldero_primero(g, 670, True)
                esperado = ""
            if esperado:
                g.wait(lambda: g.speech == esperado, 610)
            else:
                g.wait(lambda: not _tiene(g, 670), 610)
                _comprobar(g, not g.speech, "descarte sin texto")
            _libre(g, 14)
            _comprobar(g, not _tiene(g, 951) and not g.var(259)
                       and _tiene(g, 670) == bool(esperado), (objeto, inverso))
            filas.append([objeto, inverso, esperado, _tiene(g, 670)])
    return filas


def collar(g):
    """SC 138, desde Girar hasta la vuelta de control con la frase visible."""
    from hashlib import sha256

    def etiqueta():
        fila = g.inventory.index(312)
        y = 154 + 8*fila
        cuadro = g.a.rgb().crop((172, y, 294, y+7))
        return sha256(bytes(int(c != (0, 0, 0)) for c in cuadro.getdata())).hexdigest()

    resultados = []
    for punto, giro, efecto in ((None, 2, 20), ((65, 106), 0, 20), ((83, 125), 2, 20),
                               ((110, 84), 2, 0), ((110, 85), 2, 20)):
        g.restore("permiso")
        if punto:
            g.click(*punto, after=550)
        _libre(g, 70)
        cara = g.actor(1)["face"]
        _comprobar(g, g.hero == (punto or (110, 96)) and not g.bit(357), "posición sin collar")
        pcs, zonas = set(), []
        guion = []

        def observar(g):
            slot = _ranura(g, 138)
            if slot is None:
                return
            pc = slot[4]
            pcs.add(pc)
            if not guion or guion[-1][1] != pc:
                guion.append([g.frame, pc, g.bit(357), g.control[1]])
            # La primera y última cesión pueden coincidir con una actualización parcial del panel.
            if 0x63 <= pc <= 0x74:
                actor = g.actor(12)
                _comprobar(g, not g.bit(357) and not g.control[1] and actor["room"] == 70,
                           "efecto antes del cambio de nombre")
                _comprobar(g, (actor["x"], actor["y"], actor["suit"], actor["pose"])
                           == (g.hero[0], g.hero[1]+1, 51, 6), "actor del efecto")
                par = [g.actor(1)["box"], actor["box"]]
                if par not in zonas:
                    zonas.append(par)

        g.observers.append(observar)
        try:
            _mochila(g, "u", 312)
            g.wait(lambda: g.bit(357) and g.control[1] and bool(g.speech), 650).step(18)
        finally:
            g.observers.remove(observar)
        turnos = len(pcs & {0x24, 0x25})
        planos = len(pcs & set(range(0x62, 0x76)))
        _comprobar(g, (turnos, planos) == (giro, efecto), ("cesiones de SC 138", pcs))
        _comprobar(g, g.actor(1)["face"] == int(cara != 0) and g.actor(12)["room"] == 0,
                   "dirección tras el collar")
        _comprobar(g, g.speech == "Qué raro me queda.", "respuesta de 00D6")
        g.key("l", after=22)
        _comprobar(g, g.speech and g.var(107) == 9, "Mirar con la frase aún visible")
        puesto = etiqueta()
        _libre(g, 70)
        _mochila(g, "u", 312)
        g.step(60)
        _comprobar(g, not g.bit(357) and not _ranura(g, 138) and g.control[1] and not g.speech,
                   "quitar el collar sin repetir la animación")
        quitado = etiqueta()
        _comprobar(g, puesto != quitado, "rótulos de 312")
        resultados.append({"posición": g.hero, "cara": cara, "zonas": zonas, "giro": turnos,
                           "efecto": planos, "guion": guion, "rótulos": [puesto, quitado]})
    return resultados


def abordaje(g):
    resultados = []
    for nombre in ("permiso", "collar"):
        g.restore(nombre)
        anterior, ciclo = g.var(11), 0
        tomas, efecto = [], set()

        def observar(g):
            nonlocal ciclo, anterior
            if g.var(11) != anterior:
                ciclo += 1
                anterior = g.var(11)
            if g.room != 77:
                return
            sc = _ranura(g, 138)
            if sc:
                efecto.add(sc[4])
            h, fantasma = g.actor(1), g.actor(12)
            valor = [h["pose"], h["suit"], h["face"], fantasma["room"], g.control[1]]
            if g.hero == (271, 103) and (not tomas or tomas[-1][2:] != valor):
                tomas.append([g.frame, ciclo, *valor])

        g.observers.append(observar)
        try:
            g.click(211, 77, after=1510)
        finally:
            g.observers.remove(observar)
        poses = []
        for fila in tomas:
            if not poses or fila[2] != poses[-1]:
                poses.append(fila[2])
        _comprobar(g, poses[:5] == [3, 7, 6, 8, 5], ("poses de la escala", tomas))
        if nombre == "permiso":
            _comprobar(g, not efecto and not g.bit(357) and g.hero == (368, 140)
                       and g.control[1] and g.var(32) == 14, "sin collar, excusas")
        else:
            _comprobar(g, efecto >= {0x24, 0x25, *range(0x62, 0x76)},
                       ("SC 138 en cubierta", efecto))
            _comprobar(g, g.bit(357) and g.control[1] and g.actor(1)["suit"] == 51,
                       "SC 69 devuelve el control")
            aparicion = next(t for t in tomas if t[5] == 77)
            fin = next(t for t in tomas if t[1] > aparicion[1] and t[5] == 0)
            _comprobar(g, fin[1]-aparicion[1] == 20 and not fin[6], "fin del efecto")
        resultados.append({"estado": nombre, "tomas": tomas, "efecto": sorted(efecto)})
    return resultados



def tierra(g, exe):
    """Los dos objetos se seleccionan físicamente. Se observa también el desplazamiento."""
    import subprocess
    from ruta_vga_isla import Isla

    tablas = {}
    for linea in subprocess.check_output([exe.resolve(), "--tierra"], text=True).splitlines():
        sala, objeto, destino, x, y, pasos, *texto = map(int, linea.split())
        voz = "".join(map(chr, texto)).lstrip("\0").split("\0") if texto else []
        tablas[sala, objeto] = ([destino, x, y, voz], pasos)

    ruta = Isla(g, g.snapshot)
    filas = []
    for nombre, obj, x, y, trayecto in (
            ("isla_playa", 272, 224, 12, ()),
            ("isla_cinco_platanos", 300, 40, 70, ()),
            ("isla_promesa", 310, 350, 104, ()),
            ("isla_fuerte", 572, 200, 20, ((315, 120, 3), (316, 123, 4), (221, 157, 40))),
            ("isla_presa", 584, 160, 124, ((221, 157, 40),)),
            ("isla_tres_platanos", 18, 125, 113, ((145, 116, 2, False, "u", True),
                                                    (3, 83, 3), (106, 174, 130))),
            ("isla_este", 18, 125, 113, ((128, 117, 131),)),
            ("isla_fuga", 18, 125, 113, ((266, 157, 132),))):
        g.restore(nombre)
        for etapa in trayecto:
            ruta.paso(*etapa)
        if trayecto:
            g.snapshot("mar_previo_" + nombre)
        _mochila(g, "u", 88)
        g.move(x-g.camera, y).step(20)
        _comprobar(g, [g.var(i) for i in range(107, 111)] == [8, 88, obj, 130], ("destino", obj))
        origen, pies, inicio = g.room, list(g.hero), g.frame
        g.world(x, y, after=5)
        if obj == 18:
            g.wait(lambda: g.room != origen and g.var(32) == 33 and g.control[1], 1200, 3)
            voz = []
        else:
            g.wait(lambda: bool(g.speech.strip()), 950)
            voz = g.speech.split("\u00a0\x03")
        actual = [g.room, *g.hero, voz]
        _comprobar(g, _tiene(g, 88), "se conserva la tinta")
        esperado, pasos = tablas[origen, obj]
        _comprobar(g, actual == esperado, ("destino y texto", origen, obj, actual, esperado))
        filas.append([origen, obj, pies, actual, g.frame-inicio, pasos])
    return filas


def main():
    grupos = (fuego, opcionales, finales, tripulacion, camarote, bodega, canon, postes,
              ordenes_poste, tinta, tierra, petalo, collar, abordaje, vapor)
    por_nombre = {fn.__name__: fn for fn in grupos}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True, help="Carpeta de partida_completa_vga --estados")
    parser.add_argument("--grupos", nargs="+", choices=list(por_nombre), default=list(por_nombre))
    parser.add_argument("--exe", type=Path, help="Programa de contraste auditoria_mar para las ramas de tinta")
    opt = parser.parse_args()
    if {"tinta", "tierra"}.intersection(opt.grupos) and not opt.exe:
        parser.error("--exe es obligatorio para la comparación de tinta")
    raiz = Path(__file__).resolve().parents[1]
    with Partida(out=opt.salida, files=raiz / "MONKEY") as g:
        preparados = False
        for nombre in opt.grupos:
            if nombre in ("postes", "ordenes_poste") and not preparados:
                _preparar_postes(g)
                preparados = True
            if nombre in ("tinta", "tierra"):
                resultado = por_nombre[nombre](g, opt.exe)
            elif nombre == "vapor":
                resultado = vapor(g, [*range(0, 98, 2), 101, 144, 195, 303, 412, 721])
            else:
                resultado = por_nombre[nombre](g)
            datos = {"núcleo": g.digest, "perfil": g.config, "resultados": resultado}
            g.path("mar_" + nombre + ".json").write_text(
                json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
            print(nombre, len(resultado) if isinstance(resultado, list) else 1, flush=True)


if __name__ == "__main__":
    main()
