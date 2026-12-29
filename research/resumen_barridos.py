"""Resumir las secuencias de auditoria_final_cuevas sin publicar instantáneas."""
from argparse import ArgumentParser
import csv
from hashlib import sha256
import json
from pathlib import Path


def summarize(folder, output):
    paths = sorted(folder.glob("*_barridos.json"))
    if not paths:
        raise ValueError("No hay secuencias")
    with output.open("w", newline="", encoding="utf-8") as handle:
        table = csv.writer(handle, lineterminator="\n")
        table.writerow(["partida", "marca", "clic_x", "clic_y", "camara_final", "ciclos",
                        "muestra_-1", "muestra_0", "muestra_1", "muestra_2", "paleta_diferida",
                        "distintos", "sha256_vga", "sha256_isla"])
        for path in paths:
            for case in json.loads(path.read_text(encoding="utf-8")):
                rows = case["rows"]
                offsets = [sum(r["shift"] == k for r in rows) for k in (-1, 0, 1, 2)]
                if sum(offsets) != len(rows) or not rows[-1]["last_strip"]:
                    raise ValueError((path, case["mark"]))
                hashes = [sha256(b"".join(bytes.fromhex(r[k]) for r in rows)).hexdigest()
                          for k in ("vga", "isla")]
                table.writerow([path.stem.removesuffix("_barridos"), case["mark"], *case["input"],
                                rows[-1]["camera"], len(rows), *offsets,
                                sum("cc_sample" in r for r in rows), case["different"], *hashes])


if __name__ == "__main__":
    cli = ArgumentParser(description=__doc__)
    cli.add_argument("folder", type=Path)
    cli.add_argument("output", type=Path)
    args = cli.parse_args()
    summarize(args.folder, args.output)
