"""Contrasta en la copia VGA el regreso al mirador por dos entradas y LS 202."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

from partida_web_taberna import actor, metrics, page, palette, word


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_vigia"
FRAME = np.dtype([("meta", "<i4", 11), ("argb", "u1", (200, 320, 4))])


def voice(q):
    who = word(q, 0x7762)
    return who if who in (1, 2) else 0


def record(g, route, frames=0):
    prior = wait = None
    samples = []
    silent = 0
    for _ in range(2200):
        q = g.read()
        # El menú se repinta antes de los actores. El tercer refresco
        # permite salir a la VGA incluso si la página se leyó a medias.
        if wait and g.frame - wait[0] == 3:
            f, ds, raw = wait
            wait = None
            if (samples or frames or voice(ds)) and (route != "vigia" or word(ds, 0x3D1C) < 244):
                out = np.asarray(g.a.rgb().convert("RGB"))[:144].copy()
                samples.append((f, ds, raw, out))
                if frames and len(samples) == frames:
                    return samples
                silent = 0 if voice(ds) else silent + 1
                if not frames and silent == 6:
                    return samples
        if q[0x4F78] == 38:
            if prior and word(q, 0x7746) != word(prior[1], 0x7746):
                wait = prior
            prior = g.frame, q, page(g, q)
        g.step()
    raise TimeoutError(("No concluyó el tramo", route))


def runs(g):
    g.restore("mapa").click(76, 115).wait(lambda: g.room == 38, 1800)
    yield "mapa", record(g, "mapa", 42)
    g.restore("muelle")
    for _ in range(8):
        if g.room != 33 or not g.camera:
            break
        g.click(10, 137, after=365)
    if g.room == 33:
        g.click(15, 75)
    g.wait(lambda: g.room == 38, 1800)
    yield "muelle", record(g, "muelle", 42)
    g.click(103, 83, True, after=0)
    yield "vigia", record(g, "vigia", 55)
    # La conversación acepta el teclado. Se aparca el cursor bajo la ventana.
    g.move(315, 194).snapshot("menu")
    for route in ("1", "2", "3", "4", "11", "12", "13", "14", "15", "131", "132",
                  "133", "134", "141", "142", "143", "144"):
        g.restore("menu" + route[:-1]).key(route[-1], after=0)
        yield route, record(g, route)
        if route in ("1", "13", "14"):
            g.snapshot("menu" + route)


def compare(exe, route, samples, move=None):
    phase = actor(samples[0][1], 3)[5]

    def render(offset):
        cmd = [exe, route, str(len(samples) + 2), str((phase - offset) % 4)]
        if move is not None:
            cmd.append(str(move))
        return np.frombuffer(subprocess.check_output(cmd), dtype=FRAME)

    def image(state):
        pixels = state["argb"][:144, :, 2::-1]
        return (pixels & 252) | (pixels >> 6)

    report = []
    nominal = game = render(0)
    offset = 0
    start = 0
    for i, (frame, ds, raw, shown) in enumerate(samples):
        timer = word(ds, 0x7746)
        current = game["meta"][i + offset]
        # El coste de dibujar puede consumir parte del último ciclo de una
        # página. Solo se corrige la alineación si el reloj real ya cruzó
        # el umbral nominal de la frase. No se consultan los píxeles.
        if current[5]:
            if current[6] == 0:
                start = timer
            elif (current[10] - current[6] == 3 and
                  (timer - start) % 65536 >= current[9] > current[6] * 2):
                offset += 1
                if offset > 1:
                    raise AssertionError(("Desfase superior a un ciclo", route, i))
                game = render(offset)
                start = timer
        native = game[i + offset]
        own = image(native)
        expected = palette(38)[np.frombuffer(raw, np.uint8).reshape((144, 320))]
        state = [*actor(ds, 1)[1:4], actor(ds, 2)[3], voice(ds)]
        meta = native["meta"].tolist()
        report.append({
            "fotograma": frame, "estado": state, "motor": meta, "ajuste": offset,
            "pagina": metrics(expected, own), "salida": metrics(shown, own),
            "nominal": min(metrics(expected, image(nominal[i]))[0], metrics(shown, image(nominal[i]))[0]),
            "fuego": actor(ds, 3)[5], "reloj": timer, "espera": word(ds, 0x5978),
            "control": [ds[0x3235], ds[0x4E06]],
        })
    return report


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
        report = {"nucleo": g.digest, "perfil": g.config, "rutas": {}}
        for state in ("mapa.estado", "muelle.estado"):
            shutil.copyfile(args.estados / state, g.path(state))
        for route, samples in runs(g):
            rows = compare(args.motor.resolve(), route, samples)
            report["rutas"][route] = rows
            num = sum(not min(r["pagina"][0], r["salida"][0]) for r in rows)
            states = sum(r["estado"] == r["motor"][1:6] for r in rows)
            print(route, len(rows), num, states)
    path = OUT / "vigia.json"
    path.write_text(json.dumps(report, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path)
    errors = [
        (route, r["fotograma"], r["estado"], r["motor"], r["pagina"], r["salida"])
        for route, rows in report["rutas"].items() for r in rows
        if r["estado"] != r["motor"][1:6] or (r["pagina"][0] and r["salida"][0])
    ]
    if errors:
        raise AssertionError(("Diferencias del mirador", len(errors), errors[:5]))


if __name__ == "__main__":
    main()
