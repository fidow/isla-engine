"""Empaqueta en un solo archivo los flujos sin pérdida de los PNG opcionales."""
from pathlib import Path
import struct
import sys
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


def build(destination):
    bundle = bytearray(b"ISLA4X02")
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
