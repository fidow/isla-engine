"""Mide la transición audible del mirador a la cartela y al muelle."""
import argparse
from ctypes import string_at
import json
from pathlib import Path
import struct
import subprocess
import sys
from tempfile import TemporaryDirectory

from auditoria_sonido_rutas import CORE, ROOT, Capture, Partida, driver_base, ms

CASES = {"completa": 0, "escape": 46, "izquierdo": 46, "derecho": 46, "intro": 46,
         "temprano": 5, "tarde": 87, "izquierdo_largo": 46, "derecho_largo": 46,
         "izquierdo_inicio": 5, "derecho_final": 87}


def run(args):
    with TemporaryDirectory(dir=ROOT / "build") as directory:
        with Partida(args.core, ROOT / "MONKEY", directory) as g:
            g.start().wait(lambda: g.room == 38, 14000)
            c = Capture(g)
            cycles = []
            clocks = []
            marks = []
            actions = []
            previous = None

            def observe(g):
                nonlocal previous
                timer = g.w(0x7746)
                frame = g.frame-c.start
                pos = g.a.samples-c.origin
                room = g.room
                if previous and room == previous[0] == 96 and timer != previous[1]:
                    cycles.append(frame)
                previous = room, timer
                active = tuple(n for n in (104, 108) if g.b(0x5b18+n) & 127)
                state = room, active
                if not marks or marks[-1][2:] != state:
                    marks.append((frame, pos, *state))
                if room == 96 or c.songs[-1][-1] == 104:
                    base = driver_base(g)
                    frac = int.from_bytes(string_at(base+12, 2), "little")
                    bars, sub = struct.unpack("<HH", string_at(base+0x16a, 4))
                    tempo = string_at(base+0x3cf, 1)[0]
                    clocks.append((frame, pos, c.songs[-1][-1], tempo, 120*bars+sub, frac))

            g.observers.append(observe)
            if CASES[args.case]:
                g.wait(lambda: len(cycles) >= CASES[args.case], 6800)
                actions.append((g.frame-c.start, g.a.samples-c.origin))
                if args.case.startswith(("izquierdo", "derecho")):
                    g.click(160, 80, right=args.case.startswith("derecho"), after=0,
                            hold=24 if args.case.endswith("largo") else 6)
                else:
                    g.key(13 if args.case == "intro" else 27, after=0)
            g.wait(lambda: g.room == 33 and g.control == (1,1)
                   and g.hero[0] > 300 and g.camera == 184, 8500).step(50)
            g.observers.remove(observe)
            report = c.report(g)
    t0, p0, _ = next(entry for entry in c.rooms if entry[2] == 96)
    dock, dock_pos, _ = next(entry for entry in c.rooms if entry[2] == 33)
    song = next((t for t in report["music"] if t["ad"] == 104), None)
    if song:
        ticks = [row for row in clocks if row[2] == 104]
        first, last = ticks[0], ticks[-1]
    result = dict(frame=c.start+t0, cycles=len(cycles), frames=dock-t0, ms=ms(dock_pos-p0),
                  orders=[[f-t0, ms(p-p0), ids, track] for f, p, ids, track in c.cues],
                  songs=[[f-t0, ms(p-p0), n] for f, p, n in c.songs],
                  flags=[[f-t0, ms(p-p0), *row] for f, p, *row in marks],
                  actions=[[f-t0, ms(p-p0)] for f, p in actions], arrival=c.section(dock_pos, c.samples),
                  slot2=[[f-t0, state] for f, _, state in c.frozen],
                  fx=report["fx_frames"], card=report["card"], music=song,
                  counter=[first[3:], last[3:]] if song else [],
                  silence_ms=[[round(start-ms(p0),3), duration] for start,duration in report["silence_ms"]])
    skipped = args.case in ("escape", "temprano", "tarde")
    expected = CASES[args.case]+1 if skipped else 92
    if len(cycles) != expected or report["fx_frames"] or report["simultaneous_frames"]:
        raise AssertionError(("ciclos y mezcla", args.case, result))
    if [n for _, _, n in c.songs if n] != [108, 104] or c.songs[-1][-1]:
        raise AssertionError(("orden del controlador", args.case, result))
    if not any(tuple(ids) == (104,) and song == 108 for _, _, ids, song in c.cues):
        raise AssertionError(("falta 104 en cola", args.case, c.cues))
    if not skipped and not (9200 < song["ms"] < 9320):
        raise AssertionError(("duración de 104", args.case, song))
    if (result["arrival"]["tail_ms"] or 0) < 10000:
        raise AssertionError(("marcha sin silencio", args.case, result))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--core", type=Path, default=CORE)
    args = parser.parse_args()
    if args.case:
        print(json.dumps(run(args)))
    else:
        results = {}
        for case in CASES:
            cmd = [sys.executable, "-B", "-X", "utf8", __file__, "--core", args.core, "--case", case]
            out = subprocess.check_output(cmd, encoding="utf-8")
            results[case], = [json.loads(line) for line in out.splitlines() if line.startswith("{")]
        print(json.dumps(results, indent=2))


if __name__ == "__main__":
    main()
