"""Comparar la franja del mirador con las huellas obtenidas en research/velocidad.py."""
from color_vga import vga_bytes
from hashlib import sha256
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image

root = Path(__file__).resolve().parents[1]
digests = json.loads((root/'research/fidelidad/avisos.json').read_bytes())
palette = json.loads((root/'assets/palettes/0038.json').read_bytes())
inks = {tuple(vga_bytes(palette[n])):n for n in (0,9)}


def frame(canvas):
    with Image.open(BytesIO(canvas.screenshot())) as raw:
        return raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)


def notice(canvas, level=None, timeout=1.1):
    """Una captura por ciclo de Chromium. Las 3.840 posiciones incluyen borde y fondo."""
    expected = digests['version'] if level is None else digests['velocidad'][level]
    until = monotonic()+timeout
    while True:
        image = frame(canvas)
        band = image.crop((0,80,320,92))
        indices = bytes(inks.get(color,255) for color in band.getdata())
        digest = sha256(indices).hexdigest()
        if digest == expected:
            return image
        if monotonic() >= until:
            raise AssertionError(('aviso VGA',level,digest,expected,indices.count(9),indices.count(255)))


def restoration(canvas, before, timeout=1.15):
    until = monotonic()+timeout
    while True:
        if frame(canvas).tobytes() == before.tobytes():
            return
        if monotonic() >= until:
            raise AssertionError('No se restauraron los 64.000 píxeles anteriores al aviso')
