"""Cámara y marcha en LF 12. Coteja la copia completa con el modo clásico.

python research/auditoria_explanada.py build/explanada.exe
python research/auditoria_explanada.py build/explanada.exe --original
"""

import argparse
import hashlib
import json
from pathlib import Path
from shutil import copyfile
import subprocess
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]
REFERENCE = Path(__file__).with_suffix(".json")


def check(ok, *info):
    if not ok:
        raise AssertionError(info)


def restore(g, folder, name):
    copyfile(folder / f"isla_{name}.estado", g.path("inicio.estado"))
    g.restore("inicio")


def state(g):
    return [g.room, *g.hero, g.actor(1)["face"], g.camera]


def capture(g, folder, mode):
    from ruta_vga_isla import Isla

    restore(g, folder, "explanada")
    route = Isla(g, lambda _: None)
    rows, orders = {}, []
    extra = 140 if mode == "pausada" else 0

    def sample(game):
        # Al final del ciclo se ve la cámara en franjas. Var[2] aún puede
        # contener el centro de la vista del ciclo anterior.
        rows[game.var(11)] = (state(game), game.actor(1)["moving"])

    def act(x, y, kind, room=12):
        orders.append((len(rows), x, y, kind))
        if kind == "copy":
            g.click(x, y, after=160)
            g.wait(lambda: g.actor(2)["suit"] == 74 and g.actor(2)["pose"] == 9, 2900, 4)
            route.libre(12)
        else:
            route.paso(x, y, room)
        g.step(extra)

    def inputs():
        # Reutilizar la bitácora hasta el balanceo. Solo se envían teclado
        # y ratón. Restaurar el núcleo ya ha consumido un cuadro de vídeo.
        with (folder / "isla_balanceo.estado").open("rb") as source:
            meta = json.loads(source.readline())
        for event in meta["events"][len(g.events):]:
            delay = event["frame"] - g.frame
            check(delay >= -1, folder, event, delay)
            g.step(max(0, delay))
            if event["type"] == "move":
                g.move(event["x"], event["y"])
            elif event["type"] == "key":
                check(event["key"] == "y", event)
                g.key("y", after=0, hold=event["hold"])
            else:
                check(event["type"] == "click" and event["button"] == "left", event)
                x, y = event["x"], event["y"]
                orders.append((len(rows), x, y, {129:"walk", 55:"pull", 132:"copy"}[y]))
                g.click(x, y, after=0, hold=event["hold"])
        g.step(meta["frame"] - g.frame)
        check((g.actor(2)["suit"], g.actor(2)["pose"]) == (74, 9), folder, g.status())

    sample(g)
    g.observers.append(sample)
    try:
        if mode == "registrada":
            inputs()
        else:
            for i in range(5):
                if g.hero[0] >= 550:
                    break
                if mode == "borde" and i == 3:
                    g.step(14)
                act(315, 129, "walk")
            g.key("y", after=23)
            act((652 if mode == "borde" else 660) - g.camera, 55, "pull")
            act(204, 132, "copy")
        for _ in range(7):
            if g.camera + 319 >= 810:
                break
            act(315, 129, "walk")
        act(810 - g.camera, 52, "gate", 69)
        act(1, 134, "towards", 69)
        act(6, 130, "return")
        for _ in range(9):
            if g.room != 12:
                break
            act(2, 129, "west", 5 if g.camera + 2 < 184 else 12)
        check(g.room == 5, folder, g.status())
    finally:
        g.observers.remove(sample)

    # La orden de marcha efectiva puede llegar después del clic físico.
    # Medir los intervalos entre salidas sin imponer la cámara al motor.
    ticks, moving = zip(*rows.values())
    starts = [next(i for i in range(before, len(rows)) if moving[i])
              for before, *_ in orders] + [len(rows)]
    result = []
    for i, (_, x, y, kind) in enumerate(orders):
        begin, end = starts[i:i+2]
        check(begin < end, folder, orders)
        if kind == "copy":
            # LS 205 empieza tras el tercer paso de la orden de marcha.
            clock = list(rows)[begin:end]
            elapsed = (clock[13] - clock[3]) % 65536
            check(elapsed in (61, 62), folder, elapsed)
        result.append(dict(order=[x, y, end-begin, kind], rows=ticks[begin:end]))
    return dict(entry=ticks[0], events=result)


def entrance(g, folder):
    from ruta_vga_isla import Isla

    restore(g, folder, "mono_salida")
    route = Isla(g, lambda _: None)
    route.paso(124, 3, 4)
    route.paso(308, 132, 5)
    frames = {}

    def sample(game):
        if game.room == 12:
            frames[game.var(11)] = state(game)

    g.observers.append(sample)
    try:
        route.paso(231, 96, 12, espera=380)
    finally:
        g.observers.remove(sample)
    return list(frames.values())[:7]


