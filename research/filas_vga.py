"""R39. Medir las filas de Dar usando el ratón del original y una traza VGA del motor."""

import argparse
import json
import shutil
import tempfile
from pathlib import Path

from comparar_vga import START, checkpoints, pair
from partida_vga import Partida


def points():
    for y in (152, 160, 168):
        for x in range(174, 268):
            yield x, y + 4
        for offset in (-1, 0, 7, 8):
            yield 180, y + offset


def selected(slots, x, y):
    hits = [item for item, x0, y0, x1, height, _ in slots if x0 <= x < x1 and y0 <= y < y0 + height]
    if len(hits) > 1:
        raise AssertionError(("Filas solapadas", x, y, hits))
    return hits[0] if hits else 0


def circus(g):
    g.restore("opcion4").key("g", after=25)
    if g.room != 51 or g.inventory != [331, 333, 378]:
        raise AssertionError(g.status())
    g.snapshot("dar")
    for x, y in points():
        g.restore("dar").click(x, y, after=13).move(148, 105).step(18)
        # 108 también puede contener el objeto señalado sin haberlo elegido.
        # 110=132 indica que el verbo Dar espera al segundo objeto.
        yield x, y, g.var(108), g.var(110)


def boundaries(g):
    for name in ("opcion4", "cacerola", "bodega", "isla_playa"):
        for x, y in ((85, 193), (28, 191), (130, 193), (181, 160), (175, 160), (170, 175), (310, 165)):
            g.restore(name)
            old = g.inventory
            g.key("g", after=21).click(x, y, after=15)
            if old != g.inventory or g.var(107) != 3:
                raise AssertionError((name, x, y, g.status()))
            yield name, x, y, g.var(108), g.var(110)


def capture(opt):
    with tempfile.TemporaryDirectory() as tmp:
        with Partida(out=Path(tmp)) as g:
            for name in ("opcion4", "cacerola", "bodega", "isla_playa"):
                src = opt.inicio if name in ("opcion4", "cacerola") else opt.partida
                filename = name + ".estado"
                shutil.copyfile(src / filename, g.path(filename))
            return {
                "nucleo": g.digest,
                "discos": g.disks,
                "perfil": g.config,
                "carpa": list(circus(g)),
                "esquinas": list(boundaries(g)),
            }


def compare(data, path):
    events = pair(path, checkpoints(START))
    start = events["opcion4"]["before"]
    end = events["casco"]["before"]
    slots = start["slots"]
    if [r[0] for r in slots] != [331, 333, 378]:
        raise AssertionError(slots)
    if len(data["carpa"]) != 294 or [(x, y) for x, y, *_ in data["carpa"]] != list(points()):
        raise AssertionError("Malla incompleta")
    errors = []
    for x, y, obj, mode in data["carpa"]:
        expected = obj if mode == 132 else 0
        actual = selected(slots, x, y)
        if expected != actual:
            errors.append((x, y, expected, actual))
    limits = {}
    for y in (156, 164, 172):
        xs = [x for x, row, _, mode in data["carpa"] if row == y and mode == 132]
        limits[y] = [min(xs), max(xs)]
    print(path.name, "carpa", limits, len(data["carpa"]) - len(errors), "de 294")
    if errors:
        raise AssertionError(errors[:10])
    if end["verb"] != 3 or end["object"] != 333:
        raise AssertionError((end["verb"], end["object"]))
    # Este control auxiliar de cuatro escenas comprueba la copia. Solo
    # la malla de la carpa se compara aquí con las cajas exportadas por Isla.
    checks = data["esquinas"]
    if len(checks) != 28:
        raise AssertionError(len(checks))
    for name, x, y, obj, mode in checks:
        if (mode == 132) != ((x, y) == (181, 160)):
            raise AssertionError((name, x, y, obj, mode))
    print("Copia local", len(checks), "puntos de cocina, circo, bodega y playa")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("traza", type=Path, nargs="+")
    parser.add_argument("--inicio", type=Path, default=Path("build/partidas/inicio"))
    parser.add_argument("--partida", type=Path, default=Path("build/partidas/H-CMO-continua-f"))
    parser.add_argument("--muestras", type=Path, default=Path("build/filas_vga.json"))
    parser.add_argument("--releer", action="store_true")
    opt = parser.parse_args()
    if opt.releer:
        data = json.loads(opt.muestras.read_text(encoding="utf-8"))
    else:
        data = capture(opt)
        opt.muestras.parent.mkdir(parents=True, exist_ok=True)
        opt.muestras.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for path in opt.traza:
        compare(data, path)


if __name__ == "__main__":
    main()
