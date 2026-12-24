"""Plantillas de píxeles de las frases habladas. Las opciones usan la fuente 1."""
from pathlib import Path
import json

from PIL import Image

_assets = Path(__file__).resolve().parents[1] / 'assets' / 'fonts'
_font = json.loads((_assets/'2.json').read_bytes())
_height = _font['height']
_letters = _font['glyphs']
_letters['™'] = _letters[chr(15)]
_letters['…'] = _letters['^']
with Image.open(_assets/'2.png') as _image:
    _sheet = _image.copy()


def speech_width(text):
    return sum(_letters[c]['w'] + _letters[c]['x'] for c in text if c in _letters)


def speech_lines(text, width):
    """9EB4 parte de un avance de uno y sustituye por un salto el último espacio."""
    for line in text.split('\n'):
        while line:
            advance = 0
            space = -1
            for i, char in enumerate(line):
                if char == ' ':
                    space = i
                advance += speech_width(char)
                if advance > width-1 and space >= 0:
                    yield line[:space]
                    line = line[space+1:]
                    break
            else:
                yield line
                break


def speech_pattern(text, center, y, width=None):
    """Devuelve {(x,y): 1 o 2} para la tinta del personaje y el contorno negro."""
    if width is None:
        width = 2*min(center, 318-center)
    result = {}
    for line in speech_lines(text, width):
        x = center - (speech_width(line)+1)//2
        for i, char in enumerate(line):
            d = _letters.get(char)
            if d is None:
                continue
            if i:
                x += d['x']
            for row in range(d['h']):
                for col in range(d['w']):
                    pixel = _sheet.getpixel((d['u']+col, d['v']+row))
                    if pixel:
                        result[x+col, y+d['y']+row] = pixel
            x += d['w']
        y += _height
    return result


def speech_pixels(text, center, y, width=None):
    """Puntos de la tinta de voz, sin el contorno."""
    return {p for p, ink in speech_pattern(text, center, y, width).items() if ink == 1}
