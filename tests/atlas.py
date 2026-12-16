"""Prueba la ruta al fuerte y la recogida de la cuerda en la compilación web con un perfil desechable."""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 830, 'height': 720}, has_touch=True)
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
    tap(130,32)
    key('4')
    snap('atlas-sur',debug=True)
    tap(26,28)
    page.wait_for_timeout(10500)
    snap('atlas-oeste',debug=True)
    tap(118,58)
    page.wait_for_timeout(13200)
    before=snap('atlas-fuerte',debug=True)
    key('p')
    tap(150,129)
    page.wait_for_timeout(1800)
    after=snap('atlas-cuerda',debug=True)
    assert before.crop((136,120,168,144)).tobytes()!=after.crop((136,120,168,144)).tobytes()
    assert len(set(after.crop((157,162,210,171)).getdata()))>1
    assert not errors,errors
    browser.close()
    print('OK mapa sur, oeste, fuerte y cuerda')
