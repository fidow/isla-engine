"""Guardado y recuperación en las dos pantallas automáticas del comienzo VGA."""
import argparse
from ctypes import string_at
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_guardado"


def free_slot(g):
    for n in range(3, 10):
        if not (g.a.content / f"SAVEGAME._{chr(64 + n)}_").exists():
            return n
    raise RuntimeError("No hay ranura libre para la prueba en la copia temporal")


def dock(g):
    return g.wait(lambda: g.room == 33 and g.hero == (346, 133) and g.camera == 184, 8500).step(20)


def check(g, title):
    from auditoria_sonido_rutas import Capture, driver_base
    from guardado_vga import cargar, grabar

    room, song = (96, 104) if title else (38, 108)
    g.wait(lambda: g.room == room, 14000).step(200)
    audio = Capture(g)
    g.step(1)

    def state():
        return {
            "cuadro": g.frame, "sala": g.room, "actor": list(g.hero), "control": list(g.control),
            "reloj": g.var(11), "mensaje": g.w(0x5978), "inventario": g.inventory,
            "tema": audio.songs[-1][-1],
            "puntero": int.from_bytes(string_at(driver_base(g), 2), "little"),
        }

    before = state()
    number = free_slot(g)
    size = grabar(g, number).stat().st_size
    saved = state()
    dock(g)
    different = state()
    clocks = []

    def observe(h):
        if h.room == room:
            t = h.var(11)
            # La sala cambia antes de que se haya copiado el actor.
            # Se conserva la última lectura de cada valor de VAR 11.
            if clocks and t == clocks[-1][1]:
                clocks.pop()
            clocks.append([h.frame, t, *h.hero])

    g.observers.append(observe)
    cargar(g, number)
    loaded = state()
    dock(g)
    g.observers.remove(observe)
    final = state()
    report = {
        "antes": before, "guardada": saved, "control_en_muelle": different, "cargada": loaded,
        "regreso": final, "bytes": size, "reinicios": audio.restarts, "relojes": clocks,
    }
    if before["sala"] != room or before["tema"] != song or loaded["sala"] != room:
        raise AssertionError((before, loaded))
    if different["sala"] != 33 or final["sala"] != 33 or final["actor"] != [346, 133]:
        raise AssertionError((different, final))
    if loaded["tema"] != song or loaded["inventario"] != before["inventario"]:
        raise AssertionError((before, loaded))
    if not any(n == song and start == 153 and frame + audio.start > different["cuadro"]
               for frame, n, start in audio.restarts):
        raise AssertionError(("Reinicio de música", audio.restarts))
    if not clocks or clocks[0][2:] != before["actor"]:
        raise AssertionError(("Posición de carga", before, clocks[:2]))
    if title and len(clocks) != 93:
        raise AssertionError(("Duración de la cartela tras cargar", len(clocks) - 1))
    if not title and (loaded["actor"] != [154, 106] or not loaded["mensaje"]):
        raise AssertionError(("Saludo en el mirador", loaded))
    print(room, size, before["actor"], loaded["actor"], len(clocks) - 1, song)
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--sonda", type=Path, default=Path(__file__).parent)
    parser.add_argument("--datos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--nucleo", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sonda.resolve()))
    from partida_vga import Partida

    params = {"files": args.datos, "out": OUT}
    if args.nucleo:
        params["core"] = args.nucleo
    with Partida(**params) as g:
        g.start().wait(lambda: g.room == 38, 14000).snapshot("inicio")
        report = {"nucleo": g.digest, "perfil": g.config}
        for title in (False, True):
            g.restore("inicio")
            report["cartela" if title else "mirador"] = check(g, title)
            g.observers.clear()
    path = OUT / "guardado.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(path)


if __name__ == "__main__":
    main()
