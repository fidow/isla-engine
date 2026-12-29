"""Viaje en cañón. La lista del barco llega a la isla y conserva su orden al cargar."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from tipografia import speech_pattern

from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
leaflet=json.loads((assets.parent/'game/dialogues/zarpar.json').read_bytes())['leaflet1'][0]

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
             if pixels[176+x,152+row*8+y]==(170,0,170)} for row in range(6)]

pan=letters('cacerola')
front=[letters('folleto de Stan '+number) for number in ('I','II','III')]
front.extend(map(letters,['libro polvoriento','tinta','brújula magnética']))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    wait=page.wait_for_timeout

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def expect(description,test):
        deadline=monotonic()+6
        while monotonic()<deadline:
            im=frame()
            if test(im):return im
        raise AssertionError((description,list(map(len,rows(im))),errors))

    def key(name):
        page.keyboard.press(name)
        wait(130)

    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200},button=button)
        wait(120)

    def walk(x,y):
        key('w')
        click(x,y)
        wait(2300)

    # F8 Viaje → Isla a la vista. Quemar la pluma para conservar el libro.
    key('F8')
    click(100,32)
    key('6')
    wait(500)
    walk(12,120)
    walk(12,120)
    walk(158,71)
    walk(235,78)
    click(85,193)
    key('u')
    click(165,156)
    click(192,116)
    wait(4800)
    walk(25,92)
    wait(2700)
    walk(205,124)
    key('p')
    click(216,129)
    wait(2800)
    key('p')
    click(102,105)
    wait(2300)
    key('Escape')
    walk(201,56)
    walk(271,55)
    # Poner la mecha y cargar la pólvora.
    key('u')
    click(165,193)
    click(268,85)
    wait(2000)
    key('u')
    click(165,183)
    click(237,63)
    wait(2000)
    key('q')
    for _ in range(30):
        deck=rows(frame())
        if pan in deck:break
        key('a')
    else:raise AssertionError(('Cacerola ausente',errors))
    key('u')
    key(str(deck.index(pan)+1))
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso'",timeout=14000)
    for _ in range(3):key('Escape')
    click(160,105)
    wait(850)
    # Antes de pulsar Q, verificar que llega en modo lista y al final.
    arrival=rows(expect('Lista al llegar',lambda im:all(rows(im))))
    key('a')
    expect('Desplazamiento acotado al final',lambda im:rows(im)==arrival)
    page.click('#save')
    click(20,193)
    expect('La lista sigue en la última fila',lambda im:rows(im)==arrival)
    key('q')
    expect('Cambiar la fila antes de cargar',lambda im:rows(im)[1:]==arrival[:-1] and rows(im)!=arrival)
    page.click('#load')
    # Al salir hacia Cargar puede quedar resaltada la última fila.
    canvas.hover(position={'x':4,'y':4})
    expect('Lista al cargar',lambda im:rows(im)==arrival)
    for _ in range(20):
        key('q')
        if rows(frame())==front:break
    else:raise AssertionError(('Primeras filas',list(map(len,rows(frame()))),errors))
    key('a')
    expect('Tarjeta detrás de la brújula',lambda im:rows(im)==front[1:]+[letters('tarjeta de visita')])
    key('q')
    expect('Primer folleto',lambda im:rows(im)==front)
    click(184,155,'right')
    # SC 7 sitúa la voz a 80 píxeles de los pies y parte el título en dos líneas.
    message=speech_pattern(leaflet,160,105-80)
    expect(leaflet,lambda im:all(im.getpixel(xy)==((255,255,255) if tinta==1 else (0,0,0))
                                 for xy,tinta in message.items()))
    click(26,35)
    expect('Lista tras leer',lambda im:rows(im)==front)
    assert not errors,errors
    browser.close()
    print('OK vuelo, equipaje al llegar, guardado y lectura del primer folleto de Stan')
