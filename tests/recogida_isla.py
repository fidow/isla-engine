"""Orden de recogida en la playa y retirada de una cuerda en la grieta."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from tipografia import speech_pattern
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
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

banana=letters('plátano (playa)')
rope=letters('cuerda')
compass=letters('brújula magnética')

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
        page.wait_for_timeout(175)

    def rows():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            im=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        pixels=im.load()
        return [{(x,y) for y in range(8) for x in range(144)
                 if pixels[176+x,152+8*i+y]==color} for i in range(6)]

    def expect(description,test):
        deadline=monotonic()+6
        while monotonic()<deadline:
            listing=rows()
            if test(listing):return listing
        raise AssertionError((description,list(map(len,listing)),errors))

    def start(room,number):
        key('F8')
        click(130,32)
        key(number)
        key('q')
        return tuple(vga_bytes(json.loads((assets/f'palettes/{room:04}.json').read_bytes())[5]))

    def restore(expected):
        page.click('#save')
        click(20,193)
        expect('La lista se mantiene',lambda r:r==expected)
        key('q')
        expect('Desplazar antes de cargar',lambda r:r[1:]==expected[:-1] and r!=expected)
        page.click('#load')
        # La fila bajo el cursor lleva tinta 13. Medir sin resaltar objetos.
        canvas.hover(position={'x':40,'y':60})
        expect('Carga de las seis filas',lambda r:r==expected)

    color=start(20,'3')
    initial=expect('Playa sin plátano',lambda r:r[0]==compass and all(r) and banana not in r)
    key('p')
    click(24,92)
    tail=expect('Plátano añadido al final',lambda r:r[-1]==banana and all(r))
    key('a')
    expect('Fin de la lista',lambda r:r==tail)
    restore(tail)
    for _ in range(12):
        key('q')
        if rows()==initial:break
    else:raise AssertionError('La recogida ha alterado el orden de las primeras filas')

    color=start(18,'6')
    for _ in range(12):
        key('a')
        before=rows()
        if before.count(rope)==2:break
    else:raise AssertionError('Faltan las dos cuerdas de la grieta')
    key('u')
    key(str(before.index(rope)+1))
    click(106,103)
    after=expect('Cuerda atada a la rama',lambda r:all(r) and r.count(rope)==1)
    restore(after)
    # Entrar desde la jungla ejecuta EN 18. El salto directo de F8 no lo hace.
    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def toggle(active):
        key('F8')
        key('i')
        key('7')
        panel=frame()
        label=letters('Apagar' if active else 'Encender')
        ink=(85,255,255) if active else (255,255,85)
        assert all(panel.getpixel((242+x,157+y))==ink for x,y in label)
        key('F8')

    start(2,'4')
    toggle(True)
    page.click('#save')
    toggle(False)
    page.click('#load')
    click(148,100)
    question=speech_pattern('¿Qué hay abajo, en la grieta?',80,136-80)
    deadline=monotonic()+8
    while monotonic()<deadline:
        image=frame()
        if all(image.getpixel(p)==((255,255,255) if v==1 else (0,0,0)) for p,v in question.items()):break
    else:
        raise AssertionError(('Pregunta de la grieta tras cargar desde F8',errors))
    assert not errors,errors
    browser.close()
    print('OK plátano al final, orden recuperado y retirada de una cuerda')
