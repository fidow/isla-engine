"""Comprueba la entrega del folleto, el cruce entre mitades y el acantilado."""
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
            assert any(frame.getpixel((271,y))==(18,25,49) for y in (3,192))==debug, name
            return frame
    def jump(n):
        key('F8')
        tap(291,32)
        snap('lava-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    jump(1)
    snap('lava-folleto',debug=True)
    key('g')
    tap(166,165)
    tap(78,116)
    page.wait_for_timeout(800)
    key('Escape')
    guide=snap('lava-guia',debug=True)
    assert len(set(guide.crop((157,189,292,198)).getdata()))>1
    key('l')
    tap(166,193)
    portrait=snap('navegante-mirar',debug=True)
    assert crop(portrait,(30,40,295,140))!=crop(guide,(30,40,295,140))
    for i in range(12):
        eyes=snap('navegante-mirada',debug=True)
        if crop(eyes,(0,20,320,144))!=crop(portrait,(0,20,320,144)):break
    else:raise AssertionError('La mirada no se mueve')
    tap(158,90)
    returned=snap('navegante-volver',debug=True)
    assert crop(returned,(0,153,146,189))==crop(guide,(0,153,146,189))
    jump(3)
    tap(304,85)
    for i in range(15):
        entrance=snap('lava-entrada',debug=True)
        if len(set(entrance.crop((0,153,146,189)).getdata()))==1:break
    else:raise AssertionError('Falta la primera indicación')
    assert entrance.getpixel((271,192))==(18,25,49)
    assert entrance.getpixel((271,3))!=(18,25,49)
    key('Escape')
    ready=snap('navegante-listo',debug=True)
    assert (171,0,0) in set(ready.crop((0,153,146,189)).getdata())
    jump(4)
    left=snap('lava-oeste',debug=True)
    assert (171,0,0) in set(left.crop((0,153,147,189)).getdata())
    assert (171,0,0) in set(left.crop((157,153,320,198)).getdata())
    tap(316,53)
    page.wait_for_timeout(2000)
    right=snap('lava-este',debug=True)
    assert crop(left,(20,20,110,130))!=crop(right,(20,20,110,130))
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('lava-carga',debug=True)
    assert crop(right,(120,15,320,140))==crop(loaded,(120,15,320,140))
    # Tras cruzar, la pieza este 12 tiene el corazón 529 y las cabezas 537.
    def inspect_detail(x,y,name):
        key('l')
        tap(x,y)
        for i in range(12):
            image=snap(name,debug=True)
            if len(set(image.crop((0,153,146,189)).getdata()))==1:
                return image
        raise AssertionError(name)
    page.wait_for_timeout(2500)  # El aviso de carga cubre la primera línea de diálogo.
    first=inspect_detail(96,28,'detalle-corazon')
    key('Escape')
    page.click('#save')
    key('r')
    page.click('#load')
    page.wait_for_timeout(2400)
    repeated=inspect_detail(96,28,'detalle-repetido')
    assert crop(first,(40,0,144,14))==crop(repeated,(40,0,144,14))
    key('Escape')
    changed=inspect_detail(164,124,'detalle-cabezas')
    assert crop(changed,(120,65,215,88))!=crop(first,(120,65,215,88))
    key('Escape')
    jump(6)
    cliff=snap('lava-acantilado',debug=True)
    key('t')
    tap(166,193)
    key('Escape')
    choices=snap('collar-saludo',debug=True)
    assert crop(cliff,(0,152,320,200))!=crop(choices,(0,152,320,200))
    for answer in '2224':
        key(answer)
        key('Escape')
    page.click('#save')
    key('r')
    page.click('#load')
    page.wait_for_timeout(600)
    key('t')
    tap(166,193)
    key('Escape')
    snap('collar-reanudar',debug=True)
    for answer in '22':
        key(answer)
        key('Escape')
    key('u')
    tap(166,193)
    tap(85,193)
    before=snap('collar-antes',debug=True)
    key('u')
    tap(166,157)
    key('Escape')
    after=snap('collar-puesto',debug=True)
    assert crop(before,(157,153,305,162))!=crop(after,(157,153,305,162))
    tap(211,77)
    page.wait_for_timeout(3500)
    deck=snap('fantasma-cubierta',debug=True)
    assert crop(deck,(5,26,118,90))!=crop(cliff,(5,26,118,90))
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('fantasma-carga',debug=True)
    assert crop(deck,(5,26,118,65))==crop(loaded,(5,26,118,65))
    tap(160,63)
    page.wait_for_timeout(600)
    tap(8,92)
    page.wait_for_timeout(1500)
    hall=snap('lava-regreso',debug=True)
    assert crop(cliff,(0,0,320,140))!=crop(hall,(0,0,320,140))
    jump(6)
    tap(211,77)
    page.wait_for_timeout(5900)
    excuses=snap('fantasma-excusas',debug=True)
    assert crop(excuses,(0,152,320,200))!=crop(deck,(0,152,320,200))
    key('3')
    key('Escape')
    page.wait_for_timeout(1100)
    escaped=snap('fantasma-huida',debug=True)
    assert crop(cliff,(5,26,85,65))==crop(escaped,(5,26,85,65))
    assert not errors,errors
    browser.close()
    print('OK folleto, laberinto, cambio de mitad, carga, collar, cubierta y huida')
