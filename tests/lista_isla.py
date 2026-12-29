"""Sala 21. Cinco plátanos independientes, selección y posición guardada de la lista."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0021.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
items=['plátano (playa)']*3+['plátano (aldea)']*2+['brújula magnética','tarjeta de visita','camiseta']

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

def label(text,x,y,color):
    points=letters(text)
    return lambda im:all(im.getpixel((x+i,y+j))==palette[color] for i,j in points)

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

    def listing(offset,selected=None):
        # Comparar la tinta de las seis filas para que no se resalten dos frutas iguales.
        ink={(x,y+8*row):palette[13 if row==selected else 5]
             for row,text in enumerate(items[offset:offset+6]) for x,y in letters(text)}
        def exact(im):
            pixels=im.load()
            return ink=={(x,y):p for y in range(48) for x in range(144)
                         if (p:=pixels[176+x,152+y]) in (palette[5],palette[13])}
        expect(('Lista',offset,selected),exact)

    key('F8')
    click(130,32)
    key('5')
    key('i')
    key('3')
    key('F8')
    expect('Cinco plátanos agrupados',label('5 plátanos',157,153,11))
    key('q')
    listing(0)
    for row in range(6):
        key('g')
        key(str(row+1))
        listing(0,row)
        key('w')
        listing(0)
    key('a')
    listing(1)
    key('a')
    listing(2)
    key('q')
    listing(1)
    # Guardado temporal de F8. Cambiar a páginas antes de cargar la lista.
    page.click('#save')
    click(20,193)
    expect('Vista por páginas',label('Lista',2,189,14))
    page.click('#load')
    # Dejar el cursor fuera de las filas para medir solo la selección guardada.
    canvas.hover(position={'x':40,'y':60})
    listing(1)
    key('q')
    listing(0)
    assert not errors,errors
    browser.close()
    print('OK cinco plátanos individuales, Dar 1–6, Q/A y posición guardada en la isla')
