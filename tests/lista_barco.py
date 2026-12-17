"""Cocina. Alternar páginas y lista, desplazarla y usar las seis teclas de objeto."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0014.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
items=['folleto de Stan I','folleto de Stan II','folleto de Stan III',
       'brújula magnética','tarjeta de visita','mapa','pollo de goma','camiseta']

def label(text,x,y,color):
    points=[]
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    assert points,text
    return text,lambda im:all(im.getpixel(p)==palette[color] for p in points)

def command(text):
    width=sum(glyphs[ch]['w'] for ch in text)
    return label(text,(320-width)//2,144,11)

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

    def expect(*labels):
        deadline=monotonic()+3
        while monotonic()<deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                im=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            missing=[name for name,test in labels if not test(im)]
            if not missing:return
        raise AssertionError((missing,errors))

    def listing(offset,selected=None):
        rows=[label(name,176,152+8*i,13 if i==selected else 5)
              for i,name in enumerate(items[offset:offset+6])]
        if selected is not None:rows.append(command('Usar mapa con'))
        expect(label('Páginas',2,189,14),*rows)

    key('F8')
    click(100,32)
    key('2')
    # Guardado temporal de F8. Cambiar de página antes de recuperar el inicio.
    first=label(items[0],157,153,11)
    normal=label('Objetos >',63,189,14)
    expect(first,normal)
    page.click('#save')
    click(85,193)
    expect(label('mapa',157,189,11))
    page.click('#load')
    expect(first,normal,label('Lista',2,189,14))
    click(20,193)
    listing(0)
    key('q')
    listing(0)
    click(155,186)
    listing(1)
    click(155,160)
    listing(0)
    key('a')
    listing(1)
    key('a')
    listing(2)
    key('q')
    listing(1)
    key('q')
    listing(0)
    # El mapa empieza en el último renglón y acaba en el primero.
    for offset in range(6):
        if offset:key('a')
        key('u')
        key(str(6-offset))
        listing(offset,5-offset)
        if offset<5:key('w')
    # La orden sigue activa al desplazar la selección fuera de la ventana.
    key('a')
    expect(command('Usar mapa con'),label('pollo de goma',176,152,5))
    key('q')
    listing(5,0)
    click(20,193)
    expect(normal,label('mapa',157,189,14),label('Lista',2,189,14))
    key('w')
    key('q')
    listing(0)
    click(20,193)
    expect(normal)
    key('a')
    listing(1)
    key('u')
    click(185,187)
    listing(1,4)
    click(20,193)
    expect(normal,label('mapa',157,189,14))
    assert not errors,errors
    browser.close()
    print('OK guardado de cocina, lista compacta, Q/A, teclas 1–6 y regreso a páginas')
