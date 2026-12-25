"""Empaqueta sin pérdida las imágenes y la música del modo HD."""
from array import array
from pathlib import Path
import struct
import sys
import wave
import zlib

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
# Mantener independientes los índices de fondos y los de hojas de animación.
LAYERS = {
    10: "0010", 28: "0028", 33: "0033", 38: "0038", 41: "0041",
    79: "0079", 81: "0081", 82: "0082", 90: "marley", 96: "0096",
    101: "guybrush", 102: "guybrush-acciones", 103: "vigia",
    104: "fuego", 105: "jefes", 106: "cocinero",
    107: "mesas", 108: "fondo", 109: "comensales", 110: "lampara",
    111: "puertas", 112: "jefes-brindis", 113: "cocina",
    115: "botas", 116: "chimenea", 117: "taberna", 118: "pirata-lampara",
}


def compressed_rows(path):
    # IDAT ya está comprimido con predicción por filas. No descartar ni
    # cuantizar colores y conservar el alfa incluso en las zonas invisibles.
    chunks = []
    with path.open("rb") as source:
        source.seek(24)
        if source.read(5) not in (b"\x08\x02\0\0\0", b"\x08\x06\0\0\0"):
            raise ValueError(f"{path.name} requiere 8 bits por canal sin entrelazado")
        source.seek(8)
        while True:
            size, kind = struct.unpack(">I4s", source.read(8))
            payload = source.read(size)
            crc, = struct.unpack(">I", source.read(4))
            if crc != zlib.crc32(payload, zlib.crc32(kind)):
                raise ValueError(f"Bloque dañado en {path.name}")
            if kind == b"IDAT":
                chunks.append(payload)
            if kind == b"IEND":
                return b"".join(chunks)


def recording(path):
    # Tres diferencias sucesivas por canal, módulo 2^16. Separar los bytes
    # altos y bajos facilita que zlib comprima los tramos suaves sin pérdida.
    with wave.open(str(path), "rb") as stream:
        if (stream.getnchannels(), stream.getsampwidth(), stream.getframerate()) != (2, 2, 44100):
            raise ValueError(f"{path.name} requiere PCM estéreo de 16 bits a 44100 Hz")
        frames = stream.getnframes()
        if not 0 < frames <= 180*44100:
            raise ValueError(f"{path.name} debe durar entre una muestra y 180 segundos")
        data = array("H", stream.readframes(frames))
        if len(data) != 2*frames:
            raise ValueError(f"Duración o tamaño incorrecto en {path.name}")
    if sys.byteorder == "big":
        data.byteswap()
    for _ in range(3):
        for i in range(len(data)-1, 1, -1):
            data[i] = (data[i] - data[i-2]) & 65535
    if sys.byteorder == "big":
        data.byteswap()
    raw = data.tobytes()
    compressed = zlib.compress(b"".join(raw[i::4] for i in range(4)))
    return struct.pack("<8sII", b"ISLABND1", frames, len(compressed)) + compressed


def build(destination):
    bundle = bytearray(recording(ROOT / "assets" / "hd" / "taberna.wav"))
    bundle.extend(b"ISLA4X02")
    for key, name in LAYERS.items():
        path = ROOT / "assets" / "hd" / f"{name}.png"
        with Image.open(path, formats=["PNG"]) as image:
            expected = "RGB" if key < 100 else "RGBA"
            if image.is_animated or image.mode != expected or max(image.size) > 4096:
                raise ValueError(f"{path.name} requiere un solo lienzo {expected} de hasta 4096 px")
            image.load()
            data = compressed_rows(path)
            bundle.extend(struct.pack("<HHHHI", key, *image.size, len(expected), len(data)))
            bundle.extend(data)
    destination.write_bytes(bundle)


if __name__ == "__main__":
    build(Path(sys.argv[1]))
