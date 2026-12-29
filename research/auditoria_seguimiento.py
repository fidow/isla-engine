"""R143/R149. Seguir al tendero desde la tienda hasta casa de Carla.

La partida inicial de esta prueba se obtiene con auditoria_comercio_ventas.
Comparar las posiciones estables de SC 64 y la cámara de Guybrush al caminar
contra los ensayos nativos de pueblo y seguimiento.
"""
from argparse import ArgumentParser
import itertools
import json
from pathlib import Path
import subprocess

from bloques import require, root
from partida_vga import Partida
from ruta_vga_otis import muelle, mapa, sala
from ruta_vga_pueblo import _viajar


def seguir(g, retirar_cursor=False):
    g.key("1", after=320)
    g.wait(lambda: g.control[1] and any(s[3] == 64 for s in g.slots()), 9500, 7).step(85)
    if g.b(0x456a+447) == 15:
        g.key("o", after=25).click(75, 109, after=675)
    if g.room == 30:
        g.click(75, 109, after=405)
    sala(g, 34)
    g.world(773, 114, after=610)
    muelle(g)
    mapa(g)
    g.wait(lambda: g.control == (1, 1) and not g.actor(1)["moving"], 1700, 7).step(140)
    _viajar(g, 70, 87, 218)
    g.step(510)
    for x, y, destino in ((144, 40, 215), (256, 40, 203), (308, 72, 202),
                          (308, 72, 205), (8, 72, 217), (144, 40, 209), (308, 72, 61)):
        if retirar_cursor and destino == 202:
            # La flecha en (308,72) ocultaría la tercera zancada del tendero.
            g.click(x, y, after=70)
            fin = g.frame + 815 - 70
            g.move(30, 194).step(fin - g.frame)
        else:
            g.click(x, y, after=900 if destino == 209 else 815)
        sala(g, destino)
    g.wait(lambda: g.room == 61 and g.control[1]
           and not any(s[3] in (64, 121) for s in g.slots()), 25000, 7).step(120)
    g.dump("fin_guia").snapshot("fin_guia")


def medir(g):
    marcha, cámara = {}, {}
    capturas = set()

    def cambio(tabla, sala, frame, datos):
        muestras = tabla.setdefault(sala, [])
        if not muestras or muestras[-1][1] != datos:
            muestras.append((frame, datos))

    def observar(p):
        s = p.room
        if s in (33, 34, 35, 61):
            cambio(cámara, s, p.frame, (p.camera, p.hero[0], p.b(0x728c), p.w(0x7752),
                                       p.w(0x7754), p.b(0x4e5f), p.b(0x4ecf)))
        if p.b(0x5be7+11) != s or s == 30:
            return
        actor = p.actor(11)
        guiones = tuple((i, n) for i, estado, tipo, n, pc in p.slots()
                        if tipo == 2 and n in (64, 203, 205, 121))
        cambio(marcha, s, p.frame, (actor["x"], actor["y"], actor["face"], actor["pose"],
                                    actor["box"], guiones, p.b(0x456a+502) >> 4, p.var(163)))
        if s == 209 and actor["x"] in (111, 121, 153, 154):
            clave = (actor["x"], actor["y"], p.b(0x456a+502) >> 4)
            if clave not in capturas:
                capturas.add(clave)
                p.dump("barranco_" + "_".join(map(str, clave)))

    g.observers.append(observar)
    try:
        seguir(g)
    finally:
        g.observers.remove(observar)
    return dict(rooms=marcha, view=cámara)


def signo(n):
    return n if n < 32768 else n - 65536


def estable(muestras, mínimo):
    # La CPU puede estar a mitad de actualizar dos posiciones al llegar
    # la interrupción de vídeo. Exigir persistencia de más de una lectura.
    for i, (f, datos) in enumerate(muestras):
        if i+1 == len(muestras) or muestras[i+1][0]-f >= mínimo:
            yield f, datos


