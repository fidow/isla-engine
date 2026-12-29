"""R29. Contrasta el texto, el cruce ante el vendedor y la cámara de la calle baja."""
import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np

from partida_web_taberna import actor, fnv, metrics, page, palette, tracks, word


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_calle_vga"
FRAME = np.dtype([("meta", "<i4", 24), ("argb", "u1", (200, 320, 4))])


def walkers(ds):
    return {
        word(ds, base): (word(ds, base + 2), word(ds, base + 4))
        for i in range(20)
        if ds[0x6052 + i] and word(ds, 0x60CA + 2 * i) == 208
        for base in (0x6240 + 34 * i,)
    }


def seed(ds):
    return [int.from_bytes(ds[i:i + 4], "little") for i in (0x544C, 0x5564)]


def trace(history):
    def remember(h, q=None):
        if q is None:
            q = h.read()
        if word(q, 0x7738) != 35:
            return
        clock = word(q, 0x7746)
        if history and history[-1][1] == clock:
            history.pop()
        history.append((h.frame, clock, walkers(q), [actor(q, n)[3] for n in range(4, 9)], seed(q)))

    return remember


def trajectories(history, first):
    end = next(i for i, row in enumerate(history) if row[1] == first)
    current = history[end][2]
    result = []
    for n in sorted(current):
        start = end
        while start and n in history[start - 1][2]:
            start -= 1
        if not start:
            raise AssertionError(("Falta el sorteo inicial de LS 208", n, current[n]))
        _, _, _, headings, registers = history[start - 1]
        result.append([n, end - start, headings[n - 4], *registers])
    return result


def prepare(g):
    import ruta_vga_otis as route

    g.restore("fin_tesoro_mapa")
    route.pueblo(g)
    prior = {}
    history = []
    remember = trace(history)
    g.observers.append(remember)
    route.calle(g)
    g.snapshot("entrada")
    prior["entrada"] = list(history)
    g.step(186).click(5, 128).step(260)
    g.wait(lambda: g.control[1] and g.camera == 0 and not g.var(3), 8000).step(91)
    g.click(235, 130).step(160)
    if g.hero != (235, 130) or g.camera or g.room != 35:
        raise AssertionError(g.status())
    g.snapshot("calle")
    prior["calle"] = list(history)
    # El desplazamiento anterior decide el punto de arranque de la cámara.
    # En los dos casos restantes Guybrush parte junto al vendedor.
    history[:] = prior["entrada"]
    g.restore("entrada").step(185).click(79, 130, after=285).world(315, 130, after=240)
    if g.hero != (315, 130) or g.camera != 72:
        raise AssertionError(g.status())
    g.snapshot("junto")
    prior["junto"] = list(history)
    history[:] = prior["calle"]
    g.restore("calle").click(247, 130, after=285).world(315, 130, after=240)
    if g.hero != (315, 130) or g.camera != 152:
        raise AssertionError(g.status())
    g.snapshot("centro")
    prior["centro"] = list(history)
    g.observers.remove(remember)
    return prior


def record(g, route, item, previous):
    g.restore(route)
    history = list(previous)
    remember = trace(history)
    g.observers.append(remember)
    y = 157 + 8 * g.inventory.index(item)
    g.click(111, 165, after=15).click(190, y).step(21).move(319, 131)
    g.observers.remove(remember)
    samples = []
    prior = None

    def observe(h):
        nonlocal prior
        q = h.read()
        if not samples:
            remember(h, q)
        if prior and word(q, 0x7746) != word(prior[1], 0x7746):
            samples.append(prior)
        prior = h.frame, q, page(h, q), h.a.rgb().convert("RGB").tobytes()

    g.observers.append(observe)
    try:
        g.step(20).click(319, 131).step(521 if route == "centro" else 200)
    finally:
        g.observers.remove(observe)
    return samples, trajectories(history, word(samples[0][1], 0x7746))


def window_bits(q):
    return sum(int(bool(q[0x456A + 462 + i] & 240)) << i for i in range(10))


