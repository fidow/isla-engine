"""R143. Giro del cartel, apertura del paso y primeros pasos del tendero.

Ejecutar tras auditoria_comercio_ventas y compilar auditoria_cartel_bosque.cpp.
Los recortes de ambas salidas incluyen 184 x 64 píxeles. Nunca se excluye
ningún píxel por diferir de la composición de Isla.
"""
from argparse import ArgumentParser
import itertools
import json
from pathlib import Path
import subprocess

from auditoria_avisos import DAC
from auditoria_seguimiento import seguir
from bloques import require, root
from partida_vga import Partida


X, Y, W, H = 128, 64, 184, 64
PASOS = (0, 18, 66, 69, 72, 75, 78, 81, 84)


def nativo(programa):
    muestras = []
    for línea in subprocess.check_output([programa], text=True).splitlines():
        *datos, píxeles = línea.split()
        paso, x, y, cara, abierto, resto = map(int, datos)
        rgb = bytes.fromhex(píxeles)
        require(paso == len(muestras) and len(rgb) == W*H*3 and resto == 84-paso,
                ("muestra", paso, len(rgb), resto))
        require((x, y, cara) == (154, 126-2*(max(0, paso-66)//3), 1 if paso < 69 else 3)
                and abierto == int(paso >= 66), ("tendero", datos))
        muestras.append(rgb)
    require(len(muestras) == 85, "duración del cartel")
    cambios = [i for i, datos in enumerate(muestras) if i == 0 or datos != muestras[i-1]]
    require(tuple(cambios) == PASOS, ("cambios visuales", cambios))
    return muestras


def observar(g):
    muestras = []

    def cuadro(p):
        if p.room != 209:
            return
        if not muestras and not any(s[3] == 205 for s in p.slots()):
            return
        a = p.actor(11)
        if a["x"] != 154 or a["y"] < 112 or len(muestras) >= 300:
            return
        luces = tuple((b["x"], b["y"]) for b in (p.actor(3), p.actor(4)) if b["suit"] == 114)
        rgb = p.a.rgb().convert("RGB").crop((X, Y, X+W, Y+H)).tobytes().translate(DAC)
        muestras.append((p.frame, p.b(0x456a+502) >> 4, a["y"], a["pose"], luces, rgb))

    g.observers.append(cuadro)
    try:
        seguir(g)
    finally:
        g.observers.remove(cuadro)
    require(muestras and muestras[-1][2] == 112, "paso por el barranco")
    return muestras


def iluminar(base, luces):
    # Las luces de LS 201 ocultan cinco píxeles. Solo se admiten las dos
    # tintas de su traje en la posición leída de los actores 3 y 4. También
    # pueden estar tapadas por la máscara o por el tendero.
    negro, amarillo, blanco = (bytes.fromhex(c) for c in ("000000", "fcfc54", "fcfcfc"))
    opciones = [None, (amarillo, blanco), (negro, amarillo)]
    for colores in itertools.product(opciones, repeat=len(luces)):
        if not any(colores):
            continue
        imagen = bytearray(base)
        lista = []
        for (x, y), tintas in zip(luces, colores):
            if not tintas:
                continue
            lista.append((x, y, tintas[1].hex()))
            for i, j in ((-1, 0), (1, 0), (0, -1), (0, 1), (0, 0)):
                dx, dy = x+i-X, y+j-Y
                if 0 <= dx < W and 0 <= dy < H:
                    k = 3*(W*dy+dx)
                    imagen[k:k+3] = tintas[int(not i and not j)]
        yield imagen, lista


def comparar(muestras, motor):
    origen = muestras[0][0]
    apertura = next(frame for frame, estado, *_ in muestras if estado == 0)
    marcha = next(frame for frame, _, y, *_ in muestras if y == 124)
    require(origen < apertura < marcha and all(pose == 3 for f, _, _, pose, *_ in muestras if f < marcha),
            ("espera en el cartel", origen, apertura, marcha))
    filas = []
    for paso in PASOS:
        esperado = motor[paso]
        candidatos = []
        for frame, estado, y, _, luces, rgb in muestras:
            if estado != int(paso < 66) or (paso != 66 and y != 126-2*max(0, (paso-66)//3)):
                continue
            if esperado == rgb:
                candidatos.append((0, frame, []))
                break
            for imagen, vistos in iluminar(esperado, luces):
                if imagen == rgb:
                    candidatos.append((len(vistos), frame, vistos))
                    break
        require(candidatos, ("sin correspondencia", paso))
        _, frame, luces = min(candidatos)
        require(not filas or frame > filas[-1]["cuadro"], ("orden visual", paso, frame))
        filas.append(dict(paso=paso, cuadro=frame, luces=luces))
    diferencias = [sum(a[i:i+3] != b[i:i+3] for i in range(0, len(a), 3))
                   for a, b in ((motor[0], motor[18]), (motor[18], motor[66]))]
    require(diferencias == [278, 1276], ("cartel/puente", diferencias))
    return dict(inicio=origen, abierto=apertura, marcha=marcha, marcas=filas,
                cartel=diferencias[0], puente=diferencias[1], píxeles=W*H*len(filas))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("programa", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    args = parser.parse_args()
    motor = nativo(args.programa.resolve())
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore("ventas_espada")
        informe = comparar(observar(g), motor)
        g.path("cartel_barranco.json").write_text(
            json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")
        print("Cartel", informe)


if __name__ == "__main__":
    main()
