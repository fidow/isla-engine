"""Compara el decodificador C++ con los bytes RGB y RGBA de cada PNG editable."""
from pathlib import Path
import subprocess
import sys
import tempfile

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from detalle import LAYERS


def compare(program, package):
    count = 0
    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / "decodificado.bin"
        subprocess.run([program, package, raw], check=True)
        with raw.open("rb") as stream:
            for _, name in sorted(LAYERS.items()):
                with Image.open(ROOT / "assets" / "hd" / f"{name}.png") as image:
                    pixels = image.tobytes()
                if stream.read(len(pixels)) != pixels:
                    raise ValueError(f"{name} difiere al descomprimir")
                count += len(pixels)
            if stream.read(1):
                raise ValueError("Sobran datos tras la última textura")
    print(f"OK {len(LAYERS)} PNG, {count} bytes idénticos tras descomprimir, incluido el alfa")


if __name__ == "__main__":
    compare(*sys.argv[1:])
