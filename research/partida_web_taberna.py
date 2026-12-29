"""Contraste de sala 28, cocina y primeros retratos con la partida local.

Las instantáneas y las capturas quedan en build/. La sonda no edita la RAM,
las partidas del usuario ni los archivos de la copia.
"""
import argparse
import ctypes as C
import hashlib
import itertools
import json
import shutil
import subprocess
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_tab"
HEIGHT = 144
WIDTH = 320
PIXELS = HEIGHT * WIDTH
SAMPLE_ACTORS = (1, 6, 7, 3)


def word(data, at):
    return int.from_bytes(data[at : at + 2], "little")


@lru_cache(None)
def palette(room):
    raw = json.loads((ROOT / "assets/palettes" / f"{room:04d}.json").read_bytes())
    rgb = np.array([list(bytes.fromhex(c)) for c in raw], np.uint8)
    return (rgb & 252) | (rgb >> 6)


def page(g, ds):
    # La cabecera señala el segmento de datos en la imagen. Se descuenta
    # la diferencia entre esa base y la dirección que usa el núcleo.
    segment = int.from_bytes(C.string_at(g.ram + g.base + 0x14B86, 2), "little")
    displacement = segment * 16 - (g.ds - g.ram)
    start = word(ds, 0x6F70) * 16 + word(ds, 0x6F6E) + 6 + word(ds, 0x394A) * 8 - displacement
    if start < 0 or not any(
        ptr == g.ram and not offset and size >= start + PIXELS
        for _, offset, size, ptr in g.a.maps
    ):
        raise RuntimeError("La página de vídeo está fuera de la memoria expuesta")
    return C.string_at(g.ram + start, PIXELS)


def cycles(g, n):
    """Última página de cada ciclo y salida VGA con retardo fijo por sala.

    En la 28 el barrido termina dos refrescos más tarde en las panorámicas.

    La salida del núcleo puede seguir a medio barrido. Se contabiliza por
    separado incluso si coincide con la página completa en RAM.
    """
    prior = delayed = None
    for _ in range(20 * n + 180):
        ds = g.read()
        timer = word(ds, 0x7746)
        if delayed:
            yield (*delayed, np.asarray(g.a.rgb().convert("RGB"))[:HEIGHT].copy())
            delayed = None
            n -= 1
            if not n:
                return
        if prior and timer != prior[0]:
            _, frame, memory, raw, crt = prior
            lf = memory[0x4F78]
            pix = palette(lf)[np.frombuffer(raw, np.uint8).reshape((HEIGHT, WIDTH))]
            if lf == 28:
                delayed = frame, memory, pix
            else:
                yield frame, memory, pix, np.asarray(crt.convert("RGB"))[:HEIGHT].copy()
                n -= 1
                if not n:
                    return
        crt = g.a.rgb().copy() if ds[0x4F78] != 28 else None
        prior = (timer, g.frame, ds, page(g, ds), crt)
        g.step()
    raise RuntimeError("No concluyeron los ciclos del planificador")


def active(ds, keys):
    return [i for i in keys if ds[0x456A + i] & 16]


def tracks(ds, actor):
    """Para cada capa del traje, devuelve cursor, longitud, orden y tope."""
    base = 0x6910 + 130 * (actor - 1)
    for layer in range(16):
        addr = base + 2 * layer
        x, y, z, action = (word(ds, addr + 32 * j) for j in range(4))
        if x == 0xFFFF or y == 0xFFFF:
            continue
        yield (x & 32767) - (y & 32767), (z & 32767) - (y & 32767) + 1, action, bool(x & 32768)


def actor(ds, i, prev=None):
    state = int(ds[0x5BE7 + i] == ds[0x4F78])
    x, y = word(ds, 0x3D1A + 2 * i), word(ds, 0x3D8E + 2 * i)
    pose = ds[0x7672 + i]
    frame = 0
    for cursor, length, action, one_shot in tracks(ds, i):
        if length > 1 and action // 4 == pose:
            # La aguja ya apunta al siguiente dibujo. Al final de una
            # secuencia sin bucle se detiene y repite la posición del tope.
            last = (cursor, length, action, one_shot)
            held = one_shot and cursor == length - 1 and prev and last in tracks(prev, i)
            frame = max(frame, cursor if held else (cursor - 1) % length)
    return state, x, y, ds[0x4E24 + i], pose, frame, ds[0x4F54 + i]


