"""Reúne las mediciones de la copia local y del reproductor clásico. Salida JSON."""
import argparse
from collections import Counter
import json
from math import log10
from pathlib import Path
import subprocess
import sys

from partida_vga import CORE, DIGEST

ROUTES = ("T-CMO-continua-b", "T-OMC-recargas-b", "H-MCO-recargas-b")
PROFILES = ("2500", "2750", "3000", "3500")


def native(scores, output):
    values = {}
    for line in scores.splitlines():
        if not line.startswith("track "):
            continue
        _, number, attack, boundary, period, peak, rms = line.split()
        values[number] = dict(first_sample=int(attack), end_sample=int(boundary), period_samples=int(period),
                              peak_db=round(20*log10(float(peak)), 3), rms_db=round(20*log10(float(rms)), 3))
    windows = {}
    for line in output.splitlines():
        if not line.startswith("sdl "):
            continue
        _, number, phase, hz, channels, count, paused, peak, rms, diff = line.split()
        if int(hz) != 44100 or int(channels) != 2 or not (0 <= float(diff) < 0.0005):
            raise AssertionError(line)
        windows.setdefault(number, {})[phase] = dict(values=int(count), paused=bool(int(paused)),
                                                      peak=float(peak), rms=float(rms), max_error=float(diff))
    if len(values) != 11 or sum(len(data) for data in windows.values()) != 26:
        raise AssertionError(("Reproductor", len(values), list(windows)))
    return dict(sample_rate=44100, tracks=values, sdl_stereo=windows)


def intervals(raw):
    """Agrupa cambios de ranura en la sala negra sin perder actividad ni tiempos."""
    for row in raw:
        scripts = row.pop("scripts")
        durations = Counter()
        launches = Counter()
        previous = set()
        for (frame, slots), (end, _) in zip(scripts, scripts[1:]+[[row["frame"]+row["frames"], []]]):
            now = {f"{i}/{n}/{state}" for i, n, state in slots}
            for item in sorted(now):
                durations[item] += end-frame
                if item not in previous:
                    launches[item] += 1
            previous = now
        row.update(slot_first=scripts[0][1], slot_last=scripts[-1][1],
                   frames_by_slot=dict(durations), spans_by_slot=dict(launches))
    return raw


def assemble(routes, saves, title, starts, player):
    for group in [*routes.values(), starts]:
        for row in group.values():
            row["lf0"] = intervals(row["lf0"])
            row.setdefault("cycles", "2750")
            if group is not starts:
                row.pop("clocks", None)
    if len(title) != 11 or len(saves) != 8:
        raise AssertionError(("Casos", len(title), len(saves)))
    return dict(core_sha256=DIGEST, sample_rate=48000, threshold=0.0003,
                frames_by_route={name: sum(row["frames"] for row in group.values())
                                 for name, group in routes.items()},
                frames_f5=sum(row["frames"] for row in saves.values()), routes=routes, f5=saves,
                chapter=title, opening=starts, engine=player)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--states", type=Path, required=True, help="Carpeta de las tres partidas completas")
    parser.add_argument("--native", type=Path, required=True, help="Ejecutable de auditoria_sonido_sdl.cpp")
    parser.add_argument("--core", type=Path, default=CORE)
    args = parser.parse_args()

    def probe(name, *extra):
        script = Path(__file__).with_name(f"auditoria_sonido_{name}.py")
        cmd = [sys.executable, "-B", "-X", "utf8", script, "--core", args.core, *extra]
        raw = subprocess.check_output(cmd, encoding="utf-8")
        return json.JSONDecoder().raw_decode(raw[raw.index("{"):])[0]

    root = args.states / ROUTES[0]
    routes = {route: probe("rutas", "--states", args.states / route) for route in ROUTES}
    saves = probe("guardado", "--states", root)
    title = probe("cartela")
    starts = {n: probe("rutas", "--states", root, "--scene", "inicio", "--cycles", n)
              for n in PROFILES}
    scores = subprocess.check_output([args.native, "--tracks"], text=True)
    output = subprocess.check_output([args.native], text=True)
    data = assemble(routes, saves, title, starts, native(scores, output))
    print(json.dumps(data, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
