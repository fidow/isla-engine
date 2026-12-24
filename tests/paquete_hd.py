"""Compara el decodificador C++ con los PNG y el audio PCM editables."""
from pathlib import Path
import subprocess
import sys
import tempfile
import wave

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
            with wave.open(str(ROOT / "assets" / "hd" / "taberna.wav"), "rb") as wav:
                pcm = wav.readframes(wav.getnframes())
            if stream.read(len(pcm)) != pcm:
                raise ValueError("El PCM de la taberna difiere al descomprimir")
            if stream.read(1):
                raise ValueError("Sobran datos tras el audio")
    print(f"OK {len(LAYERS)} PNG, {count} bytes con alfa y {len(pcm)} bytes de audio idénticos tras descomprimir")


if __name__ == "__main__":
    compare(*sys.argv[1:])
