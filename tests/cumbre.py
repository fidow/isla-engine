"""Prueba los peldaños y el árbol de goma en la compilación web con un perfil desechable."""
from color_vga import vga_bytes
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
            assert (frame.getpixel((4,42))==(8,16,32))==menu, name
            assert (frame.getpixel((271,3))==(16,24,48))==debug, name
            return frame
    key('F8')
    tap(130,32)
    key('4')
    tap(121,3)
    page.wait_for_timeout(12000)
    snap('centro',debug=True)
    tap(116,131)
    page.wait_for_timeout(8500)
    snap('cauce',debug=True)
    key('u')
    tap(122,40)
    page.wait_for_timeout(4000)
    terrace=snap('terraza',debug=True)
    key('l')
    tap(225,114)
    page.wait_for_timeout(1400)
    reading=snap('nota-terraza',debug=True)
    key('Escape')
    after=snap('terraza-leida',debug=True)
    assert terrace.crop((216,104,240,120)).tobytes()!=after.crop((216,104,240,120)).tobytes()
    tap(273,40)
    page.wait_for_timeout(5500)
    peak=snap('cima',debug=True)
    tap(292,135)
    palette=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0011.json').read_bytes())]
    for _ in range(45):
        speech=snap('herman-cima',debug=True)
        if list(speech.crop((0,35,320,109)).getdata()).count(palette[14])>40:break
    else:raise AssertionError('No llegó Herman a la cima')
    key('Escape')
    key('3')
    key('Escape')
    for _ in range(45):
        ridge=snap('saliente',debug=True)
        if list(ridge.crop((0,153,148,190)).getdata()).count(palette[2])>200:break
    else:raise AssertionError('Herman no devolvió el control')
    tap(212,121)
    def matches(im,n,x,y):
        with Image.open(root/f'assets/objects/0011-{n:04}.png') as src:
            return all(im.getpixel((x+i,y+j))==palette[src.getpixel((i,j))]
                       for i in range(src.width) for j in range(src.height))
    with Image.open(root/'assets/objects/0011-0132.png') as window:
        for i in range(13):
            shot=snap('rebote',debug=True)
            if all(shot.getpixel((64+x,24+y))==palette[window.getpixel((x,y))]
                   for x in range(34,200,2) for y in range(56)):
                break
        else: raise AssertionError('No apareció la ventana original de la cima')
    for _ in range(64):
        safe=snap('arbol',debug=True)
        if matches(safe,131,175,112) and len(set(safe.crop((0,153,148,190)).getdata()))>1:break
    else:raise AssertionError('No volvió el control tras el rebote')
    page.click('#save')
    key('r')
    page.click('#load')
    restored=snap('arbol-cargado',debug=True)
    assert matches(restored,131,175,112)
    key('F8')
    tap(160,32)
    snap('rutas',menu=True)
    key('5')
    pond=snap('rutas-charca',debug=True)
    assert len(set(pond.crop((157,162,210,171)).getdata()))>1
    key('F8')
    key('4')
    start=snap('rutas-cima',debug=True)
    assert start.crop((150,90,320,140)).tobytes()==peak.crop((150,90,320,140)).tobytes()
    assert not errors,errors
    browser.close()
    print('OK subida, nota, ventana, rebote y carga')