@lru_cache(None)
def leader_age(layers):
    # Tres secuencias de 12, 23 y 31 imágenes comparten un inicio. No se
    # mira el color de ningún píxel para elegir la fase del traje.
    if sorted(n for _, n in layers) != [12, 23, 31]:
        raise ValueError(f"Se necesita una muestra de los jefes en reposo, capas {layers}")
    return next(t for t in range(12 * 23 * 31) if all((t + 1) % n == k for k, n in layers))


def ages(ds):
    lamp = active(ds, range(335, 341))
    chain = active(ds, range(370, 373))
    if len(lamp) != 1 or len(chain) != 1 or (lamp[0] - 335) % 3 != chain[0] - 370:
        raise ValueError(("Los objetos de LS 206 no están sincronizados", lamp, chain))
    layers = tuple((k, n) for k, n, action, _ in tracks(ds, 3) if n > 1)
    age = leader_age(layers)
    offset = (lamp[0] - 335 - age) % 6
    return 1 + 3 * (age + offset), offset


def sample(ds, previous=None):
    room, camera = ds[0x4F78], 8 * word(ds, 0x394A)
    tick, epoch = ages(ds) if room == 28 else (0, 0)
    tiles = active(ds, itertools.chain(range(322, 379), range(894, 903)))
    actors = [actor(ds, i, previous) for i in SAMPLE_ACTORS]
    return [room, camera, tick, epoch, *itertools.chain.from_iterable(actors), word(ds, 0x208C), len(tiles), *tiles]


def render(program, rows):
    data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    raw = subprocess.check_output([program], input=data.encode("ascii"))
    rgb = np.frombuffer(raw, np.uint8).reshape((len(rows), HEIGHT, WIDTH, 4))[:, :, :, 2::-1]
    return (rgb & 252) | (rgb >> 6)


def metrics(a, b):
    y, x = np.nonzero(np.any(a != b, axis=-1))
    return [len(x), *map(int, (x.min(), y.min(), x.max(), y.max()))] if len(x) else [0]


def fnv(img):
    h = 2166136261
    rgb = (img.astype(np.uint32) & 252) * np.array([65536, 256, 1], np.uint32)
    for px in rgb.sum(2).ravel():
        h = ((h ^ int(px)) * 16777619) & 0xFFFFFFFF
    return f"{h:08x}"


def slots(ds):
    return [word(ds, 0x60CA + 2 * i) for i in range(20) if ds[0x6052 + i]]


def observation(frame, ds, page_rgb, output, motor):
    return {
        "fotograma": frame,
        "reloj": word(ds, 0x7746),
        "sala": ds[0x4F78],
        "camara": 8 * word(ds, 0x394A),
        "pagina_motor": metrics(page_rgb, motor),
        "salida_motor": metrics(output, motor),
        "pagina_salida": metrics(page_rgb, output),
    }

def lamp_metrics(sequence):
    measured = []
    previous = None
    for frame, ds, raw, crt in sequence:
        # Cadena, jinete y banda inferior. LS 206 sustituye dos objetos.
        parts = (crt[:24, 176:184], crt[24:56, 152:216], crt[56:72, 152:216])
        measured.append({
            "fotograma": frame,
            "lampara": active(ds, range(335, 341))[0],
            "cadena": active(ds, range(370, 373))[0],
            "huellas": [fnv(p) for p in parts],
            "cambios": [metrics(a, b)[0] for a, b in zip(previous, parts)] if previous else [],
        })
        previous = parts
    return measured


def compare(program, seq, info):
    rows = [sample(ds, seq[i - 1][1] if i else None) for i, (_, ds, *_rest) in enumerate(seq)]
    engine = render(program, rows)
    checks = []
    for (frame, ds, pix, crt), model, row in zip(seq, engine, rows, strict=True):
        obs = observation(frame, ds, pix, crt, model)
        obs["entrada"] = row
        checks.append(obs)
    info["muestras"] = checks
    info["paginas_iguales"] = sum(x["pagina_motor"] == [0] for x in checks)
    info["salidas_iguales"] = sum(x["salida_motor"] == [0] for x in checks)
    info["coincidencias"] = sum(
        x["pagina_motor"] == [0] or x["salida_motor"] == [0] for x in checks
    )


def kitchen_door(g, program):
    g.restore("cocinero")
    g.click(284, 92, after=0, hold=1)
    seq = []
    for frame, ds, *_ in cycles(g, 26):
        _, x, y, facing, *_ = actor(ds, 1)
        if not seq and (x, y) == (475, 138):
            continue
        seq.append([ds[0x4F78], x, y, facing])
        if ds[0x4F78] == 41:
            break
    native = subprocess.check_output([program, "--puerta"], text=True).splitlines()
    path = [list(map(int, row.split()[1:5])) for row in native]
    if not seq or seq[-1][0] != 41 or seq != path:
        raise AssertionError(("LS 218", seq, path))
    return seq