def compare(exe, item, samples, active):
    q = samples[0][1]
    age = actor(q, 1)[5]
    x = actor(q, 1)[1]
    camera = word(q, 0x394A) * 8
    start = next(i for i, (_, ds, _, _) in enumerate(samples) if actor(ds, 1)[1] > x)
    # La rata anima dos capas, de 23 y 11 celdas, con el mismo reloj.
    rate = {length: (cursor - 1) % length for cursor, length, *_ in tracks(q, 2)}
    rat = next(t for t in range(23 * 11) if t % 23 == rate[23] and t % 11 == rate[11])
    data = [item, age, start, len(samples), actor(q, 3)[5], actor(q, 10)[5], rat, window_bits(q), x, camera]
    slot = next(i for i in range(20) if q[0x6052 + i] and word(q, 0x60CA + 2 * i) == 47)
    wait = word(q, 0x6066 + 4 * slot)
    walker = word(q, 0x6240 + 34 * slot + 6)
    data.extend([wait, walker])
    data.extend(seed(q))
    data.extend([actor(q, walker)[3], len(active)])
    for path in active:
        data.extend(path)
    if active:
        walker = active[0][0]
    raw = subprocess.check_output([exe], input=" ".join(map(str, data)).encode("ascii"))
    game = np.frombuffer(raw, dtype=FRAME)
    report = []
    for (frame, ds, raw, crt), native in zip(samples, game, strict=True):
        expected = palette(35)[np.frombuffer(raw, np.uint8).reshape((144, 320))]
        visible = np.frombuffer(crt, np.uint8).reshape((200, 320, 3))[:144]
        pix = native["argb"][:144, :, 2::-1]
        own = (pix & 252) | (pix >> 6)
        state = [word(ds, 0x394A) * 8, *actor(ds, 1)[1:4], int(word(ds, 0x7762) == 1)]
        meta = native["meta"].tolist()
        # El cursor está a la derecha, en (319,131). Las dos primeras
        # franjas de ocho columnas permiten ver el recorte real del paso.
        left = np.s_[:, :16]
        y, x = np.where(np.any(expected != own, axis=2))
        points = [[int(a), int(b), expected[b, a].tolist(), own[b, a].tolist()]
                  for a, b in zip(x[:5], y[:5])]
        report.append({
            "fotograma": frame, "estado": state, "motor": meta,
            "diferencias": metrics(expected, own), "huella": fnv(expected),
            "huella_motor": fnv(own), "puntos": points,
            "borde_pantalla": metrics(visible[left], own[left]),
            "borde_pagina": metrics(visible[left], expected[left]),
            "puertas": [int(bool(ds[0x456A + j] & 240)) for j in (453, 452)],
            "ventanas": window_bits(ds), "reloj": word(ds, 0x7746), "espera": word(ds, 0x5978),
            "pose": actor(ds, 1)[4], "vendedor": actor(ds, 3)[1:6],
            "paseante": list(actor(ds, walker)[:6]),
            "colores": list(ds[0x556A + 16 * walker:0x556A + 16 * (walker + 1)]),
        })
    return {"inicio": data, "previos": walkers(q), "actor": walker, "lecturas": report}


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
        state = "fin_tesoro_mapa.estado"
        shutil.copyfile(args.estados / state, g.path(state))
        previous = prepare(g)
        for route in ("calle", "junto", "centro"):
            for item in (402, 410):
                result = compare(args.motor.resolve(), item, *record(g, route, item, previous[route]))
                rows = result["lecturas"]
                report["rutas"][f"{route}_{item}"] = result
                print(result["inicio"], len(rows), sum(not r["diferencias"][0] for r in rows))
    path = OUT / "calle.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(path)
    # Se conserva como discrepancia el límite de la segunda franja. La
    # copia conserva tres píxeles en su página interna que nunca aparecen
    # en vídeo. La reconstrucción dibuja el pie entero en el paso previo.
    def difference(r):
        if r["estado"] != [*r["motor"][1:5], r["motor"][6]]:
            return True
        p = r["paseante"]
        if p[0] != r["motor"][17] or (p[0] and p[1:4] != r["motor"][18:21]):
            return True
        if r["puertas"] != r["motor"][22:24]:
            return True
        if r["diferencias"][0]:
            return not (p[1:3] == [162, 88] and r["diferencias"] == [3, 8, 86, 9, 87]
                        and r["borde_pantalla"] == [0] and r["borde_pagina"] == r["diferencias"])
        if r["borde_pantalla"][0]:
            return not (p[1:3] == [160, 88] and r["borde_pantalla"] == [3, 8, 86, 9, 87])
        return False

    errors = [
        (item, r["fotograma"], r["estado"], r["motor"], r["diferencias"])
        for item, case in report["rutas"].items() for r in case["lecturas"]
        if difference(r)
    ]
    print("Ciclos distintos en el borde visible", sum(
        bool(r["borde_pantalla"][0]) for case in report["rutas"].values() for r in case["lecturas"]))
    if errors:
        raise AssertionError(("Diferencias en la calle", len(errors), errors[:5]))


if __name__ == "__main__":
    main()
