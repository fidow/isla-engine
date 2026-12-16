"""Comprueba el favor y la entrega del folleto en WebAssembly."""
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
        tap(291,32)
        snap('favor-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    jump(1)
    key('i')
    key('6')
    key('F8')
    page.wait_for_timeout(2250)
    key('Escape')
    opening=snap('favor-inicio',debug=True)
    tap(70,184)
    key('Escape')
    request=snap('favor-peticion',debug=True)
    assert crop(opening,(0,145,320,200))!=crop(request,(0,145,320,200))
    def answer(n):
        key(str(n))
        key('Escape')
    answer(2)
    answer(2)
    fewer=snap('favor-agotado',debug=True)
    assert crop(request,(0,145,320,200))!=crop(fewer,(0,145,320,200))
    answer(1)
    answer(4)
    answer(4)
    answer(3)
    answer(2)
    details=snap('favor-detalles',debug=True)
    answer(3)
    secret=snap('favor-secreto',debug=True)
    assert crop(details,(0,145,320,200))!=crop(secret,(0,145,320,200))
    answer(4)
    page.click('#save')
    key('r')
    key('g')
    tap(166,165)
    tap(78,116)
    page.wait_for_timeout(900)
    key('Escape')
    page.wait_for_timeout(750)
    portrait=snap('favor-retrato',debug=True)
    key('Escape')
    advice=snap('favor-consejo',debug=True)
    assert crop(portrait,(12,115,300,140))!=crop(advice,(12,115,300,140))
    key('Escape')
    page.wait_for_timeout(1750)
    guide=snap('favor-guia',debug=True)
    assert len(set(guide.crop((157,189,292,198)).getdata()))>1
    assert not errors,errors
    browser.close()
    print('OK favor, barco, dinero, cuevas, poción, regreso y folleto')
