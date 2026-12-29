"""Contrasta guardar y recuperar por el menú real de F5, sin escribir audio."""
import argparse
from ctypes import string_at
import json
from pathlib import Path
import shutil
import subprocess
import sys
from tempfile import TemporaryDirectory

from auditoria_sonido_rutas import CORE, ROOT, Capture, Partida, driver_base, ms
from guardado_vga import cargar, grabar

# Estado de partida, pasos extra, cuadros hasta F5 y tema al abrir el menú.
CASES = {
    "agua": ("agua", 0, 120, 0), "cubierta": ("cubierta_fantasma", 0, 120, 111),
    "iglesia": ("iglesia_ext", 0, 120, 103), "carta": ("carta", 0, 120, 117),
    "muelle117": ("carta", 0, 5, 117), "muelle118": ("carta", 0, 650, 118),
    "epilogo117": ("epilogo", 0, 120, 117), "epilogo118": ("epilogo", 5000, 120, 118),
}


def run(args):
    with TemporaryDirectory(dir=ROOT / "build") as directory:
        name, extra, delay, song = CASES[args.case]
        file = name + ".estado"
        shutil.copyfile(args.states / file, Path(directory) / file)
        with Partida(args.core, ROOT / "MONKEY", directory) as g:
            g.restore(name)
            if args.case.startswith("muelle"):
                g.click(315, 120, after=595)
            g.step(extra)
            c = Capture(g)
            room = g.room
            marks = {}

            def mark(key):
                cursor = int.from_bytes(string_at(driver_base(g), 2), "little")
                marks[key] = dict(frame=g.frame-c.start, song=c.songs[-1][-1], cursor=cursor,
                                  driver=g.w(0x2286), var48=g.var(48))

            g.step(delay)
            mark("menu")
            size = grabar(g, 3).stat().st_size
            g.step(60)
            mark("saved")
            cargar(g, 3)
            mark("loaded")
            g.step(350)
            mark("end")
            measured = c.report(g)
            if (room != g.room or marks["menu"]["song"] != song
                    or any(marks[k]["song"] != song for k in ("loaded", "end"))
                    or marks["end"]["driver"] != 3):
                raise AssertionError((args.case, marks))
    result = dict(room=room, frames=measured["frames"], bytes=size,
                  marks=marks, tracks=[[f, n] for f, _, n in c.songs])
    if not song:
        if c.restarts or measured["fx_frames"]:
            raise AssertionError(("sonido inesperado", c.songs, c.fx))
        result["quiet"] = c.section(0, c.samples)
    else:
        (_, stop, silent), (_, onset, restored) = c.songs[-2:]
        marker, _, cursor = c.restarts[-1]
        if (silent or restored != song or marker <= marks["saved"]["frame"]
                or cursor != 153 or marks["menu"]["cursor"] <= cursor):
            raise AssertionError(("reinicio", args.case, c.restarts, c.songs))
        if args.case == "muelle117" and marks["saved"]["song"] != 118:
            raise AssertionError(("el tema tiene que cambiar antes de cargar", marks))
        resumed = c.section(onset, c.samples)
        if resumed["first_ms"] is None:
            raise AssertionError(("sin salida tras la recarga", args.case))
        result.update(gap_ms=ms(onset-stop), first_cursor=cursor, resumed=resumed)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--states", type=Path, required=True)
    parser.add_argument("--core", type=Path, default=CORE)
    parser.add_argument("--case", choices=CASES)
    args = parser.parse_args()
    if args.case:
        print(json.dumps(run(args)))
    else:
        data = {}
        for case in CASES:
            command = [sys.executable, "-B", "-X", "utf8", __file__, "--states", args.states,
                       "--core", args.core, "--case", case]
            out = subprocess.check_output(command, encoding="utf-8")
            data[case], = [json.loads(line) for line in out.splitlines() if line.startswith("{")]
        print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
