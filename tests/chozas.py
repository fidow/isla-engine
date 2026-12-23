"""Comprueba la memoria de las chozas en la web."""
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
    tap(194,32)
    key('2')
    def speaking(name):
        for _ in range(18):
            im=snap('choza-'+name,debug=True)
            if len(set(im.crop((0,153,148,190)).getdata()))==1:return im
        raise AssertionError(name)
    def examine(name,look=True):
        if look:key('l')
        tap(172,90)
        im=speaking(name)
        key('Escape')
        return im.crop((20,12,300,65)).tobytes()
    first=examine('primera')
    page.click('#save')
    again=examine('repetida')
    walk=examine('andar',False)
    assert len({first,again,walk})==3
    page.click('#load')
    assert examine('cargada')==again
    key('l')
    tap(76,40)
    before=speaking('lejana')
    tap(120,50)
    after=snap('choza-suposicion',debug=True)
    assert before.crop((20,12,300,70)).tobytes()!=after.crop((20,12,300,70)).tobytes()
    assert not errors,errors
    browser.close()
    print('OK chozas, repetición, ir a, carga y segunda frase')
