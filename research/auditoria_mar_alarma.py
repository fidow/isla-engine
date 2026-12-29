"""Alarma del camarote de LF 72 a partir de una partida real en la sala.

No se fuerza la semilla. Los tiempos previos a la orden cambian el número de
sorteos de SC 156 y permiten probar las distintas parejas de frases de LS 201.
"""

import argparse
import json
from pathlib import Path
import subprocess

from partida_vga import Partida


def umbral(g):
    # La bandera de entrada aún está activa al cruzar el umbral. Comprobar
    # si la orden siguiente llega a ejecutarse antes de la interrupción.
    filas = []
    for recoger in (False, True):
        for demora in range(8):
            g.restore("camarote_fantasma")
            if recoger:
                g.key("p", after=20)
            x, y = (149, 63) if recoger else (147, 125)
            g.move(x, y).step(20)
            g.world(x, y, after=5)
            g.wait(lambda: g.hero[0] < 180, 140)
            g.step(demora)
            entrada = [recoger, demora, *g.hero, g.control[1]]
            verbos = []

            def observar(g):
                verbos.append(g.var(107))

            g.observers.append(observar)
            try:
                g.key("l", after=25)
            finally:
                g.observers.remove(observar)
            if set(verbos) != {10} or g.control[1]:
                raise AssertionError((entrada, verbos))
            filas.append([*entrada, g.var(107), g.control[1]])
    g.path("mar_alarma_umbral.json").write_text(json.dumps(filas), encoding="utf-8")


def capturar(g, recoger, espera):
    g.restore("camarote_fantasma")
    if recoger:
        g.key("p", after=20)
    x, y = (149, 63) if recoger else (147, 125)
    g.move(x, y).step(espera)
    cuadros = {}

    def observar(g):
        actor, capitan = g.actor(1), g.actor(9)
        texto = g.speech
        cuadros[g.var(11)] = [
            actor["x"], actor["y"], actor["face"], capitan["x"], capitan["y"],
            capitan["face"], g.control[1], g.var(107), g.var(100), *g.rng, texto,
        ]

    observar(g)
    g.observers.append(observar)
    try:
        g.world(x, y, after=5)
        g.wait(lambda: not g.control[1], 230)
        g.wait(lambda: bool(g.speech), 120)
        # Ni el botón principal ni el secundario omiten la primera frase.
        g.click(175, 115, recoger, after=20)
        g.wait(lambda: not g.speech, 600)
        g.wait(lambda: bool(g.speech), 410)
        g.key("l", after=20)
        if g.var(107) != 10 or g.control[1]:
            raise AssertionError("El capitán sigue volviendo")
        g.wait(lambda: g.control[1], 160)
        g.key("l", after=20)
        if g.var(107) != 9 or not g.speech:
            raise AssertionError("Falta Mirar mientras habla el capitán")
        g.wait(lambda: not g.speech, 640)
        g.step(9)
    finally:
        g.observers.remove(observar)
    # La orden llega en distintas partes del ciclo. El primer paso al oeste
    # fija el origen común de los relojes de ambos motores.
    filas = list(cuadros.values())
    salto = next(i for i, fila in enumerate(filas) if fila[0] != 249) - 1
    filas = filas[salto:]
    frases = [i for i in range(1, len(filas)) if filas[i][-1] and not filas[i-1][-1]]
    if len(frases) != 2 or not filas[-1][6] or filas[-1][-1]:
        raise AssertionError((espera, frases, filas[-1]))
    a, b = frases
    vuelta = next(i for i in range(b, len(filas)) if filas[i][6])
    selector = [filas[i][8] for i in frases]
    return dict(pick=recoger, delay=espera, choices=selector, reply=frases, release=vuelta,
                first=filas[10][9:11], records=filas)


def medir(carpeta):
    raiz = Path(__file__).resolve().parents[1]
    parejas = {}
    with Partida(out=carpeta, files=raiz / "MONKEY") as g:
        umbral(g)
        for i in range(125):
            muestra = capturar(g, bool(i % 2), 20 + i * 7)
            pareja = tuple(muestra["choices"])
            if pareja in parejas:
                continue
            parejas[pareja] = muestra
            print(pareja, i, muestra["reply"], muestra["release"], flush=True)
            g.path("mar_alarma_fuente.json").write_text(
                json.dumps(list(parejas.values()), ensure_ascii=False), encoding="utf-8")
            if len(parejas) == 16:
                break
    return list(parejas.values())

def cotejar(filas, exe):
    entradas = "".join(
        f"{i} {int(fila['pick'])} {fila['first'][0]} {fila['first'][1]}\n"
        for i, fila in enumerate(filas))
    trazas = [[] for _ in filas]
    for linea in subprocess.check_output([exe.resolve()], text=True, input=entradas).splitlines():
        indice, ciclo, hx, hy, hd, cx, cy, cd, libre, a, b, *texto = map(int, linea.split())
        traza = trazas[indice]
        if ciclo != len(traza):
            raise AssertionError((indice, ciclo))
        traza.append([hx, hy, hd, cx, cy, cd, libre, a, b, "".join(map(chr, texto))])
    mediciones = []
    for fuente, traza in zip(filas, trazas):
        registros = fuente["records"]
        a, b = fuente["reply"]
        fin = next(i for i in range(b, len(registros)) if not registros[i][-1])
        if len(traza) != fin + 1:
            raise AssertionError((fuente["choices"], "fin de voz", len(traza), fin + 1))
        for i, actual in enumerate(traza):
            muestra = registros[i]
            # El carácter ^ de esta fuente VGA representa puntos suspensivos.
            if actual[:6] != muestra[:6] or actual[-1] != muestra[-1].replace("^", "…"):
                raise AssertionError((fuente["choices"], i, "posición o voz", muestra, actual))
            # Al iniciar el giro ya se ha reservado la interrupción. Se
            # contrasta la entrada desde la primera cesión del guion local.
            if i >= 10 and actual[6] != muestra[6]:
                raise AssertionError((fuente["choices"], i, "control", muestra, actual))
            # Al devolver el control puede reanudarse SC 156 y consumir otro
            # sorteo. Solo LS 201 avanza el generador mientras dura el bloqueo.
            if 10 <= i < fuente["release"] and actual[7:9] != muestra[9:11]:
                raise AssertionError((fuente["choices"], i, "sorteo", muestra, actual))
        mediciones.append(dict(orden="llave" if fuente["pick"] else "andar",
                                opciones=fuente["choices"], primera=a, segunda=b,
                                control=fuente["release"], final=fin, muestras=len(traza)))
    return mediciones


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, required=True)
    parser.add_argument("--exe", type=Path, required=True)
    parser.add_argument("--releer", action="store_true", help="Reutilizar los cuadros privados")
    opt = parser.parse_args()
    carpeta = opt.salida.resolve()
    if opt.releer:
        referencias = json.loads((carpeta / "mar_alarma_fuente.json").read_text(encoding="utf-8"))
    else:
        referencias = medir(carpeta)
    esperadas = {(i, j) for i in range(1, 5) for j in range(1, 5)}
    if {tuple(muestra["choices"]) for muestra in referencias} != esperadas:
        raise AssertionError("Faltan parejas de respuestas en la captura")
    resumen = cotejar(referencias, opt.exe)
    (carpeta / "mar_alarma.json").write_text(json.dumps(resumen, indent=2), encoding="utf-8")
    print(len(resumen), "parejas", sum(r["muestras"] for r in resumen), "ciclos")
