"""R139. Señal, boca y fondo del peaje en cuadros de vídeo consecutivos."""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

from PIL import Image

from bloques import require, root
from partida_vga import Partida
from ruta_vga_pueblo import _viajar


DAC = bytes(x & 252 for x in range(256))


def llegar(g):
    for _ in range(3):
        if g.room != 61:
            break
        g.click(9, 119, after=720)
    require(g.room == 85, ("salida de casa de Carla", g.status()))
    g.wait(lambda: g.control == (1, 1) and not any(s[3] == 203 for s in g.slots()),
           6000, 7).step(40)
    _viajar(g, 271, 104, 57)
    g.dump("entrada57").snapshot("entrada57")


def sin_héroe(rgb):
    # Dos posiciones de Guybrush en primer plano. La boca del guardia empieza
    # a la derecha de esta máscara. El cursor queda sobre el inventario.
    valores = bytearray(rgb.translate(DAC))
    for y in range(70, 144):
        valores[3*(320*y+55):3*(320*y+105)] = bytes(150)
    return bytes(valores)


def imágenes(programa):
    líneas = iter(subprocess.check_output([programa], text=True).splitlines())
    base = bytes(map(int, next(líneas).split()[1:]))
    with Image.open(next((root / "src/salas").glob("*/LE/LF_0057/RO/BM.png"))) as fondo:
        require(base == fondo.tobytes() and fondo.size == (320, 144), "fondo del motor")
        paleta = fondo.getpalette()
    imágenes = {}
    for línea in líneas:
        caso, tiempo, resto, *valores = línea.split()
        if not (caso.startswith("shout") or caso == "first"):
            continue
        datos = bytearray(base)
        cambios = iter(map(int, valores))
        for i, x in zip(cambios, cambios, strict=True):
            datos[i] = x
        frame = Image.frombytes("P", (320, 144), bytes(datos))
        frame.putpalette(paleta)
        rgb = sin_héroe(frame.convert("RGB").tobytes())
        if int(resto) == 0:
            etapa = "reposo"
        elif caso.startswith("shout"):
            etapa = "aviso"
        else:
            etapa = "alto" if int(tiempo) < 45 else "peaje"
        imágenes.setdefault(rgb, (etapa, int(tiempo)))
        require(imágenes[rgb][0] == etapa, ("imagen ambigua", caso, tiempo))
    return imágenes


def cambio(antes, actual, después):
    # Admitir solo píxeles RGB completos del anterior o el siguiente, no
    # combinaciones arbitrarias de canales ni aproximaciones por vecindad.
    recientes = previos = 0
    for i in range(0, len(actual), 3):
        a, b, c = antes[i:i+3], actual[i:i+3], después[i:i+3]
        if a == c == b:
            continue
        if b == a:
            previos += 1
        elif b == c:
            recientes += 1
        else:
            raise AssertionError(("píxel ajeno a la transición", i//3 % 320, i//3//320, a, b, c))
    require(previos and recientes, "transición sin muestras de sus dos vecinos")
    return [previos, recientes]


def medir(g, motor, saludo):
    g.restore("entrada57")
    if saludo:
        g.key("t", after=21).click(135, 99, after=70)
        g.wait(lambda: g.var(3) and any(s[3] == 55 for s in g.slots()), 1500, 2).step(15)
    g.move(30, 194).step(9 if saludo else 70)
    anterior = parcial = None
    etapas, poses, transiciones = [], [], []
    completos = 0
    fin = 220 if saludo else None
    for i in range(2000):
        g.step()
        raw = sin_héroe(g.a.rgb().convert("RGB").crop((0, 0, 320, 144)).tobytes())
        require(g.room == 57, g.status())
        if raw not in motor:
            require(anterior and parcial is None, ("cuadro sin referencia", i, g.status()))
            parcial = raw
            g.dump(f"puente_{int(saludo)}_mixto_{i}")
            continue
        if parcial is not None:
            transiciones.append([i-1, *cambio(anterior, parcial, raw)])
            parcial = None
        etapa, índice = motor[raw]
        if not etapas or etapas[-1][1] != etapa:
            if not saludo and etapa == "reposo" and etapas:
                # El azar de LS 203 puede espaciar más o menos los avisos.
                # Acabar tras el tercero, sin recortar el último gesto.
                completos += 1
                if completos == 3:
                    fin = i+11
            etapas.append([i, etapa])
            g.dump(f"puente_{int(saludo)}_{etapa}_{i}")
        if raw != anterior:
            poses.append([i, etapa, índice])
        anterior = raw
        if fin is not None and i+1 >= fin:
            break
    total = i+1
    require(fin and total >= fin, ("captura incompleta", etapas))
    require(parcial is None, "último cuadro incompleto")
    orden = [x for i, x in etapas if x != "reposo"]
    require(orden == (["alto", "peaje"] if saludo else ["aviso"]*3), etapas)
    print("Saludo" if saludo else "Avisos", etapas, "exactos", total-len(transiciones),
          "mixtos", transiciones)
    return dict(cuadros=total, estados=etapas, poses=poses, transiciones=transiciones)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    parser.add_argument("--desde", default="fin_guia")
    args = parser.parse_args()
    motor = imágenes(args.binario.resolve())
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore(args.desde)
        llegar(g)
        datos = dict(avisos=medir(g, motor, False), saludo=medir(g, motor, True))
        g.path("puente_continuo.json").write_text(
            json.dumps(datos, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
