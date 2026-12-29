"""SC 104, LF 87, LF 98 y LS 202 de la primera llegada a la playa VGA."""

import argparse
from collections import Counter
import json
from pathlib import Path
import subprocess

from partida_vga import Partida


def ranura(g, n):
    return next((s[4] for s in g.slots() if s[2] == 2 and s[3] == n), -1)


def capturar(g):
    g.restore("canon_disparo")
    ciclos = {}

    def observar(g):
        reloj = g.var(11)
        a = g.actor(1)
        p = ranura(g, 202)
        id_actor = 1
        if g.room == 20 and p >= 0:
            id_actor = 2 if p < 0xEC else 7
        invitado = g.actor(id_actor)
        muestra = (g.room, g.camera, id_actor, invitado["x"], invitado["y"],
                   invitado["face"], invitado["pose"], invitado["moving"],
                   p, ranura(g, 104), ranura(g, 201), g.control[1],
                   g.var(32), g.speech, g.w(0x5978), a["suit"], a["pose"],
                   g.w(0x38C4), g.var(83), g.b(0x5B18 + g.var(83)) & 127,
                   g.b(0x5B18 + 29) & 127, g.b(0x5B18 + 30) & 127)
        ciclos.setdefault(reloj, Counter())[muestra] += 1

    observar(g)
    g.observers.append(observar)
    try:
        g.wait(lambda: g.room == 20 and g.var(32) == 201 and g.control[1] and not g.var(3), 8000)
        g.step(26)
        g.click(160, 100, after=15)
        g.wait(lambda: g.var(32) == 4 and g.control[1], 500)
        g.step(15)
    finally:
        g.observers.remove(observar)
    # La interrupción del núcleo cae a veces a mitad de una actualización.
    # Se conserva la distribución de lecturas, incluida la candidata minoritaria.
    return [[reloj, c.most_common()] for reloj, c in ciclos.items()]


def saltos(g):
    g.restore("canon_disparo")
    muestras = []

    def anotar():
        muestras.append([g.room, g.var(11), g.var(32), g.control[1],
                         g.actor(1)["suit"], g.actor(1)["pose"],
                         ranura(g, 104), ranura(g, 201), ranura(g, 202)])

    for sala, guion, pc in ((87, 104, 0xD6), (98, 104, 0xEA), (20, 202, 0x22), (20, 202, 0xEC)):
        g.wait(lambda: g.room == sala and g.control[0] and ranura(g, guion) == pc, 4000)
        g.step(15)
        anotar()
        g.key(27, after=14)
    g.wait(lambda: g.control[1] and g.var(32) == 201, 1400)
    anotar()
    g.step(40)
    g.click(160, 100, after=16)
    anotar()
    inicio = g.var(11)
    g.key(27, after=15)
    anotar()
    if g.control[1] or g.var(32) != 201 or g.actor(1)["pose"] != 7:
        raise AssertionError(("Escape durante la incorporación", inicio, muestras))
    g.wait(lambda: g.var(32) == 4 and g.control[1], 340)
    anotar()
    return muestras


