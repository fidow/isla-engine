"""Mêlée. Lista de la cárcel, selección por teclado y carga de una posición intermedia."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0031.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
items=['478 doblones','camiseta Carla','mapa','pétalo','pala','espada','camiseta',
       'pollo','quita grapas','nota','ídolo fabuloso']

def letters(text):
    points=set()
    x=0
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    points.add((x+g['x']+i,g['y']+j))
        x+=g['w']
    return points

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(175)

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(200)

    def expect(description,test):
        deadline=monotonic()+4
        while monotonic()<deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                im=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if test(im):return
        raise AssertionError((description,errors))

    def pages():
        expect('Doblones en la primera página',lambda im:all(im.getpixel((157+x,153+y))==palette[11]
                                                           for x,y in letters(items[0])))

    def listing(offset,selected=None):
        expected={(x,8*row+y):palette[13 if row==selected else 5]
                  for row,name in enumerate(items[offset:offset+6]) for x,y in letters(name)}
        def exact(im):
            pixels=im.load()
            return expected=={(x,y):p for y in range(48) for x in range(144)
                              if (p:=pixels[176+x,152+y]) in (palette[5],palette[13])}
        expect(('Lista',offset,selected),exact)

    # F8 Equipo → Otis. Añadir pollo y pétalo en el inventario temporal.
    key('F8')
    click(63,32)
    key('1')
    key('i')
    key('3')
    key('4')
    key('F8')
    pages()
    click(130,193)
    listing(0)
    click(85,193)
    listing(0)
    key('q')
    listing(0)
    # La pala recorre las primeras cinco teclas al desplazar la lista.
    for offset in range(5):
        if offset:key('a')
        listing(offset)
        key('u')
        key(str(5-offset))
        listing(offset,4-offset)
        key('w')
    key('g')
    key('6')
    listing(4,5)
    key('w')
    key('a')
    listing(5)
    key('q')
    listing(4)
    page.click('#save')
    click(85,193)
    listing(4)
    for _ in range(4):key('q')
    listing(0)
    page.click('#load')
    # Dejar el cursor fuera de las filas para medir solo la selección guardada.
    canvas.hover(position={'x':40,'y':60})
    listing(4)
    key('q')
    listing(3)
    assert not errors,errors
    browser.close()
    print('OK lista de Mêlée, páginas, Usar pala, Dar nota, teclas 1–6 y posición guardada')