def marcha(datos, programa):
    líneas = subprocess.check_output([programa, "--comercio"], text=True).splitlines()
    motor = {}
    for línea in líneas:
        if línea.startswith("guide "):
            s, paso, x, y, cara, fin = map(int, línea.split()[1:])
            motor.setdefault(s, []).append((x, y))
    require(len(motor) == 12, ("tramos", motor.keys()))
    total = 0
    for s, referencias in motor.items():
        lecturas = datos["rooms"][s]
        bruto = [(signo(v[0]), v[1]) for f, v in estable(lecturas, 2)
                 if any(n == 64 for i, n in v[5])]
        esperado = [k for k, _ in itertools.groupby(referencias)]
        posiciones = [k for k, _ in itertools.groupby(bruto)]
        # El actor se coloca antes de su primera orden de marcha. Las dos
        # primeras muestras pueden reflejar la posición bruta y la proyectada.
        previo = len(posiciones)-len(esperado)
        require(0 <= previo <= 2 and posiciones[previo:] == esperado,
                ("trayecto", s, posiciones, esperado))
        if s == 209:
            require((111, 110) in posiciones[:previo] and esperado[0] == (116, 111),
                    ("entrada", s, posiciones[:3]))
        print("Tramo", s, posiciones[:previo], len(esperado), "destino", esperado[-1])
        total += len(esperado)
    print("Posiciones de marcha", total)
    apertura = {}
    for f, v in datos["rooms"][209]:
        ranuras = {n: i for i, n in v[5]}
        if {64, 203, 205} <= ranuras.keys():
            apertura.setdefault("ranuras", ranuras)
            apertura.setdefault("inicio", f)
        if "inicio" in apertura and v[7] == 114:
            apertura.setdefault("tema", f)
        if "inicio" in apertura and v[6] == 0:
            apertura.setdefault("abre", f)
        if "abre" in apertura and v[0:2] == (154, 124):
            apertura.setdefault("paso", f)
    orden = apertura["ranuras"]
    require(orden[64] < orden[203] < orden[205] and
            apertura["inicio"] <= apertura["tema"] < apertura["abre"] < apertura["paso"],
            ("cartel", apertura))
    print("Cartel", apertura)
    return apertura


def cámara(datos, programa):
    filas, esperado, registros = [], [], []
    for sala, muestras in datos["view"].items():
        anterior = None
        for frame, d in estable(muestras, 3):
            borde, x, activo, primero, último, modo, objeto = d
            x = signo(x)
            if modo != 2 or objeto != 1:
                anterior = None
                continue
            if anterior:
                previo, antes, siguiendo = anterior
                # Descartar los cortes de entrada y el movimiento a otra
                # posición interna de sala. Solo se mide el seguimiento.
                if abs(x-antes) <= 8 and abs(borde-previo) <= 8:
                    origen = primero-160
                    filas.append(f"{último-primero+320} {previo-origen} {siguiendo} {x-origen}")
                    esperado.append((borde-origen, activo))
                    registros.append((sala, frame))
            anterior = borde, x, activo
    salida = subprocess.check_output([programa], input="\n".join(filas)+"\n", text=True)
    actual = [tuple(map(int, línea.split())) for línea in salida.splitlines()]
    require(len(actual) == len(esperado), "Longitud de las dos trazas")
    errores = [(k, e, a) for k, e, a in zip(registros, esperado, actual) if e != a]
    require(not errores, ("cámara", errores[:12]))
    muestras = {n: sum(r == n for r, f in registros) for n in (33, 34, 35, 61)}
    require(min(muestras.values()) > 0, muestras)
    print("Cámara", muestras)
    return muestras


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("pueblo", type=Path)
    parser.add_argument("seguimiento", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--desde", default="ventas_espada")
    args = parser.parse_args()
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore(args.desde)
        datos = medir(g)
        datos["cartel"] = marcha(datos, args.pueblo.resolve())
        datos["cámara"] = cámara(datos, args.seguimiento.resolve())
        g.path("guía_medidas.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