def portraits(g, program):
    samples = {}
    for x, y, lf in ((105, 90, 79), (186, 110, 81), (263, 101, 82)):
        g.restore("bar").click(x, y, True).move(319, 198)
        g.wait(lambda: g.room == lf, 950).step(50)
        sequence = list(cycles(g, 74))
        faces = []
        layers = 0
        loop = 0
        frames = []
        rows = []
        for state in sequence:
            frame, ds, pix, crt = state
            if ds[0x4F78] != lf:
                raise RuntimeError(("Retrato", lf, frame))
            layers += int(bool(active(ds, [897])))
            loop += int(201 in slots(ds))
            ids = active(ds, range(837, 859))
            if ids and (not faces or faces[-1] != ids[0]):
                faces.append(ids[0])
                frames.append(state)
                rows.append([lf, 0, ids[0], int(bool(active(ds, [897])))])
        expected = {79: [838, 839, 841], 81: [850, 851, 850, 852], 82: [855, 856, 855, 858]}
        if faces != expected[lf] or layers or loop:
            raise AssertionError(("Estados de retrato", lf, faces, layers, loop))
        if g.speech or g.control != (1, 1):
            raise AssertionError(("Falta el menú de respuesta", lf))
        # La fila final parte de begin() y avanza el saludo del motor. El
        # número de objeto de la copia no se transmite para la última vista.
        frames.append(sequence[-1])
        rows.append([lf, 0, 0, 0])
        checks = [observation(*state, rgb) for state, rgb in zip(frames, render(program, rows), strict=True)]
        samples[lf] = {
            "clic_derecho": [x, y],
            "ciclos_observados": len(sequence),
            "caras": faces,
            "objeto_897": layers,
            "local_201": loop,
            "caras_y_menu": checks,
        }
    return samples


CASES = (
    ("entrada", "bar", 30, None),
    ("jefes", "mesa", 30, None),
    ("cocinero", "cocinero", 30, None),
    ("cocina", "cocina", 30, None),
    ("carne", "carne", 30, None),
    ("cacerola", "cacerola", 30, None),
    ("exterior", "exterior", 36, None),
    ("salto1", "salto1", 18, None),
    ("salto2", "salto2", 28, None),
    ("salto3", "salto3", 42, None),
    ("pescado", "pescado", 36, None),
    ("ida", "bar", 84, (313, 65)),
    ("mesa_detras", "mesa", 42, (204, 109)),
    ("mesa_delante", "mesa", 38, (120, 140)),
    ("mesa_acercarse", "mesa", 40, (120, 110)),
    ("vuelta", "mesa", 55, (4, 64)),
    ("umbral", "cocinero", 19, (284, 92)),
    ("cocinero_regreso", "regreso", 85, None),
    ("cruce_regreso", "regreso", 70, (4, 64)),
)


# Cada fila especifica punto, botón secundario y fotogramas de espera.
# Las direcciones son independientes del RGB calculado por el dibujante.
HEAD_ROUTES = {
    "vigia": ("vigia", ()),
    "puerta": ("puerta", ()),
    "calle_tienda": ("andar3", (
        (304, 138, False, 500), (310, 103, False, 580), (15, 125, False, 530),
        (10, 125, False, 400), (110, 67, True, 1080), (160, 74, False, 550),
        (190, 110, True, 360), (190, 110, False, 550), (230, 97, False, 560),
    )),
    "mapa_vigia": ("mapa", ((76, 115, False, 580), (232, 110, False, 210))),
    "mapa_muelle": ("mapa", ((70, 126, False, 600), (300, 139, False, 560))),
    "claro": ("claro", ((237, 50, False, 440),)),
    "circo": ("doblones", ((80, 43, False, 400),)),
}


