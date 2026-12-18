"""Trayectorias del protagonista en el suelo variable de la sala 39."""
import json
import subprocess
import sys
from struct import unpack
from sonda_cuevas import ROOT, trial, table, Original, require


def cases(crossing=None):
    pieces = json.loads((ROOT / "game/rooms/laberinto.json").read_bytes())
    objects = {o["id"]: o for o in json.loads((ROOT/"game/rooms/0039.json").read_bytes())["objects"]}
    sa = next((ROOT/"src/salas").glob("*/LE/LF_0039/RO/SA")).read_bytes()
    scales = [table(Original(), unpack("<4H", sa[i:i+8])) for i in (6, 14)]
    for l, west in enumerate(pieces[:10], 1):
        for r, east in enumerate(pieces[10:], 11):
            if west["group"] != east["group"]:
                continue
            active = {0, 1, 3, *west["areas"], *east["areas"]}
            doors = {538: objects[538]["approach"]}
            for n, x, y, *_ in west["layers"]+east["layers"]:
                if 507 <= n <= 510:
                    dx, dy = objects[n]["approach"]
                    doors[n] = x+dx, y+dy
            if len(doors)==1:
                continue
            for door, point in doors.items():
                start = (585, 53) if door==538 else point
                orders = [(start, 0 if door==538 else 2, (316 if start[0]<320 else 323, y))
                          for y in (53,117)]
                if door==538 and not crossing:
                    orders.append((point, 2, start))
                for origin, face, goal in orders:
                    options = {"motion": crossing} if crossing else {}
                    row = trial(active, scales, origin, goal, 255, face, (8,2), probe=False, **options)
                    frames = row["frames"]
                    yield (l, r, *origin, face, *goal), frames if crossing else [f[:4] for f in frames]


def compare(exe, rows):
    data = "".join(" ".join(map(str, key))+"\n" for key,_ in rows)
    result = subprocess.check_output([exe, "--marcha-cuevas"], text=True, input=data)
    total = 0
    for (key, ref), line in zip(rows, result.splitlines(), strict=True):
        values = list(map(int, line.split()))
        actual = [values[i:i+4] for i in range(0,len(values),4)]
        expected = [list(f) for f in ref]
        require(len(expected) == len(actual), (key, len(expected), len(actual)))
        for cycle, (sample, original) in enumerate(zip(actual, expected), 1):
            require(sample == original, (key, cycle, sample, original))
        total += len(ref)
    print(f"OK {len(rows)} trayectos, {total} ciclos de posición, orientación y zona")


if __name__ == "__main__":
    rows = list(cases())
    require(len(rows) == 140, len(rows))
    entrances = [frames for key, frames in rows if key[2] == 612]
    require(len(entrances) == 24, "entradas por 538")
    for steps in entrances:
        require([f[0] for f in steps] == [605,599,594,588,585], steps)
    compare(sys.argv[1], rows)
