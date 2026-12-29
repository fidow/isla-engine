"""Mêlée en el programa VGA completo. Los únicos controles son teclado y ratón.

La ruta de entrada procede de partida_vga y de las rutas anteriores. El segundo
argumento es una instantánea del núcleo .estado, independiente de Guardar partida.
Se guardan medidas y puntos de retorno locales. No se exportan pistas de audio.
"""
from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import groupby
import json
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory

import numpy as np
from partida_vga import Partida
from ruta_vga_otis import alta, calle, carcel, jugar, mapa, muelle, objeto, otis, pueblo, sala, vaso
from ruta_vga_pagare import pagare


ROOT = Path(__file__).resolve().parents[1]


def comprobar(condicion, detalle):
    if not condicion:
        raise AssertionError(detalle)


def tramos(estados, sala, guion):
    grupos = groupby(estados, key=lambda r: tuple(s[0] for s in r[8] if s[2] == guion)
                     if r[2] == sala else ())
    return [(slots, len(list(grupo))) for slots, grupo in grupos if slots]


def puesto(g, guion):
    return next((pc for i, bandera, tipo, n, pc in g.slots() if n == guion), -1)


class Registro:
    def __init__(self, g, caso):
        self.g = g
        self.caso = caso
        self.estados = []
        self.sonido = []
        self.marcas = {}
        self.esfera = []
        self.colores = []
        self.letrero = []
        self.ventana = 0

    def destino(self, nombre):
        return self.caso + '/' + nombre

    def guardar(self, nombre, datos):
        self.g.path(self.destino(nombre + '.json')).write_text(
            json.dumps(datos, ensure_ascii=False, separators=(',', ':')), encoding='utf8')

    def marca(self, nombre):
        self.marcas[nombre] = self.g.frame
        destino = self.destino(nombre)
        self.g.dump(destino)
        self.g.snapshot(destino)

    def iniciar(self, esfera=False, fin_de_ciclo=False):
        self.estados = []
        self.sonido = []
        self.marcas = {}
        self.esfera = []
        self.colores = []
        self.letrero = []
        self.ventana = 0
        self.fin_de_ciclo = fin_de_ciclo
        self.g.observers.append(self.observar)
        if esfera:
            self.g.observers.append(self.fotograma)
        self.g.a.audio_sink = self.audio

    def terminar(self, etiqueta):
        self.g.observers.remove(self.observar)
        if self.fotograma in self.g.observers:
            self.g.observers.remove(self.fotograma)
        self.g.a.audio_sink = None
        self.guardar(etiqueta, dict(marcas=self.marcas, estados=self.estados, picos=self.sonido,
                                    esfera=self.esfera, colores=self.colores, letrero=self.letrero))
        print(etiqueta, self.estados[0][0], self.estados[-1][0],
              len(self.estados), 'muestras de VAR 11,', len(self.sonido), 'cuadros de salida')

    def audio(self, frame, pcm):
        p = np.frombuffer(pcm, dtype='<i2')
        self.sonido.append((frame, len(p)//2, int(p.max(initial=0)), int(p.min(initial=0))))

    def observar(self, g):
        if self.estados and g.var(11) == self.estados[-1][1]:
            if not self.fin_de_ciclo:
                return
            self.estados.pop()
        s = g.read()

        def w(i):
            return int.from_bytes(s[i:i+2], 'little')

        slots = [(i, s[0x6052+i], w(0x60ca+2*i), w(0x6002+4*i))
                 for i in range(1, 20) if s[0x6052+i]]
        poses = [(i, w(0x3d1a+2*i), w(0x3d8e+2*i), s[0x4e24+i],
                  s[0x7672+i], s[0x4dce+i], s[0x3d34+i])
                 for i in range(1, 13) if s[0x5be7+i] == g.room]
        self.estados.append((g.frame, w(0x7746), g.room, g.camera, g.control, g.speech,
                             g.rng, w(0x5978), slots, poses))

    def fotograma(self, g):
        # Muestrear también los cuadros intermedios de un cambio de paleta.
        slots = [(i, n, pc) for i, _, _, n, pc in g.slots()
                 if n in (203, 204, 207, 208, 210)]
        activa = any(n != 210 for i, n, pc in slots)
        if activa:
            self.ventana = g.frame + 24
        if g.frame <= self.ventana:
            im = g.a.rgb().crop((0, 20, 320, 135))
            colores = sorted(rgb for _, rgb in (im.getcolors(3) or []))
            if not self.colores or colores != self.colores[-1][1]:
                self.colores.append((g.frame, colores))
            if activa:
                altura = [int.from_bytes(g.read(0x207e + 2*n, 2), 'little', signed=True)
                          for n in (4, 12)]
                self.esfera.append((g.frame, g.var(11), slots, altura, g.actor(3)['room'],
                                    g.actor(4)['pose'], g.b(0x456a+400), g.var(293),
                                    hashlib.sha256(im.tobytes()).hexdigest()))
        # LS 210 en 0E0C, antes de la respuesta en 0E78 o 0EB0.
        if any(n == 210 and 0xe0a <= pc <= 0xeed for i, n, pc in slots):
            im = g.a.rgb().crop((0, 0, 320, 42))
            self.letrero.append((g.frame, g.var(11), g.speech,
                                 hashlib.sha256(im.tobytes()).hexdigest()))

    def visita(self):
        g = self.g
        self.iniciar()
        jugar(g, self.marca)
        otis(g, self.marca)
        self.terminar('recorrido')
        comprobar(g.room == 85 and g.bit(76) and g.bit(476) and g.bit(532) and not g.bit(477),
                  ('salida sin pacto', g.status()))
        for sala_id, n in [(36, 202), (53, 208), (23, 200), (31, 67), (41, 215)]:
            print('LF', sala_id, 'guion', n, tramos(self.estados, sala_id, n))
        for primer, ultimo in [('despacho', 'primer_robo'), ('despacho_lima', 'segundo_robo')]:
            desde, hasta = self.marcas[primer], self.marcas[ultimo]
            muestras = [p for p in self.sonido if desde < p[0] <= hasta]
            print(primer, len(muestras), 'cuadros,', sum(p[1] for p in muestras),
                  'muestras estéreo,', sum(bool(p[2] or p[3]) for p in muestras), 'con señal')
        salida_grog(self)

    def vision(self, clase, demora, final):
        g = self.g
        self.iniciar(esfera=True)
        g.click(25, 148, after=demora)
        self.terminar(clase)
        comprobar((g.var(293), g.hero, g.control) == (final, (200, 107), (1, 1)), g.status())
        for n in (203, 204, 207, 208):
            print(clase, n, tramos(self.estados, 29, n))
        print(clase, len(self.esfera), 'cuadros activos,', len(self.colores), 'cambios')
        # Solo los pares completos. Hay barridos de tres colores al restaurar la tinta 0.
        completas = [p for f, p in self.colores if len(p) == 2]
        comprobar(len(completas) == (24 if clase == 'regreso' else 20), (clase, completas))
        azul = [(0, 0, 0), (0, 0, 170), (85, 85, 255), (0, 170, 170)]
        verde = [(0, 0, 0), (0, 170, 0), (85, 255, 85), (255, 255, 255)]

        def paleta(c):
            return [sorted((c[i], c[j])) for i, j in [(0, 1), (1, 2), (2, 3), (0, 1)]]

        objetivo = (paleta(verde) if clase == 'regreso' else []) + 4*paleta(azul) + paleta(verde)
        comprobar(completas == objetivo, (clase, completas))

def salida_grog(r):
    secuencia = [v for v in r.estados if v[2] == 31 and any(s[2] == 67 for s in v[8])]
    voces = [s for s, _ in groupby(v[5] for v in secuencia) if s]
    print('SC 67', len(secuencia), 'muestras y', len(voces), 'mensajes',
          'al regresar al mapa', [r.g.bit(n) for n in (76, 476, 477, 532)])
    comprobar(len(voces) == (11 if r.g.bit(477) else 6), voces)


def pacto(r):
    g = r.g
    r.iniciar()
    pueblo(g)
    calle(g)
    alta(g)
    carcel(g)
    g.click(60, 174)
    g.click(54, 91, after=1301)
    g.click(58, 156, after=2101)
    g.click(58, 156, after=2178)
    comprobar(g.bit(477) and not g.bit(532), ('pacto', g.status()))
    g.click(265, 93, after=591)
    g.world(671, 131, after=551)
    g.world(773, 114, after=605)
    muelle(g)
    mapa(g)
    r.marca('mapa_pacto')
    otis(g, r.marca)
    r.terminar('acuerdo')
    comprobar(g.room == 85 and g.bit(477), ('regreso al mapa', g.status()))
    salida_grog(r)


def perros(r):
    g = r.g
    sala(g, 36)
    r.iniciar()
    g.click(60, 182)
    objeto(g, 331)
    g.click(90, 125, after=347)
    r.marca('bocado')
    g.step(720)
    r.marca('sinflor')
    r.terminar('sin_petalo')
    grupos = tramos(r.estados, 36, 202)
    print(grupos)
    comprobar(len(grupos) >= 2 and len(grupos[-1][0]) == 5, grupos)


def presentacion(g, marca):
    pueblo(g)
    g.step(1)
    calle(g)
    g.world(164, 74, after=911)
    sala(g, 34)
    carcel(g)
    g.click(66, 174)
    g.click(54, 91, after=1762)
    g.click(265, 93, after=438)
    g.world(671, 107, True, after=545)
    sala(g, 30)
    g.click(60, 174)
    g.click(289, 107, after=865)
    g.click(72, 156, after=2566)
    if g.actor(11)['room'] != 30:
        g.key('u', after=21)
        g.click(267, 115, after=1723)
        g.click(72, 156, after=2565)
    marca('menta_sin_robo')
    g.click(32, 164, after=715)
    for primero, segundo in ((540, 585), (329, 521)):
        if g.room != 30:
            break
        g.key('o', after=21)
        g.click(69, 102, after=primero)
        g.click(69, 102, after=segundo)
    carcel(g)
    g.click(60, 182)
    objeto(g, 409)
    g.click(54, 91, after=1629)
    marca('conversacion_carcel')
    g.click(86, 156, after=3290)
    marca('pregunta_sheriff')


def sheriff(r):
    g = r.g
    r.iniciar()
    presentacion(g, r.marca)
    r.terminar('declaracion')
    for n in range(4):
        g.restore(r.destino('pregunta_sheriff'))
        r.iniciar()
        g.click(22, 148 + 8*n, after=4206)
        r.marca('respuesta_' + str(n))
        r.terminar('declaracion_' + str(n))
        bits = [g.bit(i) for i in (481, 478, 93)]
        comprobar(g.room == 31 and bits == [1, 1, 1] and puesto(g, 209) < 0, (n, g.status()))
        ultimo = max(i for i, estado in enumerate(r.estados)
                     if any(s[2] == 209 for s in estado[8]))
        primer_control = next(estado for estado in r.estados[ultimo+1:] if estado[4] == (1, 1))
        print(n, tramos(r.estados, 31, 209), bits, 'control en', primer_control[0])


def paseo(r):
    """Conseguir el ídolo sin recibir la explicación de los jefes."""
    from ruta_vga_inicio import jugar as circo
    from ruta_vga_otis import dos_robos

    g = r.g
    sala(g, 28)
    comprobar(not g.var(199), 'Usar una entrada al bar anterior a las tres pruebas')
    circo(g, r.marca, desde_bar_sin_charla=True)
    for x, y, destino in ((70, 87, 218), (144, 40, 215)):
        g.click(x, y)
        g.wait(lambda: g.room in (destino, 49), 2100, 7).step(120)
        if g.room == 49:
            from ruta_vga_pueblo import _viajar
            _viajar(g, x, y, destino)
        g.wait(lambda: g.room == destino and g.control[1] and not g.actor(1)['moving'], 1000, 7).step(30)
    g.key('p', after=25).click(272, 120, after=585)
    comprobar(670 in g.inventory, ('pétalo', g.status()))
    g.click(308, 72, after=438)
    sala(g, 218)
    g.click(308, 72, after=672)
    sala(g, 85)
    r.marca('flor')
    dos_robos(g, r.marca)
    comprobar(not g.var(199) and 884 in g.owned(), ('paseo', g.status()))
    print('Segunda entrada al vestíbulo', g.frame, 'Var[199]', g.var(199))


def elaine(r):
    """Cuatro elecciones por menú, sin cortar el diálogo ni los parpadeos."""
    g = r.g
    conocida = bool(g.var(199))
    for n in (range(4) if conocida else (3,)):
        g.restore(r.destino('inicio'))
        sala(g, 53)
        r.iniciar(fin_de_ciclo=True)
        g.step(45)
        g.click(74, 148+8*n, after=3150)
        for ronda in range(3):
            g.wait(lambda: g.room == 23 and g.control == (1, 1), 4000, 7)
            g.step(35)
            comprobar(puesto(g, 116) >= 0, ('menú', n, ronda, g.status()))
            r.marca(f'eleccion_{n}_{ronda}')
            g.click(10, 148+8*n, after=105)
        g.wait(lambda: g.room == 53 and g.control == (1, 1), 6500, 7)
        g.step(21)
        r.marca(f'regreso_{n}')
        r.terminar(f'retrato_{n}')
        ojos = tramos(r.estados, 23, 200)
        comprobar(len(ojos) == 7 and all(huecos == (1,) for huecos, _ in ojos), ojos)
        comprobar(g.hero == (365, 131), ('regreso', n, g.hero))
        vistas = [v for v in r.estados if v[2] == 23 and v[5] and any(s[2] == 14 for s in v[8])]
        frases = [t for t, _ in groupby(v[5] for v in vistas)]
        comprobar(len(frases) == 3, (n, frases))
        def estado(v):
            return next((s[1] for s in v[8] if s[2] == 156), 0)
        inicio = next(i for i, v in enumerate(r.estados) if v[2] == 23)
        llegada = next(i for i, v in enumerate(r.estados) if estado(v) == 130)
        comprobar(any(v[5].startswith('¡Ja!') for v in r.estados[:llegada]), ('risa', n))
        if n == 3:
            texto = 'jefes piratas' if conocida else 'pasear'
            comprobar(any(texto in v[5] for v in r.estados[:llegada]), ('defensa', texto))
        comprobar(all(estado(v) == 130 for v in r.estados[llegada:inicio]), ('llegada', n))
        comprobar(all(estado(v) == 2 for v in r.estados[inicio:]), ('retrato', n))
        print('Suspensión de SC 156', inicio-llegada, 'tres respuestas', frases)
        print('Elección', n, 'parpadeos', ojos, 'regreso', g.hero)


def jarra(r):
    """Usar la misma jarra en las dos celdas, sin la marca de Dar."""
    g = r.g
    for caso, x in [('rata', 178), ('otis', 54)]:
        g.restore(r.destino('inicio'))
        sala(g, 31)
        r.iniciar(fin_de_ciclo=True)
        g.key('u', after=12)
        vaso(g, 375)
        g.click(x, 94, after=5600)
        r.terminar(caso)
        rata = caso == 'rata'
        comprobar(g.hero == ((194, 120) if rata else (125, 136)), g.status())
        comprobar(375 not in g.owned() and not g.bit(532) and g.bit(476), g.status())
        comprobar(g.bit(76) == int(not rata) and g.actor(2)['room'] == (0 if rata else 31), g.status())
        comprobar(bool(tramos(r.estados, 31, 208)) == (not rata), caso)
        print(caso, g.hero, 'SC 67', tramos(r.estados, 31, 67), 'LS 208', tramos(r.estados, 31, 208))


def iglesia(r, sonda):
    g = r.g
    g.world(540, 93, after=532)
    if g.room == 34 and g.b(0x456a+447) == 15:
        g.key('o', after=21)
        g.world(540, 93, after=370)
    if g.room == 34:
        g.world(540, 93, after=561)
    g.step(1)
    sala(g, 78)
    comprobar(g.var(78) == 103 and g.hero == (145, 142), ('entrada iglesia', g.status()))
    ranuras = {n: (i, bandera) for i, bandera, _, n, _ in g.slots()}
    comprobar(ranuras[156] == (2, 2) and ranuras[200] == (3, 2), ranuras)
    traza = []

    def medir(g):
        s = g.read()

        def u(i, n=2):
            return int.from_bytes(s[i:i+n], 'little')

        encendidas = sum(1 << i for i in range(8) if s[0x456a+829+i] & 16)
        traza.append((g.frame, u(0x7746), u(0x544c, 4), u(0x5564, 4), encendidas))

    g.observers.append(medir)
    g.a.audio_sink = r.audio
    g.step(1810)
    g.observers.remove(medir)
    g.a.audio_sink = None
    r.guardar('iglesia', dict(cuadros=traza, picos=r.sonido))
    grupos = [list(filas) for _, filas in groupby(traza, key=lambda a: a[1])]
    muestra = [filas[-2] for filas in grupos if len(filas) >= 2][:241]
    comprobar(len(muestra) == 241 and any(v[2] or v[3] for v in r.sonido), 'captura de iglesia')
    print('LF 78, AD 103, SC 156 y LS 200. Estado inicial', muestra[0])
    if sonda:
        orden = [str(sonda.resolve()), '--iglesia', *map(str, muestra[0][2:])]
        lineas = subprocess.check_output(orden).splitlines()
        cambio = 0
        for observado, linea in zip(muestra[1:], lineas, strict=True):
            primero, segundo, mascara, inversa = map(int, linea.split())
            comprobar(observado[2:] == (primero, segundo, mascara), ('luz', observado, linea))
            cambio += int(inversa != mascara)
        print(len(lineas), 'máscaras iguales.', cambio, 'diferencias con el orden inverso.')


def callejon(r, adivina=False, templo=False, sonda=None):
    g = r.g
    g.step(700)
    g.click(67, 126, after=1101)
    for _ in range(5):
        if g.room == 49:
            g.click(46, 172, after=619)
        if g.room == 85:
            g.click(67, 126, after=1180)
        if g.room == 33:
            break
    calle(g)
    if adivina:
        g.world(219, 70, True, after=702)
        if g.room == 35:
            g.world(219, 70, after=540)
        sala(g, 29)
        g.world(290, 116, after=1500)
        g.click(25, 156, after=2450)
        r.vision('primera', 6200, 1)
        return
    g.world(164, 74, after=951)
    comprobar(not g.bit(481), 'Se necesita una partida sin pasar por el callejón')
    sala(g, 34)
    if templo:
        iglesia(r, sonda)
        return
    r.iniciar()
    g.world(487, 100, after=410)
    g.world(385, 101, after=981)
    for i in range(3):
        g.click(314, 112, after=472)
        if g.camera >= 460 or g.room != 34:
            break
    r.terminar('llamada')
    for palabra, grupo in groupby(r.estados, lambda v: v[5]):
        if palabra:
            print(palabra, [(v[0], v[3]) for v in grupo])


def esfera(r):
    g = r.g
    sala(g, 29)
    comprobar(g.var(195) == 3 and g.var(293) == 0, g.status())
    g.world(290, 116, after=2607)
    for _ in range(2):
        g.click(25, 156, after=2451)
    r.marca('antes_de_vision')
    r.vision('completa', 12211, 2)
    for ciclo in range(24):
        g.restore(r.destino('antes_de_vision'))
        g.click(25, 148, after=344)
        g.wait(lambda: puesto(g, 203) > 0, 1400, 1)
        r.iniciar(esfera=True, fin_de_ciclo=True)
        for _ in range(ciclo):
            inicio = g.var(11)
            g.wait(lambda: g.var(11) != inicio, 60, 1)
        g.key(27, after=1234)
        r.terminar('escape_%02d' % ciclo)
        comprobar(g.var(293) == 1 and g.hero == (200, 107), (ciclo, g.status()))
        if ciclo == 6:
            r.marca('tras_escapar')
    g.restore(r.destino('tras_escapar'))
    g.world(290, 116, after=1080)
    r.vision('regreso', 9200, 2)


def retorno(r):
    """Repetir la interrupción antes, durante y después de «¡Socorro!»."""
    g = r.g
    sala(g, 29)
    comprobar(g.var(195) == 3 and g.var(293) == 1, g.status())
    g.world(290, 116, after=1080)
    g.click(25, 148, after=48)
    puntos = (0xdb9, 0xdbc, 0xddd, 0xe0a, 0xeed, 0xef6, 0xf51)
    for pc in puntos:
        g.wait(lambda: puesto(g, 210) == pc, 1600, 1)
        r.marca(f'antes_{pc:x}')
    for pc in puntos:
        for ciclo in range(24 if pc == 0xef6 else 1):
            g.restore(r.destino(f'antes_{pc:x}'))
            r.iniciar(esfera=True, fin_de_ciclo=True)
            for _ in range(ciclo):
                inicio = g.var(11)
                g.wait(lambda: g.var(11) != inicio, 60, 1)
            g.key(27, after=1260)
            # El cursor se apaga durante algunos refrescos. Tomar ambos
            # indicadores y la posición en una misma lectura de la RAM.
            def fin():
                s = g.read()

                def w(i):
                    return int.from_bytes(s[i:i+2], 'little')

                return w(0x7730+2*293), s[0x5be7+3], (w(0x3d1c), w(0x3d90)), (s[0x3235], s[0x4e06])

            for _ in range(60):
                resultado = fin()
                if resultado[-1] == (1, 1):
                    break
                g.step(1)
            antes = pc <= 0xddd
            esperado = (2 if antes else 0, 0 if antes else 29, (200, 107), (1, 1))
            r.terminar(f'retorno_{pc:x}_{ciclo:02}')
            comprobar(resultado == esperado, (hex(pc), ciclo, resultado))
            descenso = tramos(r.estados, 29, 204)
            comprobar(bool(descenso) == antes, (hex(pc), ciclo, descenso))
            if pc == 0xef6:
                # La interrupción termina el diálogo. LS 203 sigue su marcha
                # hasta la elevación final de los actores 4 y 12.
                comprobar(r.esfera[-1][3:6] == ([0, 25], 29, 7), (ciclo, r.esfera[-1]))
            print(hex(pc), ciclo, resultado, tramos(r.estados, 29, 203), descenso)


def guardado_agua(r):
    """F5 mientras hablan Nick y su compañero. La copia de juego es temporal."""
    from guardado_vga import cargar, grabar
    g = r.g
    sala(g, 42)
    g.step(6633)
    comprobar(g.hero == (150, 128) and 'Nick' in g.speech, ('primera frase', g.status()))
    cuadros = []

    def medir(g):
        s = g.read()

        def u(i, n=2):
            return int.from_bytes(s[i:i+n], 'little')

        actores = [(u(0x3d1a+2*i), u(0x3d8e+2*i)) for i in range(3, 8)]
        texto = s[0x2fd2:0x30d1].partition(b'\0')[0].decode('cp850') if u(0x7736) else ''
        cuadros.append((g.frame, u(0x7746), (u(0x3d1c), u(0x3d90)), texto,
                        (u(0x544c,4), u(0x5564,4)), u(0x6066+11*4), actores,
                        g.a.rgb().getpixel((0, 19))))

    g.observers.append(medir)
    medir(g)
    tamano = grabar(g, 3).stat().st_size
    g.click(175, 128, after=3390)
    comprobar(g.hero == (175, 128) and g.actor(6)['x'] == 355, ('control negativo', g.status()))
    cargar(g, 3)
    g.observers.remove(medir)
    traza = [grupo[max(0, len(grupo)-2)] for _, filas in groupby(cuadros, key=lambda a: a[1])
             for grupo in [list(filas)]]
    r.guardar('guardado', traza)
    vuelta = next(i for i, fila in enumerate(traza) if i and fila[1] < traza[i-1][1])
    previo = next(i for i, fila in enumerate(traza[:vuelta]) if fila[1] == traza[vuelta][1])
    # La actualización de la sala no restaura a la vez el texto y los actores.
    # Se coteja el primer turno completo después del menú y de la recarga.
    antes, despues = traza[previo+1], traza[vuelta+1]
    comprobar(antes[2:] == despues[2:] and despues[2] == (150, 128), ('turno tras F5', antes, despues))
    comprobar(despues[6][-2:] == [(170, 26), (190, 26)] and 'Nick' in despues[3], despues)
    print('F5 en LF 42', tamano, 'bytes, aire', despues[5], 'azar', despues[4],
          'borde antes y después', traza[0][-1], despues[-1])

    # Mirar el ídolo durante el último segundo anterior a la advertencia.
    g.restore(r.destino('inicio'))
    g.step(33800)
    g.wait(lambda: 0 < g.w(0x6066+11*4) <= 110, 1500, 1)
    textos = []

    def frase(g):
        if not textos or g.speech != textos[-1][2]:
            textos.append((g.frame, g.w(0x6066+11*4), g.speech, g.actor(1)['pose']))

    g.observers.append(frase)
    g.key('l', after=21)
    g.click(127, 120, after=720)
    g.observers.remove(frase)
    r.guardar('aviso', textos)
    visibles = [t for t in textos if t[2]]
    comprobar(len(visibles) == 2 and 'tope de puerta' in visibles[0][2]
              and 'respirar' in visibles[1][2] and visibles[1][1] == 0, ('aviso', textos))
    print('El aviso sustituye la descripción en', visibles[1][0]-visibles[0][0], 'refrescos')


def escalera(r):
    """Comparar la escalada de LF 42 y la reaparición de LF 83 sin saltos."""
    g = r.g
    sala(g, 42)
    traza = []

    def medir(g):
        s = g.read()

        def w(i):
            return int.from_bytes(s[i:i+2], 'little')

        traza.append((g.frame, w(0x7746), w(0x7738), w(0x3d1c), w(0x3d90),
                      s[0x4e25], s[0x7673], s[0x3d35], s[0x5be8], s[0x6054]))

    g.observers.append(medir)
    g.key('p', after=21)
    g.click(127, 120, after=1300)
    g.observers.remove(medir)
    r.guardar('escalera', traza)
    pasos = [list(grupo)[-1] for _, grupo in groupby(traza, key=lambda a: a[1])]
    for traje, sala_id, x, y, cara, cantidad in ((35, 42, 297, 128, 3, 8), (66, 83, 242, 152, 0, 4)):
        vistos = [fila for fila in pasos if fila[7] == traje]
        esperado = (sala_id, x, y, cara, 6, traje, sala_id, 130)
        comprobar(len(vistos) == cantidad and all(v[2:] == esperado for v in vistos),
                  ('traje', traje, vistos))
        print('Traje', traje, len(vistos), 'ciclos en', x, y)
    final = next(v for v in pasos if v[7] == 1 and v[8] == 83)
    comprobar(final[3:5] == (245, 121), ('final', final))


def contrastar_video(registro, ciclos, originales, cursores, ruta):
    """Contrastar los píxeles de la escena de LF 42 a igual reloj."""
    muestras = []
    total = cursor = borde = errores = 0
    with ruta.open('rb') as src:
        for t, original, (x, y) in zip(ciclos, originales, cursores, strict=True):
            cuadro = np.fromfile(src, dtype=np.uint8, count=320*144*3).reshape((144, 320, 3))
            dif = (cuadro != original).any(axis=2)
            total += dif.size
            # El cursor en cruz cruza la franja baja del fondo de 144 líneas.
            # Solo se cuentan los tres tonos del trazo en su posición leída.
            inicio = max(y-7, 0)
            fin = min(y+8, 144)
            if 0 <= x < 320 and inicio < fin:
                trazo = original[inicio:fin, x]
                punta = (trazo == trazo[:, :1]).all(axis=1) & np.isin(trazo[:, 0], (85, 170, 255))
                cursor += np.count_nonzero(dif[inicio:fin, x] & punta)
                dif[inicio:fin, x] &= ~punta
            # El primer píxel de cada fila también tiene que coincidir.
            lateral = np.flatnonzero(dif[:, 0]).tolist()
            borde += len(lateral)
            n = int(dif.sum())
            errores += n
            muestras.append([t, lateral, n])
        comprobar(not src.read(1), 'imágenes de sobra')
    registro.guardar('diferencias', muestras)
    print(total, 'píxeles de LF 42,', cursor, 'de cursor,', borde, 'distintos en X=0 y',
          errores, 'diferencias totales sin cursor')
    comprobar(not errores, ('vídeo LF 42', [m for m in muestras if m[2]][:5]))


def contrastar_paseo_libre(muestra, fijo, primera, charla):
    """Separar la salida de los dos figurantes de los sorteos de los peces."""
    for j, indice, origen, destino in ((3, 14, 170, 355), (4, 21, 190, -25)):
        real = [v[4][j][:3] for v in muestra]
        isla = [v[indice:indice+3] for v in fijo]

        def salida(filas):
            return next(i for i in range(charla, len(filas)) if filas[i][0] != origen)

        a, b = salida(real), salida(isla)
        comprobar(real[primera:min(a, b)] == isla[primera:min(a, b)],
                  ('entrada y espera del actor', j+3))
        # La trayectoria de salida se compara desde el primer paso de
        # cada marcha. Los instantes de ese paso se informan por separado.
        def marcha(filas, inicio):
            fin = next(i for i in range(inicio, len(filas)) if filas[i][0] == destino)
            return filas[inicio:fin+1]

        comprobar(marcha(real, a) == marcha(isla, b), ('salida del actor', j+3, a, b))
        print('Paseante', j+3, 'primer paso al irse, original e Isla', a, b)


def agotar(r, sonda, aire=False):
    """Una lectura atómica por cuadro durante la inactividad bajo el muelle."""
    g = r.g
    sala(g, 42)
    cuadros = []
    if aire:
        ciclos = [*range(4700, 4860), *range(5390, 5406), *range(5691, 5706),
                  *range(5840, 5861), *range(5990, 6140)]
    else:
        ciclos = [*range(179), *range(889, 1349)]
    elegidos = set(ciclos)
    fotos = []
    raton = []
    ciclo = -1
    refresco = 0

    def observar(g):
        nonlocal ciclo, refresco
        s = g.read()

        def u(i, n=2):
            return int.from_bytes(s[i:i+n], 'little')

        def coord(i):
            return int.from_bytes(s[i:i+2], 'little', signed=True)

        if not cuadros or cuadros[-1][1] != u(0x7746):
            ciclo += 1
            refresco = 0
        # La imagen del ciclo anterior queda estable en el cuarto refresco.
        if sonda and ciclo-1 in elegidos and refresco == 3:
            fotos.append(np.asarray(g.a.rgb().crop((0, 0, 320, 144))))
            raton.append((u(0x3d74), u(0x3eaa)))
        refresco += 1
        actores = [[coord(0x3d1a+2*n), coord(0x3d8e+2*n), s[0x4e24+n],
                    s[0x7672+n], s[0x5be7+n]] for n in range(3, 8)]
        fila = (g.frame, u(0x7746), u(0x544c, 4), u(0x5564, 4), actores, u(0x5978), u(0x7762))
        if aire:
            # Paleta local del traje 38, elevación del actor y PC de LS 205.
            fila += (s[0x557a+4], s[0x557a+12], coord(0x2080), u(0x6002+4*11))
        cuadros.append(fila)

    observar(g)
    g.observers.append(observar)
    g.step(44000)
    g.observers.remove(observar)
    r.guardar('aire' if aire else 'agua', cuadros)
    # En el primer cuadro de un ciclo las ranuras pueden estar a medio ejecutar.
    # El último a veces coincide con el comienzo del ciclo siguiente. Se elige
    # siempre el penúltimo, sin consultar el resultado del motor.
    grupos = [list(filas) for _, filas in groupby(cuadros, key=lambda v: v[1])]
    limite = 6140 if aire else 6006
    comprobar(len(grupos) >= limite and min(map(len, grupos[:limite])) >= 2, 'muestreo de VAR 11')
    muestra = [filas[-2] for filas in grupos[:limite]]
    semillas = cuadros[0][2:4]
    deltas = [(b[1]-a[1]) % 65536 for a, b in zip(muestra, muestra[1:])]
    print('Semillas iniciales', semillas, 'estados de fauna', len(muestra))
    print('Pulsos en unidades de VAR 11', sorted(Counter(deltas).items()))
    if not sonda:
        return

    def trazar(video=None):
        cmd = [str(sonda.resolve()), *map(str, semillas)]
        if video:
            cmd.extend(('--aire' if aire else '--pulsos', str(video)))
        datos = subprocess.check_output(cmd, input=' '.join(map(str, deltas)).encode())
        return [list(map(int, linea.split())) for linea in datos.splitlines()]

    def mar(fila):
        actores = fila[4]
        return actores[0][:4] + actores[1][:4] + actores[2][:3]

    # Diferenciar la reproducción con reloj fijo de la comparación a igual reloj.
    fijo = trazar()
    # Se aplica el intervalo limitado de entrada. Antes de que comience
    # la charla no hay retardos adicionales de impresión.
    primera = next(i for i, v in enumerate(muestra) if v[4][3][4] == 42)
    charla = next(i for i, v in enumerate(muestra) if v[5])
    for i, v in enumerate(muestra[:charla+1]):
        comprobar([*v[2:4], *mar(v)] == fijo[i][1:14], ('entrada', i, v, fijo[i]))
        if i >= primera:
            for j, indice in ((3, 14), (4, 21)):
                comprobar(v[4][j][:3] == fijo[i][indice:indice+3], ('primer paseo', i, j))
    comprobar(primera == 899 and charla == 924, ('inicio de LS 208', primera, charla))
    print('Reloj del motor, primer paseo y charla', primera, charla)
    contrastar_paseo_libre(muestra, fijo, primera, charla)
    print('Primera diferencia después de presentar la sala en la semilla y en la fauna',
          next((i for i, v in enumerate(muestra[:len(fijo)]) if list(v[2:4]) != fijo[i][1:3]), None),
          next((i for i, v in enumerate(muestra[:len(fijo)]) if mar(v) != fijo[i][3:14]), None))
    salida = g.path(r.destino('video.npz'))
    np.savez_compressed(salida, ciclos=ciclos, raton=raton, fotos=fotos)
    with TemporaryDirectory(dir=salida.parent) as tmp:
        video = Path(tmp)/'isla.rgb'
        medido = trazar(video)
        contrastar_video(r, ciclos, fotos, raton, video)
    n = voz = 0
    for i, (v, propio) in enumerate(zip(muestra, medido, strict=True)):
        comparar = [i, *v[2:4], *mar(v)]
        comprobar(comparar == propio[:14], ('mar', i, comparar, propio[:14]))
        if aire:
            comprobar(list(v[7:10]) == propio[36:39], ('paleta y elevación', i, v[7:10], propio[36:39]))
            if i > 1400:
                comprobar((v[5]+5)//6*3 == propio[33], ('aviso', i, v[5], propio[33]))
        for actor, indice in ((v[4][3], 14), (v[4][4], 21)):
            if actor[4] == 42:
                comprobar(actor[:3] == propio[indice:indice+3],
                          ('paseante', i, indice, actor[:3], propio[indice:indice+3]))
                # Tras la marcha se quedan en la sala, fuera de pantalla.
                n += int(0 <= actor[0] < 320)
        if 890 <= i < 1400:
            reloj = (v[5]+5)//6*3
            comprobar(reloj == propio[35], ('voz', i, reloj, propio[35]))
            voz += int(reloj > 0)
    print('A igual reloj coinciden', len(muestra), 'estados,', n, 'posiciones en pantalla y',
          voz, 'ciclos de voz activa')
    if aire:
        print('LS 205. Aviso, tres colores, ahogo y flotación',
              [next(i for i, v in enumerate(muestra) if v[10] == pc)
               for pc in (0x4a, 0x58, 0x63, 0x6e, 0x83, 0x184)])


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('caso', choices=('guardado_agua', 'recorrido', 'pacto', 'perros', 'sheriff', 'callejon',
                                         'esfera', 'primera', 'agua', 'aire', 'escalera', 'iglesia', 'credito', 'elaine',
                                         'retorno', 'jarra', 'paseo'))
    parser.add_argument('inicio', type=Path)
    parser.add_argument('--salida', type=Path, default=ROOT/'build/vga-pueblo')
    parser.add_argument('--sonda', type=Path)
    args = parser.parse_args()
    with Partida(files=ROOT/'MONKEY', out=args.salida) as g:
        r = Registro(g, args.caso)
        punto = r.destino('inicio')
        copia = g.path(punto + '.estado')
        if args.inicio.resolve() != copia:
            shutil.copyfile(args.inicio, copia)
        g.restore(punto)
        if args.caso == 'recorrido':
            r.visita()
        elif args.caso == 'primera':
            callejon(r, adivina=True)
        elif args.caso in ('agua', 'aire'):
            agotar(r, args.sonda, args.caso == 'aire')
        elif args.caso == 'iglesia':
            callejon(r, templo=True, sonda=args.sonda)
        elif args.caso == 'credito':
            pagare(g, r.marca)
        else:
            dict(guardado_agua=guardado_agua, pacto=pacto, perros=perros, sheriff=sheriff, escalera=escalera, elaine=elaine, callejon=callejon,
                 retorno=retorno, jarra=jarra, paseo=paseo,
                 esfera=esfera)[args.caso](r)


if __name__ == '__main__':
    main()
