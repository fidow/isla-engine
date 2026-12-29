"""Cotejar los niveles del DAC de la copia completa y la presentación de Isla."""

import argparse
import json
from pathlib import Path
import subprocess

from PIL import Image


def verify(folder, executable):
    profile = json.loads((folder / "original.json").read_text("utf8"))
    seen = {}
    for entry in profile["marcas"]:
        name = entry["name"]
        if not name.isidentifier():
            raise ValueError(name)
        with Image.open(folder / (name + ".png")) as im:
            if im.mode != "RGB" or im.size != (320, 200):
                raise ValueError(name)
            for value in set(im.tobytes()):
                level = value // 4
                if value != seen.setdefault(level, value):
                    raise AssertionError((name, level, value, seen[level]))
    if set(seen) != set(range(64)):
        raise ValueError(("Faltan niveles de salida", sorted(set(range(64)) - set(seen))))
    measured = list(map(int, subprocess.check_output([executable], text=True).split()))
    expected = [seen[x // 4] for x in range(256)]
    if measured != expected:
        raise AssertionError((measured, expected))
    print(
        len(profile["marcas"]),
        "imágenes,",
        len(seen),
        "intensidades en el original y",
        len(measured),
        "valores de entrada en Isla sin diferencias de expansión",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("programa", type=Path)
    a = p.parse_args()
    verify(a.original, a.programa)