def leer(captura):
    def buscar(condicion):
        return next(i for i, (_, mediciones) in enumerate(captura) if any(condicion(m) for m, _ in mediciones))

    mar = buscar(lambda m: m[0] == 87 and m[9] == 0xD6)
    titulo = buscar(lambda m: m[0] == 98 and m[9] == 0xEA)
    playa = buscar(lambda m: m[0] == 20 and m[8] == 0x22)
    libre = buscar(lambda m: m[0] == 20 and m[12] == 201 and m[11])
    levantarse = buscar(lambda m: m[0] == 20 and m[10] == 0x0E)
    andando = buscar(lambda m: m[0] == 20 and m[12] == 4 and m[11])
    if andando - levantarse != 20:
        raise AssertionError(("LS 201", andando, levantarse))

    filas = []
    anterior = -1
    pagina = 0
    demora = 0
    for i in range(mar, libre + 1):
        grupo = [m for m, _ in captura[i][1]]
        if i < titulo:
            m = next(z for z in grupo if z[0] == 87 and z[9] == 0xD6)
            filas.append([87, m[1], 1, *m[3:6], 0, m[17], ""])
        elif i < playa:
            m = next(z for z in grupo if z[0] == 98 and z[9] == 0xEA)
            filas.append([98, m[1], 0, 0, 0, 0, 0, 0, ""])
        elif i < libre:
            m = next(z for z in grupo if z[0] == 20 and z[8] >= 0x22)
            pc = m[8]
            if pc == anterior and demora <= 12 and "\u00a0\x03" in m[13]:
                # En un salto de página la lectura modal puede quedar en
                # el último fotograma de la anterior. La recarga del contador
                # se produce al imprimir cada carácter, dentro del mismo ciclo.
                m = max((z for z in grupo if z[8] == pc and z[13] == m[13]),
                        key=lambda z: z[14])
            textos = m[13].strip().split("\u00a0\x03")
            # Las tres intervenciones con pausa tienen dos páginas. Al
            # componer la segunda, el intérprete actualiza el contador
            # varias veces antes de terminar de imprimir la línea.
            if pc != anterior:
                pagina = 0
            elif len(textos) == 2 and demora <= 12 and m[14] > demora + 12:
                pagina = 1
            texto = textos[pagina] if len(textos) == 2 else textos[0]
            gesto = m[6]
            filas.append([20, m[1], *m[2:6], gesto, 0, texto])
            anterior, demora = pc, m[14]
        else:
            m = next(z for z in grupo if z[0] == 20 and z[11])
            filas.append([20, m[1], 0, 0, 0, 0, 0, 0, ""])
    return filas, [mar, titulo, playa, libre, levantarse, andando]


def nativo(exe):
    filas = []
    for linea in subprocess.check_output([exe.resolve()], text=True).splitlines():
        datos = list(map(int, linea.split()))
        filas.append([*datos[:8], "".join(map(chr, datos[8:]))])
    return filas


def voces(g):
    resultados = []
    g.restore("playa_herman")
    g.wait(lambda: ranura(g, 202) == 0x119 and bool(g.speech), 3000)
    g.snapshot("mar_primera_frase")
    for orden in ("esperar", "izquierdo", "derecho", "escape"):
        g.restore("mar_primera_frase")
        inicio = g.var(11)
        if orden == "escape":
            g.key(27, after=15)
            if ranura(g, 202) != -1 or not g.control[1]:
                raise AssertionError("Escape durante la primera intervención")
        elif orden != "esperar":
            g.click(124, 67, orden == "derecho", after=6)
        g.wait(lambda: not g.speech.strip(), 580)
        resultados.append([orden, (g.var(11) - inicio) & 65535, ranura(g, 202)])
    if len({fila[1] for fila in resultados[:3]}) != 1:
        raise AssertionError(("Duración alterada al pulsar en la playa", resultados))
    return resultados


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--releer", action="store_true", help="Reutilizar la captura privada")
    opt = parser.parse_args()
    carpeta = opt.salida.resolve()
    salida = carpeta / "mar_vuelo_fuente.json"
    if opt.releer:
        captura = json.loads(salida.read_text(encoding="utf-8"))
    else:
        with Partida(out=carpeta, files=Path(__file__).resolve().parents[1] / "MONKEY") as g:
            captura = capturar(g)
            extras = dict(nucleo=g.digest, perfil=g.config, saltos=saltos(g), voces=voces(g))
            salida.write_text(json.dumps(captura, ensure_ascii=False), encoding="utf-8")
            g.path("mar_vuelo_ordenes.json").write_text(json.dumps(extras), encoding="utf-8")
    vga, hitos = leer(captura)
    motor = nativo(opt.exe)
    problemas = [(i, a, b) for i, (a, b) in enumerate(zip(vga, motor)) if a != b]
    bloque = dict(hitos=hitos, filas_original=len(vga), filas_isla=len(motor),
                  diferencias=problemas)
    (carpeta / "mar_vuelo.json").write_text(
        json.dumps(bloque, ensure_ascii=False, indent=2), encoding="utf-8")
    if len(vga) != len(motor) or problemas:
        raise AssertionError((hitos, len(vga), len(motor), problemas[:3]))
    print(len(vga), "muestras iguales", hitos, flush=True)


if __name__ == "__main__":
    main()
