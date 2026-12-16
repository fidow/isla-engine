"""Prueba la entrega a Herman y el encuentro al volver al poblado en el navegador."""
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
    def jump(n):
        key('F8')
        tap(258,32)
        snap('llave-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    jump(2)
    waiting=snap('llave-herman',debug=True)
    tap(233,115)
    page.wait_for_timeout(600)
    choices=snap('llave-hablar',debug=True)
    assert len(set(choices.crop((14,180,270,198)).getdata()))>1
    key('1')
    page.wait_for_timeout(500)
    key('Escape')
    page.wait_for_timeout(1700)
    received=snap('llave-entrega',debug=True)
    assert len(set(received.crop((157,180,270,189)).getdata()))>1
    assert len(set(received.crop((157,162,270,171)).getdata()))==1
    tap(231,90)
    page.wait_for_timeout(1450)
    snap('retorno-norte',debug=True)
    tap(116,51)
    page.wait_for_timeout(3500)
    key('Escape')
    im=snap('retorno-pregunta',debug=True)
    assert len(set(im.crop((0,180,302,199)).getdata()))>2
    key('2')
    key('Escape')
    page.wait_for_timeout(2200)
    snap('retorno-despedida',debug=True)
    tap(273,90)
    page.wait_for_timeout(1500)
    tap(116,51)
    page.wait_for_timeout(3500)
    key('Escape')
    again=snap('retorno-pregunta2',debug=True)
    assert crop(im,(0,180,320,200))==crop(again,(0,180,320,200))
    assert not errors,errors
    browser.close()
    print('OK Herman - norte - favor - despedida - norte - favor')
