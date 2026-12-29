"""Coteja los dos sorteos ambientales de los mapas con la trayectoria de LS 200.

Usa los puntos costa_* de auditoria_litoral.py. Las posiciones y el estado del
generador se leen una sola vez al inicio de cada prueba de Isla Engine.
"""
import argparse
from pathlib import Path
import json
from struct import unpack_from
import subprocess


CASES = ("costa_2", "costa_2b", "costa_isla_mono_mapa", "costa_3",
         "costa_4b3", "costa_5b", "costa_6b")


def read_cycle(g):
    data = g.read(0, 65536)

    def word(address):
        return unpack_from("<H", data, address)[0]

    def dword(address):
        return unpack_from("<I", data, address)[0]

    roam = [(data[0x6052+i], dword(0x6002+4*i)) for i in range(1, 10)
            if data[0x6052+i] and word(0x60ca+2*i) == 200]
    return (word(0x7730+22), word(0x3d1a+4), word(0x3d8e+4), data[0x4e24+2],
            data[0x4dce+2], data[0x4f54+2], data[0x3108+2], roam,
            (dword(0x544c), dword(0x5564)))


def capture(g, name, count=85):
    g.restore(name)
    rows = []
    for _ in range(8000):
        cur = read_cycle(g)
        if rows and rows[-1][0] == cur[0]:
            rows[-1] = cur
        else:
            rows.append(cur)
            if len(rows) == count + 1:
                return rows[:-1]
        g.step()
    raise AssertionError(name)


def movement_start(rows):
    for i, row in enumerate(rows[1:], 1):
        if row[4] and not rows[i-1][4]:
            return i - 1
    raise AssertionError("LS 200 no arrancó")


def prepare(base, state):
    requests, samples = [], []
    for name in CASES:
        meta = json.loads((base/(name+".json")).read_text(encoding="utf-8"))
        room, hero = meta["room"], meta["hero"]
        sectors = (2 + int(room == 4)) if hero["suit"] == 4 else 0
        late = int(next(s[0] for s in meta["slots"] if s[3] == 24) > 1)
        rows = state[name]
        start = movement_start(rows) if room == 2 else 0
        item = rows[start]
        samples.append((name, room, rows[start+1:], start))
        data = (room, sectors, late, hero["x"], hero["y"], hero["face"],
                *item[1:4], item[6], *item[-1], len(rows)-start-1)
        requests.append(" ".join(map(str, data)))
    return {name: dict(entrada=req, inicio=start,
                       ciclos=[list(row[1:4])+list(row[-1]) if room == 2 else list(row[-1])
                               for row in rows])
            for req,(name,room,rows,start) in zip(requests,samples,strict=True)}


def verify(ref, exe):
    assert set(ref) == set(CASES)
    assert sum(len(c["ciclos"]) for c in ref.values()) == 576
    requests = [ref[name]["entrada"] for name in CASES]
    process = subprocess.run([exe], input="\n".join(requests)+"\n",
                             text=True, capture_output=True, check=True)
    lines = iter(process.stdout.splitlines())
    errors = 0
    for name in CASES:
        case = ref[name]
        rows, start = case["ciclos"], case["inicio"]
        assert len(rows) == 84-start
        bad = []
        for tick, row in enumerate(rows, 1):
            values = list(map(int, next(lines).split()))
            assert values[0] == tick and len(values) == 7
            actual = values[1:6] if case["entrada"].split()[0] == "2" else values[4:6]
            if actual != row:
                bad.append((tick+start, actual, row))
        print(name, "inicio", start, "ciclos", len(rows), "errores", len(bad),
              "primero", bad[:1] or "-")
        errors += len(bad)
    assert next(lines, None) is None
    assert errors == 0, errors


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--ruta", type=Path, default=Path("build/playa"))
    cli.add_argument("--motor", type=Path, required=True)
    group = cli.add_mutually_exclusive_group()
    group.add_argument("--capturar", action="store_true")
    group.add_argument("--repetir", type=Path)
    cli.add_argument("--salida", type=Path)
    args = cli.parse_args()
    file = args.ruta/"litoral"/"ls200.json"
    if args.capturar:
        from partida_vga import Partida
        with Partida(out=args.ruta) as source:
            data = {n: capture(source, n) for n in CASES}
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(json.dumps(data), encoding="utf-8")
    ref = (json.loads(args.repetir.read_text(encoding="utf-8")) if args.repetir else
           prepare(args.ruta, json.loads(file.read_text(encoding="utf-8"))))
    verify(ref, args.motor)
    if args.salida:
        args.salida.write_text("{\n" + ",\n".join(
            "  " + json.dumps(name) + ": " + json.dumps(case)
            for name, case in ref.items()) + "\n}"+"\n", encoding="utf-8", newline="\n")
