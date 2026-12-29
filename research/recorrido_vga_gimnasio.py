"""Mide el efecto 50 de SC 57 y el fin del anuncio desde la partida de compras."""
import argparse
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from auditoria_sonido_vga import study
from partida_vga import Partida
from ruta_vga_pueblo import _entrenar, _respuestas

ROOT = Path(__file__).resolve().parents[1]


def scripts(g):
    return {n: (slot, estado, pc) for slot, estado, tipo, n, pc in g.slots()}


def preparar(g):
    orden = []
    guardado = False

    def observar(p):
        nonlocal guardado
        if p.room not in (43, 60, 76):
            return
        activos = scripts(p)
        if 156 not in activos:
            return
        slot, estado, _ = activos[156]
        pc = activos.get(57, (None, None, None))[2]
        if not orden or (p.room, slot, estado) != orden[-1][1:4]:
            orden.append((p.frame, p.room, slot, estado, pc))
        if p.room == 60 and pc == 0x1307 and not guardado:
            p.snapshot("anuncio")
            guardado = True

    g.restore("compras")
    g.observers.append(observar)
    try:
        _entrenar(g)
    finally:
        g.observers.remove(observar)
    if not guardado or g.room != 85 or not g.bit(19) or _respuestas(g) != [2, 8]:
        raise AssertionError(g.status())
    return dict(sc156=orden, vuelta=g.room, entrenado=g.bit(19), respuestas=_respuestas(g))


def medir(g, motor):
    historia = []
    ultima = None

    def observar(p):
        nonlocal ultima
        activos = scripts(p)
        slot, estado, pc = activos[57]
        marca = p.b(0x5B18 + 50) & 127
        if (pc, marca) != ultima:
            historia.append(dict(cuadro=p.frame, muestras=p.a.samples, pc=f"{pc:04X}",
                                 efecto=marca, x=p.actor(3)["x"], mensaje=p.var(3)))
            ultima = pc, marca

    def accion(p):
        p.observers.append(observar)
        try:
            p.wait(lambda: scripts(p)[57][2] == 0x137E, 2000).step(40)
        finally:
            p.observers.remove(observar)

    tabla = study(g, motor, "anuncio", accion, [(50, 1, 1500)], limites=(50,))
    efecto = tabla[50]
    if abs(efecto["flags_ms"][1] - 1000*104/30) > 2*1000/70.0863:
        raise AssertionError(efecto)
    if abs(efecto["delta_db"]) > 1 or abs(efecto["rms_dos_db"][1] - efecto["rms_isla_db"]) > 1:
        raise AssertionError(efecto)
    if not any(f["pc"] == "137E" and f["x"] == 194 and not f["efecto"] for f in historia):
        raise AssertionError(historia)
    return dict(efecto50=efecto, sc57=historia)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("motor", type=Path, help="Ejecutable de research/auditoria_sonido.cpp")
    parser.add_argument("entrada", type=Path, help="Carpeta con compras.estado de la ruta H-CMO")
    parser.add_argument("--salida", type=Path, default=ROOT / "build/recorrido_vga_gimnasio.json")
    parser.add_argument("--discos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--medir", action="store_true", help=argparse.SUPPRESS)
    a = parser.parse_args()
    a.salida.parent.mkdir(parents=True, exist_ok=True)
    if a.medir:
        with Partida(files=a.discos, out=a.entrada) as g:
            informe = medir(g, a.motor.resolve())
    else:
        with tempfile.TemporaryDirectory(dir=a.salida.parent) as tmp:
            carpeta = Path(tmp).resolve()
            shutil.copyfile(a.entrada / "compras.estado", carpeta / "compras.estado")
            with Partida(files=a.discos, out=carpeta) as g:
                informe = preparar(g)
            # Un proceso nuevo conserva la marca, sin mezclar muestras anteriores.
            toma = carpeta / "toma.json"
            subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, a.motor, carpeta,
                            "--medir", "--discos", a.discos, "--salida", toma], check=True)
            informe.update(json.loads(toma.read_text(encoding="utf-8")))
    a.salida.write_text(json.dumps(informe, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(a.salida, informe["efecto50"]["flags_ms"])


if __name__ == "__main__":
    main()
