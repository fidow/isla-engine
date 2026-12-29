"""Escotilla, pluma, dos cosquillas, partida y jarra de grog."""
from color_vga import vga_bytes
from pathlib import Path
from time import monotonic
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
    def jump(n):
        key('F8')
        tap(291,32)
        snap('lava-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    key('F8')
    tap(258,162)
    snap('bodega-menu',menu=True)
    key('1')
    deck=snap('bodega-cubierta',debug=True)
    tap(258,124)
    page.wait_for_timeout(1600)
    bunks=snap('bodega-literas',debug=True)
    assert crop(bunks,(5,26,118,65))!=crop(deck,(5,26,118,65))
    # Tras cruzar hacia la derecha LS 201 mantiene los dos objetivos inactivos.
    # Probar el mismo punto antes y después de que reaparezcan los pies.
    tap(185,103)
    key('l')
    def hover(x,y):
        box=canvas.bounding_box()
        canvas.hover(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def title(name,text):
        ink=tuple(vga_bytes(json.loads((root/'assets/palettes/0073.json').read_bytes())[3]))
        glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
        x=(320-sum(glyphs[ch]['w'] for ch in text))//2
        expected=set()
        with Image.open(root/'assets/fonts/1.png') as sheet:
            for ch in text:
                g=glyphs[ch]
                for j in range(g['h']):
                    for i in range(g['w']):
                        if sheet.getpixel((g['u']+i,g['v']+j)):
                            expected.add((x+g['x']+i,144+g['y']+j))
                x+=g['w']
        until=monotonic()+7
        while monotonic()<until:
            image=snap('literas-'+name,debug=True)
            actual={(i,j) for i in range(320) for j in range(144,152) if image.getpixel((i,j))==ink}
            if actual==expected:return
        raise AssertionError((name,text,len(expected),len(actual)))
    hover(135,55)
    title('retirados','Mirar')
    title('pies','Mirar tripulación fantasma durmiendo')
    hover(72,77)
    title('botella','Mirar botella')
    key('w')
    tap(270,72)
    page.wait_for_timeout(1900)
    hull=snap('bodega-pollos',debug=True)
    assert crop(hull,(5,26,118,65))!=crop(bunks,(5,26,118,65))
    key('p')
    tap(174,115)
    page.wait_for_timeout(1600)
    key('Escape')
    feather=snap('bodega-pluma',debug=True)
    assert len(set(feather.crop((157,162,291,171)).getdata()))>1
    tap(34,77)
    page.wait_for_timeout(1400)
    for n in (1,2):
        key('u')
        tap(166,165)
        tap(135,55)
        page.wait_for_timeout(2650)
        if n==1:
            page.click('#save')
            key('r')
            page.click('#load')
            page.wait_for_timeout(500)
            first=snap('bodega-primera',debug=True)
    second=snap('bodega-segunda',debug=True)
    assert crop(first,(56,88,72,112))!=crop(second,(56,88,72,112))
    key('p')
    tap(63,95)
    page.wait_for_timeout(850)
    jug=snap('bodega-jarra',debug=True)
    assert len(set(jug.crop((157,171,291,180)).getdata()))>1
    tap(39,70)
    page.wait_for_timeout(1200)
    aboard=snap('bodega-regreso',debug=True)
    assert crop(aboard,(5,26,118,65))!=crop(bunks,(5,26,118,65))
    assert not errors,errors
    browser.close()
    print('OK escotilla, pluma, carga, cosquillas, jarra y cubierta')
