"""Seguimiento breve del mono y vuelta al claro en Chromium."""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1000, 'height': 800}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    canvas = page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def tap(x, y):
        box = canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320, 'y':y*box['height']/200})
        page.wait_for_timeout(300)
    def snap(name, menu=False, debug=False):
        page.wait_for_timeout(300)
        path = root/'build'/f'debug-{name}.png'
        canvas.screenshot(path=path)
        with Image.open(path) as raw:
            frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
            assert (frame.getpixel((4,42))==(10,16,33))==menu, name
            assert (frame.getpixel((271,3))==(18,25,49))==debug, name
            return frame
    key('F8')
    tap(129,32)
    box=canvas.bounding_box()
    def point(x,y):
        page.mouse.click(box['x']+(x+.5)*box['width']/320,box['y']+(y+.5)*box['height']/200)
    page.keyboard.press('5')
    page.keyboard.press('g')
    point(166,156)
    point(214,96)
    # Hay 35 ciclos de entrega tras acercarse y girar hacia el mono.
    page.wait_for_timeout(5800)
    tap(300,93)
    page.wait_for_timeout(2900)
    initial=snap('rastro-salida',debug=True)
    page.click('#save')
    key('r')
    page.click('#load')
    tap(133,124)
    # El paseo a pie avanza un píxel por ciclo de tres pasos. Esperar a
    # que la distancia entre Guybrush y el mono baje de cuatro.
    page.wait_for_timeout(2400)
    near=snap('rastro-cerca',debug=True)
    tap(133,124)
    page.wait_for_timeout(1200)
    close=snap('rastro-encuentro',debug=True)
    assert len(set(close.crop((0,153,148,190)).getdata()))>1
    page.click('#load')
    page.wait_for_timeout(450)
    tap(105,101)
    page.wait_for_timeout(7400)
    far=snap('rastro-lejos',debug=True)
    def home(image):
        return image.crop((143,115,157,129)).tobytes()
    assert home(initial)!=home(near)
    assert home(far)!=home(near)
    tap(151,126)
    page.wait_for_timeout(3300)
    grove=snap('rastro-regreso',debug=True)
    # LS 200 sortea la posición alrededor del árbol. Si no acertamos en
    # su franja, el primer clic nos acerca y el segundo cae sobre Guybrush.
    if len(set(grove.crop((0,153,148,190)).getdata()))==1:
        tap(151,126)
        page.wait_for_timeout(1200)
        grove=snap('rastro-reencuentro',debug=True)
    assert len(set(grove.crop((0,153,148,190)).getdata()))>1
    assert not errors,errors
    browser.close()
    print('OK seguimiento temporal, carga, regreso y reencuentro')
