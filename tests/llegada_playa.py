"""LF 20. Llamadas, saludo, saltos y primera orden tras el vuelo."""

import json
from pathlib import Path

from color_vga import vga_bytes
from lienzo_320 import preserve_canvas, snapshot
from playwright.sync_api import sync_playwright
from reloj_vga import instalar_reloj
from tipografia import speech_pattern

root = Path(__file__).resolve().parents[1]
lineas = json.loads((root / "game/dialogues/playa.json").read_bytes())
paleta = [tuple(vga_bytes(c)) for c in json.loads((root / "assets/palettes/0020.json").read_bytes())]


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={"width": 1000, "height": 800})
    errores = []
    page.on("pageerror", lambda e: errores.append(str(e)))
    preserve_canvas(page)
    instalar_reloj(page)
    page.goto("http://127.0.0.1:8138/")
    page.wait_for_selector("#debug:enabled", timeout=60000)
    canvas = page.locator("canvas")

    def avanzar(n):
        page.evaluate("n => gameCycles(n)", n)

    def pulsar(x, y, boton="left"):
        box = canvas.bounding_box()
        canvas.click(position={"x": (x + .5) * box["width"] / 320,
                               "y": (y + .5) * box["height"] / 200}, button=boton)
        avanzar(0)

    def tecla(name):
        page.keyboard.press(name)
        avanzar(0)

    def llegada():
        tecla("F8")
        pulsar(130, 32)
        tecla("2")

    def impreso(texto, x=110, y=26, tinta=14):
        # Herman tiene los pies en (294,106) y la cámara está en X 184.
        patron = speech_pattern(texto, x, y)
        pantalla = snapshot(canvas)
        pixeles = pantalla.load()
        return all(pixeles[p] == paleta[tinta if c == 1 else 0] for p, c in patron.items())

    def verbos():
        return len(set(snapshot(canvas).crop((0, 153, 146, 189)).getdata())) > 1

    page.evaluate("holdClock()")
    llegada()
    ciclo = 0
    llamadas = [(130, 60), (120, 65), (125, 62), (122, 57), (130, 60)]
    for i, (x, y) in enumerate(llamadas):
        inicio = 57 + 4 * i
        avanzar(inicio - ciclo - 1)
        texto = lineas["beachVisit0"][i]
        assert not impreso(texto, x, y, 7), ("llamada adelantada", i)
        avanzar(1)
        assert impreso(texto, x, y, 7), ("llamada ausente", i)
        ciclo = inicio

    paginas = [texto for i in range(1, 5) for texto in lineas[f"beachVisit{i}"]]
    tiempos = [151, 164, 209, 235, 314, 330, 365]
    assert len(paginas) == len(tiempos)
    for inicio, texto in zip(tiempos, paginas):
        avanzar(inicio - ciclo - 1)
        assert not impreso(texto), ("frase adelantada", inicio)
        avanzar(1)
        assert impreso(texto), ("frase ausente", inicio)
        if inicio == 151:
            pulsar(124, 67)
            pulsar(124, 67, "right")
            assert impreso(texto), "Un clic interrumpió el saludo"
        ciclo = inicio

    avanzar(415 - ciclo)
    pulsar(160, 100)
    avanzar(1)
    pulsar(160, 100)
    avanzar(9)
    tecla("Escape")
    avanzar(10)
    assert not verbos(), "La incorporación acabó antes del ciclo 20"
    avanzar(1)
    assert verbos(), "No se recuperó la interfaz"
    antes = snapshot(canvas).crop((0, 144, 320, 152))
    tecla("l")
    despues = snapshot(canvas).crop((0, 144, 320, 152))
    assert antes.tobytes() != despues.tobytes(), "No se aceptó Mirar"
    page.evaluate("releaseClock()")
    browser.close()
    assert not errores, errores
    print("LF 20 · 5 llamadas, 7 páginas, control en 416, verbos a los 20 ciclos del clic")
