"""Cruce del muelle y cuadros VGA de la iglesia con una partida íntegra.

Las capturas y la tabla de diferencias se quedan en la carpeta privada.
La sonda lee la posición de los actores y los registros sin escribirlos.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
from shutil import copyfile
from subprocess import run

import numpy as np
from partida_vga import Partida


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def signed(value):
    return (value + 32768) % 65536 - 32768


def frames(game, limit, read, done):
    # Var[11] se actualiza al principio del ciclo. El primer cuadro
    # del siguiente aún conserva la imagen ya compuesta del anterior.
    timer = game.var(11)
    samples = []
    for _ in range(limit):
        if game.var(11) != timer:
            row = samples[-2] if len(samples) >= 2 else samples[-1]
            yield row, np.asarray(game.a.rgb().convert("RGB"))
            if done(row):
                return
            timer = game.var(11)
            samples = []
        samples.append(read())
        game.step()
    raise TimeoutError(game.status())


def motion(exe):
    table = {}
    output = run([exe], capture_output=True, check=True, text=True)
    for line in output.stdout.splitlines():
        key, cycle, *row = map(int, line.split())
        table.setdefault(key, []).append(row)
        require(len(table[key]) == cycle, (key, cycle))
    return table


def render(game, exe, rows, coins):
    out = game.path("motor.rgba")
    cmd = [exe, "--iglesia", out, str(coins)]
    data = "".join(" ".join(map(str, row)) + "\n" for row in rows)
    task = run(cmd, input=data, capture_output=True, check=True, text=True)
    state = [list(map(int, row.split())) for row in task.stdout.splitlines()]
    packed = np.fromfile(out, dtype="<u4").reshape(len(rows), 200, 320)
    rgb = np.stack([(packed >> n).astype(np.uint8) for n in (16, 8, 0)], axis=-1)
    return state, rgb


def different(capture, frame, mouse):
    # Ambos adaptadores expanden de forma distinta los dos bits bajos.
    changed = np.any((capture >> 2) != (frame >> 2), axis=-1)
    x, y = mouse
    changed[max(0, y-10):y+11, max(0, x-10):x+11] = False
    return changed


def docks(g, restore, table):
    paths = {}
    for x in (3, 315):
        restore("melee").click(x, 92, after=1)

        def sample():
            a, b = g.actor(1), g.actor(7)
            menu = g.var(3) == 0 and g.control[1] and g.var(32) == 14 and g.var(229) == 53
            return [g.frame, signed(a["x"]), a["face"], b["x"] if b["room"] == 83 else -1,
                    g.speech[:20], int(menu), g.w(0x5108), g.w(0x536C)]

        rows = []
        for raw, rgb in frames(g, 1600, sample, lambda r: r[5]):
            time, hero, facing, pirate, text, menu, cx, cy = raw
            if hero == 80 and not rows:
                continue
            # Al terminar la lectura aún queda una cadena en memoria
            # durante un ciclo. Contar solo la tinta visible del texto.
            pixels = int((rgb[35:60, :, 1] > 220).sum())
            phrase = next((i + 1 for i, t in enumerate(("¡La", "¡Anda", "¡Oye", "¡Un minuto"))
                           if text.startswith(t) and pixels), 0)
            rows.append([time, hero, facing, pirate, phrase, menu, pixels, cx, cy])
            if phrase == 1:
                require((cx, cy, pixels) == (130, 50, 387), ("LS 205", rows[-1]))
        require([v[1:6] for v in rows] == table[x], ("LF 83", x, len(rows), len(table[x])))
        paths[x] = rows
    return paths


def throw(g, restore, table):
    replies = {}
    for n in range(1, 5):
        restore("pirata_muelle").key(str(n), after=6)

        def sample():
            a, b = g.actor(1), g.actor(7)
            return [g.frame, a["x"], a["face"], b["x"] if b["room"] == 83 else -1,
                    a["pose"] if a["suit"] == 101 else 0, g.b(0x456A + 966) >> 4,
                    b["pose"], g.var(32)]

        rows = []
        for raw, _ in frames(g, 1800, sample, lambda r: r[-1] == 4):
            rows.append(raw)
        script = table[100+n]
        start = next(i for i, row in enumerate(rows) if row[4] == 6)
        action = next(i for i, row in enumerate(script) if row[3] == 6)
        require([r[1:6] for r in rows[start:]] == script[action:], ("LS 204", n, start, action))
        replies[n] = dict(lectura=[start, action], muestras=rows)
    return replies


def church(g, restore, exe):
    restore("iglesia_pts").world(544, 95, after=1)
    g.wait(lambda: g.room == 78 and g.actor(9)["room"] == 78, 5000, 1)
    coins = g.var(194)
    images, states = [], []

    def sample():
        hero, guest = g.actor(1), g.actor(7)
        candles = sum((g.b(0x456A + 829+i) >> 4) << i for i in range(8))
        return [g.frame, g.var(11), signed(hero["x"]), hero["y"], hero["face"],
                signed(guest["x"]), guest["room"], g.var(32), g.control[1], candles, g.mouse]

    def done(row):
        return row[6] != 78 and row[7] == 14 and row[8]

    for state, image in frames(g, 2400, sample, done):
        states.append(state)
        images.append(image)
    table, engine = render(g, exe, [[r[9]] for r in states], coins)
    start = next(i for i, row in enumerate(states) if row[6] == 78 and row[7] == 14)
    require(len(states)-start == 25, ("número de cuadros de LS 203", start, len(states)))
    report = []
    for i, (state, row, shot, model) in enumerate(zip(states, table, images, engine, strict=True)):
        require(state[2:5] == row[1:4], ("andando", i, state, row))
        if state[6] == 78:
            require(state[5] == row[5], ("invitado", i, state, row))
        elif i < start:
            require(row[6] == -1, ("inicio de LS 203", i, row))
        diff = different(shot, model, state[-1])
        changed = [int(stripe.sum()) for stripe in (diff[:96], diff[96:144], diff[144:])]
        report.append([state, row, changed])
        if i >= start:
            require(not diff.any(), ("ceremonia", i, changed))
    return dict(inicio=start, saldo=coins, ciclos=report)


def baggage(g, restore):
    results = {}
    for location in ("melee", "tras_muelle", "iglesia_ext", "cerveza"):
        restore(location).step(3)
        screen = np.asarray(g.a.rgb().convert("RGB"))
        for index, obj in enumerate(g.inventory):
            y = 152 + 8*index
            xs = np.nonzero(np.any(screen[y:y+8, 160:] != 0, axis=2))[1]+160
            first, last = int(xs.min()), int(xs.max())
            rows = []
            for x in (174, 175, 176, 177, last-1, last, last+1, last+2, last+3):
                restore(location).key("g" if index == 0 else "u", after=20)
                g.click(x, y+3, after=70)
                rows.append([x, y+3, g.var(107), g.var(108), g.var(110)])
                require((g.var(110) != 0) == (176 <= x <= last+1), (location, obj, last, rows[-1]))
            results[location + "_" + str(obj)] = dict(tinta=[first, last], clics=rows)
    for verb in "ocsywptgulnf":
        restore("tras_muelle").key(verb, after=29).key("2", after=52)
        results[verb] = [g.var(107), g.var(108), g.var(110), g.speech]
    for verb in "gu":
        for first in "12":
            for second in "12":
                restore("tras_muelle").key(verb, after=29).key(first, after=29).key(second, after=80)
                expected = "" if first == second else (
                    "Ahora no." if verb == "u" else "Eso no parece funcionar.")
                require(g.speech == expected, (verb, first, second, g.speech))
                results[verb+first+second] = g.speech
    return results

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("motor")
    parser.add_argument("partida", type=Path)
    parser.add_argument("--prefijo", default="")
    parser.add_argument("--salida", type=Path, default=Path("build/privado/auditoria_boda"))
    parser.add_argument("--casos", nargs="+", choices=("muelle", "respuestas", "iglesia", "bolsa"),
                        default=("muelle", "respuestas", "iglesia", "bolsa"))
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    table = motion(args.motor)
    with Partida(out=args.salida) as game:
        def restore(name):
            copyfile(args.partida / (args.prefijo + name + ".estado"), game.path("inicio.estado"))
            return game.restore("inicio")

        dispatch = {
            "muelle": lambda: docks(game, restore, table),
            "respuestas": lambda: throw(game, restore, table),
            "iglesia": lambda: church(game, restore, args.motor),
            "bolsa": lambda: baggage(game, restore),
        }
        for case in args.casos:
            audit = dispatch[case]()
            game.path(case + ".json").write_text(json.dumps(audit, ensure_ascii=False), encoding="utf-8")
            print("OK", case, flush=True)


if __name__ == "__main__":
    main()
