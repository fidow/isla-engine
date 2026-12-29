"""Camarote. La lista conserva el orden de recogida y la posición al cargar."""
from color_vga import vga_bytes
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern
from lienzo_320 import preserve_canvas, snapshot

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0007.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')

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

def rows(im):
    pixels=im.load()
    return [{(x,y) for y in range(8) for x in range(144)
             if pixels[176+x,152+8*i+y]==palette[5]} for i in range(6)]

def speaking(im,text):
    # OC 89. Las dos páginas se imprimen sobre el cajón en (118,120).
    points=speech_pattern(text,118,40)
    return all(im.getpixel(p)==palette[15 if i==1 else 0] for p,i in points.items())

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(200)

    def expect(description,test):
        deadline=monotonic()+5
        while monotonic()<deadline:
            im=snapshot(canvas)
            listing=rows(im)
            if test is None:
                if speaking(im,description):return
            elif test(listing):return listing
        im.save(assets.parent/'build'/'orden-barco-error.png')
        raise AssertionError((description,list(map(len,listing)),errors))

    def restore(expected):
        # Cambiar la primera fila permite detectar una carga sin efecto.
        page.click('#save')
        click(20,193)
        expect('Conservar las seis filas',lambda r:r==expected)
        key('q')
        expect('Una fila antes de restaurar',lambda r:r[1:]==expected[:-1] and r!=expected)
        page.click('#load')
        canvas.hover(position={'x':40,'y':90})
        expect('Lista recuperada',lambda r:r==expected)

    key('F8')
    click(100,32)
    key('1')
    key('q')
    expect('Inicio',lambda r:r[0]==letters('folleto de Stan I') and all(r))
    # La pluma tapa la tinta. El libro pertenece a una página anterior a ambas.
    ink,pen,book=map(letters,('tinta','pluma','libro polvoriento'))
    key('p')
    click(157,74)
    first=expect('Pluma al final',lambda r:r[-1]==pen and all(r))
    key('p')
    click(149,86)
    second=expect('Tinta después de pluma',lambda r:r==first[1:]+[ink])
    key('o')
    click(118,104)
    page.wait_for_timeout(1200)
    key('l')
    click(118,104)
    for text in json.loads((assets.parent/'game/dialogues/camarote.json').read_bytes())['book']:
        expect(text,None)
        click(26,35)
    tail=expect('Libro después de tinta',lambda r:r==second[1:]+[book])
    key('a')
    expect('Límite inferior',lambda r:r==tail)
    restore(tail)
    # Comprobar también un desplazamiento que no coincida con ninguno de los extremos.
    key('q')
    expect('Una fila arriba',lambda r:r==second)
    restore(second)
    key('a')
    expect('Orden tras recargar',lambda r:r==tail)
    assert not errors,errors
    browser.close()
    print('OK pluma, tinta, libro, desplazamiento al final y dos posiciones guardadas')
