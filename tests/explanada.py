"""Comprueba la imitación, la puerta y la recogida del mini-ídolo en WebAssembly."""
from pathlib import Path
from PIL import Image
import json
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
        tap(226,32)
        snap('explanada-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    jump(2)
    snap('explanada-solo',debug=True)
    key('y')
    tap(194,55)
    page.wait_for_timeout(900)
    opened=snap('explanada-tirar',debug=True)
    page.click('#save')
    key('r')
    page.click('#load')
    saved=snap('explanada-sujeta',debug=True)
    assert crop(opened,(235,72,267,136))==crop(saved,(235,72,267,136))
    tap(204,132)
    closed=snap('explanada-cierre',debug=True)
    assert crop(opened,(235,72,267,136))!=crop(closed,(235,72,267,136))
    jump(3)
    key('y')
    tap(194,55)
    page.wait_for_timeout(900)
    tap(204,132)
    page.wait_for_timeout(2700)
    held=snap('explanada-mono',debug=True)
    page.click('#save')
    key('r')
    page.click('#load')
    restored=snap('explanada-carga',debug=True)
    assert crop(held,(213,72,245,136))==crop(restored,(213,72,245,136))
    tap(271,52)
    page.wait_for_timeout(1800)
    idols=snap('explanada-idolos',debug=True)
    key('p')
    tap(190,112)
    page.wait_for_timeout(700)
    key('Escape')
    taken=snap('explanada-recogida',debug=True)
    assert len(set(taken.crop((157,171,270,180)).getdata()))>1
    assert crop(idols,(157,171,270,180))!=crop(taken,(157,171,270,180))
    assert not errors,errors
    browser.close()
    print('OK cierre sin mono, imitación, guardado y mini-ídolo')
