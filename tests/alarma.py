"""Cuenta la interrupción de LF 72 en el navegador, incluida la devolución de los verbos."""
import json
from pathlib import Path

from color_vga import vga_bytes
from lienzo_320 import preserve_canvas, snapshot
from playwright.sync_api import sync_playwright
from reloj_vga import instalar_reloj
from tipografia import speech_pattern

root = Path(__file__).resolve().parents[1]
colores = [tuple(vga_bytes(c)) for c in json.loads((root / 'assets/palettes/0072.json').read_bytes())]
frases = (
    "Arrr…  ¿Qué es ese ruido?",
    "¿Quién osa a entrar en la cabina del Pirata Fantasma LeChuck?",
    "¡El viento no hace esos chirridos!",
    "¡Teme por tu vida, intruso!",
    "Será el viento.",
    "El barco hace ruidos raros en estas aguas.",
    "Lugares extraños -- ruidos extraños.",
    "Atemorizado estarás.",
)
letras = [speech_pattern(texto, 121 if i < 4 else 175, 36) for i, texto in enumerate(frases)]

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1000, 'height': 800})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    preserve_canvas(page)
    instalar_reloj(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    canvas = page.locator('canvas')

    def avanzar(n):
        page.evaluate("n => gameCycles(n)", n)

    def pulsar(x, y):
        box = canvas.bounding_box()
        canvas.click(position={'x': (x + .5) * box['width'] / 320, 'y': (y + .5) * box['height'] / 200})
        avanzar(0)

    def tecla(name):
        page.keyboard.press(name)
        avanzar(0)

    def cuadro():
        copia = snapshot(canvas)
        pixels = copia.load()
        for i, patron in enumerate(letras):
            if all(pixels[x, y] == colores[11 if tinta == 1 else 0] for (x, y), tinta in patron.items()):
                return copia, i + 1
        return copia, 0

    page.evaluate("holdClock()")
    tecla('F8')
    pulsar(192, 162)
    tecla('1')
    tecla('o')
    pulsar(70, 80)
    avanzar(25)
    pulsar(70, 80)
    avanzar(25)

    def muestra(panel):
        imagen, n = cuadro()
        visible = len(set(imagen.crop((157, 152, 300, 198)).getdata())) > 1
        assert visible == panel, ("verbos", panel, visible, n)
        return n

    tecla('p')
    pulsar(149, 63)
    avanzar(12)
    assert muestra(False) == 0
    avanzar(1)
    primera = muestra(False)
    assert 1 <= primera <= 4, primera
    pulsar(175, 115)
    assert muestra(False) == primera
    durante = (24, 41, 28, 25)[primera - 1]
    avanzar(durante - 1)
    assert muestra(False) == primera
    avanzar(1)
    assert muestra(False) == 0
    avanzar(10)
    assert muestra(False) == 0
    avanzar(1)
    segunda = muestra(False)
    assert 5 <= segunda <= 8, segunda
    avanzar(8)
    tecla('l')
    assert muestra(False) == segunda
    avanzar(1)
    assert muestra(True) == segunda
    antes = snapshot(canvas).crop((0, 144, 320, 152))
    tecla('l')
    assert muestra(True) == segunda
    despues = snapshot(canvas).crop((0, 144, 320, 152))
    assert antes.tobytes() != despues.tobytes(), "Mirar con el capitán hablando"
    avanzar((19, 32, 29, 21)[segunda - 5] - 10)
    assert muestra(True) == segunda
    avanzar(1)
    assert muestra(True) == 0
    page.evaluate("releaseClock()")
    browser.close()
    assert not errors, errors
    print("LF 72 · primera respuesta", primera, "segunda", segunda - 4,
          "control en el ciclo", 13 + durante + 11 + 9)
