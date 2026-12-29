"""Contrasta la presentación de las salas 38, 96 y 33 al ejecutar la copia VGA."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

import numpy as np

from partida_web_taberna import actor, fnv, metrics, page, palette, word


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_inicio"
# Sala, paso, página, cámara, X, Y, rumbo, pose, marcha, edad y rumbo del
# vigía, edad del fuego, hablante, tiempo de página y edad del protagonista.
FRAME = np.dtype([("meta", "<i4", 15), ("argb", "u1", (200, 320, 4))])


def engine(exe, phases=None):
    cmd = [exe]
    data = b""
    if phases:
        cmd.append("--fase")
        data = "".join(f"{tick} {frame}\n" for tick, frame in phases).encode("ascii")
    return np.frombuffer(subprocess.check_output(cmd, input=data), dtype=FRAME)


def rgb(state):
    pix = state["argb"][:, :, 2::-1]
    return (pix & 252) | (pix >> 6)


def original(g):
    g.start().wait(lambda: g.room == 38, 14000)
    rooms = {38: [], 96: [], 33: []}
    changes = []
    prior = wait = marker = None
    deadline = g.frame + 8500
    while g.frame < deadline:
        ds = g.read()
        room = ds[0x4F78]
        timer = word(ds, 0x7746)
        state = (room, ds[0x4F73], ds[0x4FAF], ds[0x4E06])
        if marker != state:
            changes.append([g.frame, *state])
            marker = state
        if wait:
            # La página se toma al final del ciclo. El barrido VGA puede
            # salir por completo hasta dos refrescos más tarde.
            f, q, raw = wait
            rooms[q[0x4F78]].append((f, q, raw, np.asarray(g.a.rgb().convert("RGB")).copy()))
            wait = None
            if len(rooms[33]) == 96:
                return rooms, changes
        if prior and room == prior[1][0x4F78] and timer != word(prior[1], 0x7746):
            wait = prior
        prior = g.frame, ds, page(g, ds)
        g.step()
    raise TimeoutError("No concluyó la marcha de entrada en el muelle")


def observed(seq):
    previous_voice = previous_wait = card = 0
    result = []
    for _, q, *_ in seq:
        room = q[0x4F78]
        voice, remaining = word(q, 0x7762), word(q, 0x5978)
        if voice not in (1, 2):
            voice = 0
        if voice and (voice != previous_voice or remaining > previous_wait):
            card += 1
        previous_voice, previous_wait = voice, remaining
        pose = q[0x7673]
        result.append([
            room, card if voice else 0, 8 * word(q, 0x394A), word(q, 0x3D1C),
            word(q, 0x3D90), q[0x4E25], pose if pose > 5 else 0, q[0x4E26], voice,
        ])
    return np.asarray(result)


def compare(room, seq, game):
    result = []
    for (frame, ds, raw, shown), native in zip(seq, game, strict=True):
        expected = palette(room)[np.frombuffer(raw, np.uint8).reshape((144, 320))]
        own = rgb(native)
        record = {
            "fotograma": frame,
            "reloj": word(ds, 0x7746),
            "paso": int(native["meta"][1]),
            "pagina": metrics(expected, own[:144]),
            "salida": metrics(shown[:144], own[:144]),
            "panel": metrics(shown[144:], own[144:]),
        }
        if room == 38:
            record["pose_fuego"] = actor(ds, 3)[5]
        result.append(record)
    counts = [sum(row[key][0] == 0 for row in result) for key in ("pagina", "salida", "panel")]
    ok = sum(not min(row["pagina"][0], row["salida"][0]) for row in result)
    print(f"{room} | {ok}/{len(result)} escenas completas | página, salida y panel {counts}")
    return {"lecturas": result, "coincidencias": ok, "totales": counts}


def run(g, exe):
    source, changes = original(g)
    game = engine(exe)
    scenes = {i: game[game["meta"][:, 0] == i] for i in source}
    first = source[38]
    initial = scenes[38]
    measured = observed(first)
    # Efecto del tiempo de carga en la demora inicial. Se alinea por el
    # primer desplazamiento, sin buscar fotogramas por semejanza de color.
    a = int(np.flatnonzero(measured[:, 3] != 312)[0])
    b = int(np.flatnonzero(initial["meta"][:, 4] != 312)[0])
    delta = b - a
    if delta < 0:
        raise ValueError("La carga sobrepasó el retardo inicial")
    ref = initial["meta"][delta:, [0, 2, 3, 4, 5, 6, 7, 10, 12]]
    if measured.shape != ref.shape or not np.array_equal(measured, ref):
        raise AssertionError(("Cambió la secuencia del mirador", measured.shape, ref.shape))
    if len(source[96]) != len(scenes[96]) or len(scenes[96]) != 92:
        raise AssertionError(("Cartela", len(source[96]), len(scenes[96])))
    if not np.array_equal(observed(source[33])[:, 2:6], scenes[33]["meta"][:, 3:7]):
        raise AssertionError("Cambió la marcha del muelle")
    # Solo se ajusta la fase de la hoguera para comparar el mismo ciclo.
    # El motor conserva las órdenes, el reloj de las bocas y la trayectoria.
    phases = [(int(m[1]), i % 4) for i, m in enumerate(initial["meta"][delta:])]
    scenes[38] = engine(exe, phases)
    checks = {room: compare(room, seq, scenes[room]) for room, seq in source.items()}
    y, x = slice(64, 97), slice(122, 147)
    hashes = [fnv(shown[y, x]) for _, _, _, shown in first[:4]]
    return {
        "nucleo": g.digest, "perfil": g.config,
        "transiciones": changes, "primer_paso": [a, b],
        "huellas_fuego": hashes, "salas": checks,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motor", type=Path, required=True)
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
        report = run(g, args.motor.resolve())
    path = OUT / "vista_inicio.json"
    path.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path)
    errors = [
        (room, row["fotograma"], row["pagina"], row["salida"], row["panel"])
        for room, state in report["salas"].items() for row in state["lecturas"]
        if (row["pagina"][0] and row["salida"][0]) or (room in (38, 96) and row["panel"][0])
    ]
    if errors:
        raise AssertionError(("Diferencias en el escenario o el panel de la presentación", errors[:10]))


if __name__ == "__main__":
    main()
