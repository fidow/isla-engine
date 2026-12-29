"""Contrasta disoluciones de partida con el orden y las máscaras de RoomReveal."""
import argparse
import json
import shutil
import struct
import subprocess
import sys
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_barrido_vga"
CASES = (
    ("bar", 105, 90, True, 79),
    ("bar", 186, 110, True, 81),
    ("bar", 263, 101, True, 82),
    ("carta", 315, 120, False, 33),
)
HZ = 70.086594


def offsets(ds):
    return struct.unpack_from("<40H", ds, 0x3456)


def order(ds):
    return struct.unpack_from("<50H", ds, 0x2F12)


def rng(ds):
    return tuple(struct.unpack_from("<I", ds, pos)[0] for pos in (0x544C, 0x5564))


def sample(g):
    return g.frame, g.read(), np.asarray(g.a.rgb().convert("RGB"))[:144].copy()


def record(g, name, x, y, right, room):
    g.restore(name).click(x, y, right)
    g.wait(lambda: g.room == room, 1500)
    previous = sample(g)
    initial = offsets(previous[1])
    for _ in range(160):
        current = sample(g.step())
        ds = current[1]
        if ds[0x4FAF] and ds[0x4F73] == 128 and offsets(ds) != initial:
            break
        previous = current
    else:
        raise TimeoutError(("No apareció la disolución", name, room))
    sequence = [previous, current]
    for _ in range(60):
        sequence.append(sample(g.step()))
        if not sequence[-1][1][0x4FAF]:
            # Un refresco más termina la salida del último bloque.
            sequence.append(sample(g.step()))
            return sequence
    raise TimeoutError(("No se completó el barrido", name, room))


def masks(exe, before, end, rank):
    data = "{} {}\n".format(*rng(before))
    lines = subprocess.check_output([exe], input=data, text=True).splitlines()
    got = tuple(int(n) for n in lines[0].split())
    if got != rng(end) + offsets(end) + order(end):
        raise AssertionError("El generador o los 90 valores difieren respecto de la partida")
    if len(lines) != 4:
        raise AssertionError("La apertura debe ocupar tres pasos a 30 Hz")
    counts = []
    for line, expected in zip(lines[1:], (17, 34, 50), strict=True):
        steps, binary = line.split()
        visible = np.frombuffer(binary.encode("ascii"), np.uint8) == ord("1")
        if int(steps) != expected or not np.array_equal(visible, (rank < expected).ravel()):
            raise AssertionError(("Cambió la máscara tras la pasada", expected))
        counts.append([int(steps), int(visible.sum())])
    return counts


def progress(ds, end):
    if not ds[0x4FAF]:
        return 2000
    if order(ds) != order(end) or rng(ds) != rng(end):
        return 0
    # El primer bloque avanza en la columna 0. La última columna contiene
    # el número de vueltas completas. Las columnas previas pueden llevar
    # una más, incluido el salto de 49 a 0.
    distance = (np.array(offsets(ds)) - np.array(offsets(end))) % 50
    ahead = (distance - distance[-1]) % 50
    if ahead.max() > 1 or np.any(np.diff(ahead) > 0):
        raise AssertionError(("Las columnas avanzaron fuera de orden", distance))
    return int(40 * distance[-1] + ahead.sum())


def compare(exe, sequence):
    end = sequence[-2][1]
    if sorted(order(end)) != list(range(50)) or max(offsets(end)) >= 50:
        raise AssertionError("La permutación o los desplazamientos no son válidos")
    # Instante de visita de cada bloque de 8 × 4 en la ventana de 144 filas.
    rank = (np.argsort(order(end))[:36, None] - np.array(offsets(end))) % 50
    counts = masks(exe, sequence[0][1], end, rank)
    block = np.repeat(np.repeat(rank, 4, axis=0), 8, axis=1) * 40 + np.arange(320) // 8
    final = sequence[-1][2]
    lit = final.any(axis=2)
    if not lit.any() or sequence[0][2].any():
        raise AssertionError("La ventana debe pasar de negro a una vista visible")
    points = []
    prior = 0
    for frame, ds, shown in sequence[1:]:
        written = progress(ds, end)
        # El barrido físico cruza el dibujo. La columna en curso se marca
        # antes de terminar la copia de sus píxeles.
        visible = shown.any(axis=2)
        same = (shown == final).all(axis=2)
        missing = lit & (block < prior - 1) & ~same
        extra = visible & ((block >= written) | ~same)
        if written < prior or missing.any() or extra.any():
            raise AssertionError((frame, prior, written, int(missing.sum()), int(extra.sum())))
        points.append([frame, written, int(visible.sum())])
        prior = written
    elapsed = sequence[-2][0] - sequence[1][0]
    return {
        "sala": end[0x4F78], "refrescos": elapsed, "ms": round(elapsed * 1000 / HZ, 2),
        "estado_antes": rng(sequence[0][1]), "estado_despues": rng(end),
        "columnas": offsets(end), "filas": order(end), "mascaras": counts,
        "barrido": points,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motor", type=Path, required=True)
    parser.add_argument("--estados", type=Path, required=True)
    parser.add_argument("--sonda", type=Path, default=Path(__file__).parent)
    parser.add_argument("--datos", type=Path)
    parser.add_argument("--nucleo", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sonda.resolve()))
    from partida_vga import Partida

    kwargs = {"out": OUT}
    if args.datos:
        kwargs["files"] = args.datos
    if args.nucleo:
        kwargs["core"] = args.nucleo
    with Partida(**kwargs) as g:
        report = {"nucleo": g.digest, "perfil": g.config, "casos": []}
        for name in sorted({c[0] for c in CASES}):
            state = name + ".estado"
            shutil.copyfile(args.estados / state, g.path(state))
        for case in CASES:
            result = compare(args.motor.resolve(), record(g, *case))
            if result["sala"] != case[-1]:
                raise AssertionError(("Destino inesperado", case, result["sala"]))
            report["casos"].append(result)
            print(result["sala"], result["refrescos"], result["ms"], result["mascaras"])
    mean = sum(c["ms"] for c in report["casos"]) / len(CASES)
    if round(mean * 30 / 1000) != 3:
        raise AssertionError(("La duración media dejó de redondear a tres pasos", mean))
    path = OUT / "barridos.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
