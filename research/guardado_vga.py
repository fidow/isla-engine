"""Guardar y cargar a través del menú de la copia en ejecución, con control de cambio."""

import argparse
import hashlib
import json
from pathlib import Path

from partida_vga import OUT, Partida


def menu(g):
    """En las pantallas sin panel el centro de F5 baja 28 píxeles."""
    g.key(286, after=110)
    for _ in range(8):
        frame = g.a.rgb().convert("RGB")
        for y in (14, 42):
            # El puntero puede tapar una pequeña parte del borde.
            # SC 170 cambia los colores del borde en las salas de lava.
            borders = ((0, 0, 170), (170, 0, 0), (255, 85, 85))
            if sum(frame.getpixel((x, y)) in borders for x in range(20, 301)) >= 253:
                return y - 14
        g.step(15)
    raise RuntimeError(("No apareció el menú de F5", g.frame, g.room))


def grabar(g, numero=3):
    """F5, Salvar, ranura libre, nombre y confirmación."""
    if not 1 <= numero <= 9:
        raise ValueError(numero)
    destino = g.a.content / f"SAVEGAME._{chr(64 + numero)}_"
    if destino.exists():
        raise FileExistsError(destino.name)
    dy = menu(g)
    g.click(267, 54 + dy, after=95, hold=12).click(86, 32 + dy + 11 * (numero - 1), after=75, hold=12)
    for ch in "vga":
        g.key(ch)
    g.key(13, after=120).click(266, 67 + dy, after=470, hold=22)
    if not destino.is_file() or not destino.stat().st_size:
        raise RuntimeError("No se creó la partida en la copia temporal")
    return destino


def cargar(g, numero=3):
    if not 1 <= numero <= 9:
        raise ValueError(numero)
    dy = menu(g)
    g.click(267, 67 + dy, after=95, hold=12)
    g.click(85, 32 + dy + 11 * (numero - 1), after=85, hold=12).click(265, 68 + dy, after=475, hold=14)


def muelle(g):
    """El punto inicial se puede alcanzar de cero o recuperar como requisito de esta prueba."""

    def sample(name):
        g.capture(name)
        return g.status()

    before = sample("antes")
    if before["room"] != 33 or before["camera"] != 184:
        raise ValueError("Se necesita el primer muelle")
    file = grabar(g)
    g.click(305, 138, after=410)
    different = sample("desplazado")
    cargar(g)
    after = sample("restaurado")
    for key in ("hero", "camera"):
        if before[key] == different[key]:
            raise AssertionError(("Control negativo", key))
    for key in ("room", "lf", "hero", "camera", "inventory", "verb", "control"):
        if before[key] != after[key]:
            raise AssertionError((key, before[key], after[key]))
    data = {
        "antes": before,
        "desplazado": different,
        "restaurado": after,
        "bytes": file.stat().st_size,
        "sha256": hashlib.sha256(file.read_bytes()).hexdigest(),
    }
    g.path("restauracion.json").write_text(
        json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(
        "Cámara y pies antes, tras caminar y al cargar",
        [(d["camera"], d["hero"]["x"], d["hero"]["y"]) for d in (before, different, after)],
    )
    return data


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--salida", type=Path, default=OUT / "guardado")
    with Partida(out=parser.parse_args().salida) as partida:
        partida.dock()
        muelle(partida)
