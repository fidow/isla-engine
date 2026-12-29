"""Cruce del mirador, seguimiento de SC 64 y salidas por 494 y 496."""
import argparse
import json
from pathlib import Path
import shutil
import sys

import numpy as np

from partida_web_taberna import actor, page, word
from partida_web_vigia import compare, voice


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_salidas"


def sample(g, action, coming=False):
    """Guardar toda la marcha, incluidas las lecturas durante el clic y la salida."""
    class Finished(Exception):
        pass

    samples = []
    prior = wait = None
    start = g.hero

    def observe(g):
        nonlocal prior, wait
        if wait and g.frame - wait[0] == 3:
            frame, ds, raw = wait
            wait = None
            if coming or samples or actor(ds, 1)[1:3] != start:
                shown = np.asarray(g.a.rgb().convert("RGB"))[:144].copy()
                samples.append((frame, ds, raw, shown))
        if g.room != 38:
            if samples and not wait:
                raise Finished
            return
        q = g.read()
        if q[0x4F78] != 38:
            return
        if prior and word(q, 0x7746) != word(prior[1], 0x7746):
            wait = prior
        prior = g.frame, q, page(g, q)

    g.observers.append(observe)
    try:
        action(g)
        g.wait(lambda: len(samples) >= 70, 1200)
    except Finished:
        pass
    finally:
        g.observers.remove(observe)
    return samples


def follow_merchant(g):
    import auditoria_seguimiento

    g.restore("ventas_espada")
    samples = sample(g, auditoria_seguimiento.seguir, coming=True)
    if g.room != 85 or not samples or any(ds[0x5BE7 + 11] != 85 for _, ds, _, _ in samples):
        raise AssertionError(("SC 64 tras la entrada del mirador", g.status()))
    # La orden de salir está documentada en seguir(g). Su aceptación depende
    # de la fase de lectura del ratón y de la llegada a (244,106).
    points = [actor(ds, 1)[1:3] for _, ds, _, _ in samples]
    stop = points.index((244, 106))
    move = next(i for i in range(stop + 1, len(points)) if points[i] != points[stop])
    return samples, move


def visit(g, entry, choice):
    if entry == "muelle":
        g.restore("vigia")
    else:
        g.restore("mapa").click(76, 115).wait(lambda: g.room == 38, 1800).step(355)
    g.move(209, 192).step(90)

    def order(g):
        if choice == "mirar":
            g.click(111, 165, after=19)
        x, y = {"escaleras": (247, 131), "camino": (313, 90), "mirar": (103, 83)}[choice]
        g.click(x, y, after=8).move(315, 194)

    rows = sample(g, order)
    if choice == "mirar":
        if sum(voice(q) == 1 for _, q, _, _ in rows) != 32:
            raise AssertionError((entry, choice, "Duración de la frase", g.status()))
    count = {"escaleras": (30, 17), "camino": (19, 32), "mirar": (70, 70)}[choice][entry == "mapa"]
    if len(rows) != count or g.room != {"escaleras": 33, "camino": 85, "mirar": 38}[choice]:
        raise AssertionError((entry, choice, len(rows), count, g.status()))
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motor", type=Path, required=True)
    parser.add_argument("--estados", type=Path, required=True)
    parser.add_argument("--tienda", type=Path, required=True)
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
        for path, state in ((args.estados, "mapa"), (args.estados, "vigia"), (args.tienda, "ventas_espada")):
            name = state + ".estado"
            shutil.copyfile(path / name, g.path(name))

        def verify(name, samples, move=None):
            rows = compare(args.motor.resolve(), name, samples, move)
            if move is not None:
                report["salida"] = move
                for row, (_, ds, _, _) in zip(rows, samples):
                    row["sala_tendero"] = ds[0x5BE7 + 11]
            report["rutas"][name] = rows
            matched = sum(not min(r["pagina"][0], r["salida"][0]) for r in rows)
            print(name, len(rows), matched, rows[0]["fotograma"], rows[-1]["fotograma"], flush=True)

        for entry in ("muelle", "mapa"):
            for choice in ("escaleras", "camino", "mirar"):
                verify(entry + "_" + choice, visit(g, entry, choice))
        verify("guia", *follow_merchant(g))
    path = OUT / "salidas.json"
    path.write_text(json.dumps(report, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path)
    errors = [
        (route, r["fotograma"], r["estado"], r["motor"], r["pagina"], r["salida"])
        for route, rows in report["rutas"].items() for r in rows
        if r["estado"] != r["motor"][1:6] or (r["pagina"][0] and r["salida"][0]) or r["ajuste"]
    ]
    if errors:
        raise AssertionError(("Diferencias en las salidas", len(errors), errors[:5]))


if __name__ == "__main__":
    main()