def head_states(g):
    output = {}
    for key, (state, route) in HEAD_ROUTES.items():
        g.restore(state)
        seq = []
        for point in (None, *route):
            if point:
                x, y, right, delay = point
                g.click(x, y, right).step(delay)
            ds = g.read()
            # Capa 1 del traje del actor 1. Los dos bits bajos dan el rumbo.
            command = word(ds, 0x6910 + 96 + 2)
            seq.append({
                "entrada": point,
                "fotograma": g.frame,
                "sala": g.room,
                "actor": actor(ds, 1),
                "orden_cabeza": command,
            })
        output[key] = {"estado": state, "muestras": seq}
    check = {
        ("vigia", -1): (38, 23), ("puerta", -1): (33, 23),
        ("calle_tienda", 5): (35, 23), ("calle_tienda", 7): (34, 23),
        ("calle_tienda", 9): (30, 23), ("mapa_vigia", -1): (38, 7),
        ("mapa_muelle", -1): (33, 5), ("claro", -1): (52, 7),
        ("circo", -1): (52, 23),
    }
    for (name, index), expected in check.items():
        state = output[name]["muestras"][index]
        if (state["sala"], state["orden_cabeza"]) != expected:
            raise AssertionError(("Capa de la cabeza", name, index, state, expected))
    return output


def measure(g, program):
    result = {"nucleo": g.digest, "perfil": g.config, "escenas": {}}
    for key, name, count, point in CASES:
        g.restore(name)
        if point:
            g.click(*point)
        g.move(319, 198)
        if not point:
            g.step(20)
        sequence = list(cycles(g, count))
        info = {"estado": name, "clic": point}
        compare(program, sequence, info)
        if key == "entrada":
            info["giro"] = lamp_metrics(sequence)
        if key == "jefes":
            info["huellas"] = [fnv(crt[74:134, 55:160]) for _, _, _, crt in sequence[:18]]
        if key in ("carne", "cacerola"):
            _, ds, _, crt = sequence[0]
            x = actor(ds, 1)[1]
            info["cabeza"] = fnv(crt[78:91, x - 6:x + 7])
        if key == "salto3":
            _, ds, _, crt = next(
                s for s in sequence if actor(s[1], 7)[1:3] == (286, 133) and word(s[1], 0x208C) == 103
            )
            info["poste"] = fnv(crt[16:45, 270:307])
        if key == "pescado":
            _, ds, _, crt = next(s for s in sequence if actor(s[1], 7)[1:3] == (267, 117))
            info["ala"] = fnv(crt[104:125, 266:290])
        result["escenas"][key] = info
        print(f"{key}  {info['paginas_iguales']}/{count} página, "
              f"{info['salidas_iguales']}/{count} salida, {info['coincidencias']}/{count} al menos una")
    result["paso_218"] = kitchen_door(g, program)
    result["retratos"] = portraits(g, program)
    result["cabeza"] = head_states(g)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motor", type=Path, required=True, help="Sonda compilada de partida_web_taberna.cpp")
    parser.add_argument("--estados", type=Path, required=True, help="Directorio de instantáneas de la ruta inicial")
    parser.add_argument("--datos", type=Path, help="Copia local del usuario")
    parser.add_argument("--nucleo", type=Path, help="Núcleo validado por partida_vga.py")
    parser.add_argument("--sonda", type=Path, default=Path(__file__).parent, help="Directorio de partida_vga.py")
    args = parser.parse_args()
    sys.path.insert(0, str(args.sonda.resolve()))
    from partida_vga import Partida

    if args.datos and (args.datos.resolve() == OUT.resolve() or args.datos.resolve() in OUT.resolve().parents):
        raise ValueError("La copia debe estar fuera de la carpeta de resultados")
    OUT.mkdir(exist_ok=True, parents=True)
    inputs = {}
    states = {s for _, s, *_ in CASES} | {s for s, _ in HEAD_ROUTES.values()}
    for name in sorted(states):
        src = args.estados / (name + ".estado")
        dst = OUT / src.name
        if dst.resolve() != src.resolve():
            shutil.copyfile(src, dst)
        inputs[name] = hashlib.sha256(dst.read_bytes()).hexdigest()
    kwargs = {"out": OUT}
    if args.nucleo:
        kwargs["core"] = args.nucleo
    if args.datos:
        kwargs["files"] = args.datos
    with Partida(**kwargs) as game:
        result = measure(game, args.motor.resolve())
    result["origen"] = inputs
    path = OUT / "contraste.json"
    path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path)
    errors = [
        (key, obs["fotograma"], obs["pagina_motor"], obs["salida_motor"])
        for key, values in result["escenas"].items()
        for obs in values["muestras"]
        if obs["pagina_motor"][0] and obs["salida_motor"][0]
    ]
    errors += [
        (room, obs["fotograma"], obs["pagina_motor"], obs["salida_motor"])
        for room, values in result["retratos"].items()
        for obs in values["caras_y_menu"]
        if obs["pagina_motor"][0] and obs["salida_motor"][0]
    ]
    if errors:
        raise AssertionError(("Diferencias en las dos lecturas del original", errors[:10]))


if __name__ == "__main__":
    main()