def targets(g, folder):
    from ruta_vga_isla import Isla

    route = Isla(g, lambda _: None)
    points = []
    for stage, name in enumerate(("explanada", "nariz", "balanceo", "este")):
        restore(g, folder, name)
        if stage == 3:
            route.paso(231, 96, 12)
        if stage in (0, 3):
            for _ in range(5):
                if g.hero[0] >= 550:
                    break
                route.paso(315, 129, 12)
            g.step(175)
        for y in (47, 48, 55, 56, 63, 64, 78, 95, 96):
            for x in (645, 648, 652, 655, 656, 660, 667, 671, 672, 679, 680):
                g.move(x - g.camera, y).step(21)
                points.append([stage, x, y, g.var(180)])
    return points

def original():
    from partida_vga import Partida

    build = ROOT / "build"
    folders = sorted(p.parent for p in (build / "partidas").glob("*/creditos.estado"))
    check(len(folders) == 24, "Faltan partidas de referencia", len(folders))
    cases = {}
    folder = folders[0]
    with TemporaryDirectory(dir=build) as temp, Partida(out=Path(temp)) as g:
        entry = entrance(g, folder)
        points = targets(g, folder)
        for mode in ("pausada", "borde"):
            cases[mode] = capture(g, folder, mode)
        for folder in folders:
            cases[folder.name] = capture(g, folder, "registrada")
    return dict(entry=entry, targets=points, cases=cases)


def probe(exe, args=(), text=""):
    output = subprocess.check_output([exe, *args], input=text, text=True)
    return [list(map(int, row.split())) for row in output.splitlines()]


def digest(rows):
    return hashlib.sha256(json.dumps(rows, separators=(",", ":")).encode()).hexdigest()


def compact(data):
    cases = {}
    for name, route in data["cases"].items():
        events = route["events"]
        rows = [route["entry"], *(row for e in events for row in e["rows"])]
        camera = next(e["rows"][-1][4] for e in events if e["order"][3] == "pull")
        cases[name] = dict(orders=[e["order"] for e in events], camera=camera, sha256=digest(rows))
    return dict(entry=data["entry"], targets=data["targets"], cases=cases)


def compare(exe, ref, live=None):
    entry = [row[:5] for row in probe(exe, ["--entrada"])]
    check(entry == ref["entry"], "Entrada", entry, ref["entry"])
    points = ref["targets"]
    text = "".join(f"{stage} {x} {y}\n" for stage, x, y, _ in points)
    hits = probe(exe, ["--objetos"], text)
    for (stage, x, y, want), (got,) in zip(points, hits, strict=True):
        check(want == got, "Objeto", stage, x, y, want, got)

    seen, cycles = set(), 0
    for name, route in ref["cases"].items():
        text = "".join(f"{x} {y} {n} {int(kind == 'pull')}\n" for x, y, n, kind in route["orders"])
        out = probe(exe, text=text)
        rows = [row[:5] for row in out]
        check(rows[0] == entry[-1] and rows[-1][0] == 5, name, rows[0], rows[-1])
        offset = 1
        for i, (_, _, n, kind) in enumerate(route["orders"]):
            if live is not None:
                expected = live["cases"][name]["events"][i]["rows"]
                for j, (want, got) in enumerate(zip(expected, rows[offset:offset+n], strict=True)):
                    check(want == got, name, kind, i, j, want, got)
            offset += n
            last = out[offset-1]
            if kind == "pull":
                check(last[4:] == [route["camera"], 1, 0], name, kind, last)
                seen.add(last[4])
            if kind == "copy":
                check(last[4:] == [route["camera"], 0, 1], name, kind, last)
            if kind == "gate":
                check(last[:5] == [69, 186, 120, 1, 24], name, kind, last)
        check(offset == len(rows) and digest(rows) == route["sha256"], name, "Secuencia distinta")
        cycles += offset - 1
    print(f"LF 12. Entrada {len(entry)} ciclos, {len(points)} blancos, "
          f"{len(ref['cases'])} recorridos, {cycles} ciclos. Cámaras {sorted(seen)}.")


def write_reference(ref):
    # Una línea por fila de puntos y por partida para revisar los cambios.
    def encode(v):
        return json.dumps(v, separators=(",", ":"))

    points = ref["targets"]
    groups = [encode(points[i:i+11])[1:-1] for i in range(0, len(points), 11)]
    cases = [encode(name) + ":" + encode(route) for name, route in ref["cases"].items()]
    text = ('{\n  "entry":' + encode(ref["entry"]) + ',\n  "targets":[\n    ' +
            ',\n    '.join(groups) + '\n  ],\n  "cases":{\n    ' +
            ',\n    '.join(cases) + '\n  }\n}\n')
    REFERENCE.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("exe", type=Path)
    parser.add_argument("--original", action="store_true", help="Repetir la captura en las partidas locales")
    parser.add_argument("--guardar", action="store_true", help="Actualizar el registro tras comprobarlo")
    args = parser.parse_args()
    if args.guardar and not args.original:
        parser.error("--guardar requiere --original")
    source = original() if args.original else None
    reference = compact(source) if source is not None else json.loads(REFERENCE.read_bytes())
    compare(args.exe.resolve(), reference, source)
    if args.guardar:
        write_reference(reference)
