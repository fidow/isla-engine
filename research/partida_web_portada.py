"""Compone el prólogo VGA a partir de las órdenes y posiciones de la copia en marcha."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path
import subprocess
import sys

import numpy as np

from partida_web_taberna import fnv, metrics, word


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_portada"
# PC guardado de SC 149 después de ceder en cada página. En algunas
# cartelas la cesión cambia de un delay a una consulta del controlador.
OFFSETS = (0x12D, 0x15A, 0x205, 0x26D, 0x3B9, 0x430, 0x4B7, 0x55A, 0x5BA,
           0x628, 0x674, 0x6EA, 0x7A3, 0x861, 0x90A, 0x98E, 0xA16)
CAPTION = {pc: n for n, pc in enumerate(OFFSETS)}
CAPTION.update({0x56A: -2, 0x5C2: 8, 0x630: 9, 0x7AB: 12, 0x869: 13, 0x912: 14})


def offset(ds):
    for n in range(20):
        if ds[0x6052 + n] and word(ds, 0x60CA + 2*n) == 149:
            start = 0x6002 + 4*n
            return int.from_bytes(ds[start:start + 4], "little")
    return None


def original(g):
    g.start().wait(lambda: g.room == g.lf == 10, 4000)
    rows = []
    previous = pending = None
    deadline = g.frame + 11000
    while g.frame < deadline and g.lf == 10:
        ds = g.read()
        pc = offset(ds)
        clock = word(ds, 0x7746)
        image = g.a.rgb().convert("RGB").tobytes()
        if pending:
            if pending[0] + 2 != g.frame:
                raise AssertionError(("Muestreo de vídeo", pending[0], g.frame))
            rows.append((*pending, image))
            pending = None
        if previous and previous[1] != clock:
            # La página del logotipo está visible al acabar el ciclo.
            # En la vista de isla el barrido termina dos refrescos más tarde.
            if previous[3] == 320:
                rows.append(previous)
            else:
                pending = previous[:-1]
        previous = None
        if pc is not None and 0x57 <= pc <= 0xA21:
            camera = word(ds, 0x394A) * 8
            title = int(bool(ds[0x456A + 113] & 240))
            drift = (243 - word(ds, 0x3D1A + 2*8)) & 65535
            choice = word(ds, 0x7730 + 2*100)
            previous = (g.frame, clock, pc, camera, title, drift, choice, image)
        g.step()
    if not g.lf:
        g.wait(lambda: g.lf != 0, 210)
    if g.lf != 38 or pending:
        raise AssertionError(("Salida del prólogo", g.status()))
    return rows


def instructions(rows):
    start = None
    for i, (_, _, pc, camera, title, drift, choice, _) in enumerate(rows):
        if pc == 0x57:
            stage, age = 0, 0
        elif pc == 0xB4:
            if start is None:
                start = i
            stage, age = 2, i - start
        elif camera == 320:
            stage, age = 1, 0
        elif camera == 0:
            stage, age = 3 + title, drift
        else:
            raise AssertionError(("Cámara", camera))
        caption = CAPTION.get(pc, -1)
        variant = choice - 1 if caption == 4 else 0
        yield stage, age, caption, variant


def native(executable, jobs):
    # Limitar el máximo de memoria del proceso de contraste.
    for i in range(0, len(jobs), 32):
        query = "".join(" ".join(map(str, data)) + "\n" for data in jobs[i:i + 32])
        raw = subprocess.check_output([executable], input=query.encode("ascii"))
        bgra = np.frombuffer(raw, np.uint8).reshape((-1, 200, 320, 4))
        for pix in bgra[:, :, :, 2::-1]:
            yield (pix & 252) | (pix >> 6)


def measure(g, executable):
    rows = original(g)
    jobs = list(instructions(rows))
    records = []
    for row, job, rgb in zip(rows, jobs, native(executable, jobs), strict=True):
        frame, clock, pc, camera, title, drift, choice, raw = row
        target = np.frombuffer(raw, np.uint8).reshape((200, 320, 3))
        info = {
            "cuadro": frame, "reloj": clock, "pc": f"{pc:04X}", "camara": camera,
            "refrescos": 0 if camera else 2, "orden": job,
            "sha256": hashlib.sha256(raw).hexdigest(),
            "diferencias": metrics(target, rgb),
        }
        if pc == 0x56A:
            info["cartela"] = fnv(target[144:])
        records.append(info)
    stages = Counter(x[0] for x in jobs)
    cards = set(x[2] for x in jobs if x[2] >= 0)
    if cards != set(range(17)) or len(stages) != 5:
        raise AssertionError(("Faltan estados", stages, cards))
    print(len(records), "ciclos", sorted(stages.items()), len(cards), "cartelas")
    return {"nucleo": g.digest, "perfil": g.config, "ciclos": records}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motor", type=Path, required=True)
    parser.add_argument("--sonda", type=Path, default=Path(__file__).parent)
    parser.add_argument("--datos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--nucleo", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sonda.resolve()))
    from partida_vga import Partida

    params = {"files": args.datos, "out": OUT}
    if args.nucleo:
        params["core"] = args.nucleo
    with Partida(**params) as g:
        result = measure(g, args.motor.resolve())
    path = OUT / "portada.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(path)
    errors = [r for r in result["ciclos"] if r["diferencias"][0]]
    if errors:
        raise AssertionError(("Diferencias en el prólogo", len(errors), errors[:3]))


if __name__ == "__main__":
    main()
