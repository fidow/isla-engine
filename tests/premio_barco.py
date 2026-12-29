"""OC 182. El premio aparece junto al cereal sin desplazar la lista de la cocina."""
from color_vga import vga_bytes
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas, snapshot
from tipografia import speech_pattern
from reloj_vga import instalar_reloj

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0014.json').read_bytes())]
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

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    preserve_canvas(page)
    instalar_reloj(page)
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

    def expect(description,test,scene=False):
        deadline=monotonic()+6
        while monotonic()<deadline:
            im=snapshot(canvas)
            pixels=im.load()
            if scene and test(pixels):return
            if scene:continue
            rows=[{(x,y) for y in range(8) for x in range(144)
                   if pixels[176+x,152+8*i+y]==palette[5]} for i in range(6)]
            if test(rows):return rows
        raise AssertionError((description,None if scene else list(map(len,rows)),errors))

    key('F8')
    click(100,32)
    key('2')
    key('q')
    expect('Inicio de la lista',lambda r:r[0]==letters('folleto de Stan I') and all(r))
    cereal,prize,pan=map(letters,('cereal','premio','cacerola'))
    key('o')
    click(59,64)
    # Esperar las cajas de la despensa abierta antes de seleccionar una.
    expect('Armario abierto',lambda p:p[65,57]==palette[207] and p[72,57]==palette[196],scene=True)
    key('p')
    click(78,75)
    box=expect('Recoger cereal',lambda r:r[-1]==cereal and all(r))
    key('p')
    click(96,99)
    before=expect('Recoger la cacerola después',lambda r:r==box[1:]+[pan])
    # La caja está en la quinta fila. Su premio ocupa la sexta y deja la
    # cacerola justo debajo de la ventana, sin cambiar las cinco primeras.
    key('o')
    # SC 156 comparte el generador con OC 182. El tiempo empleado en llegar
    # a esta pantalla cambia los desplazamientos. Cada texto debe salir dentro
    # de la zona sorteada y conservarse dos ciclos con su contorno completo.
    base=speech_pattern('Crunch',98,130)
    page.evaluate('holdClock()')
    try:
        page.keyboard.press('5')
        muestras=[]
        for ciclo in range(24):
            page.evaluate('gameCycles(1)')
            im=snapshot(canvas)
            pixels=im.load()
            posiciones=[(dx,dy) for dx in range(-10,11) for dy in range(-60,-39)
                        if all(pixels[x+dx,y+dy]==palette[15 if c==1 else 0]
                               for (x,y),c in base.items())]
            assert len(posiciones)<=1,(ciclo,posiciones)
            if posiciones:muestras.append((ciclo,posiciones[0]))
        assert len(muestras)==20,muestras
        assert all(muestras[i][0]==muestras[0][0]+i for i in range(20)),muestras
        assert all(muestras[i][1]==muestras[i+1][1] for i in range(0,20,2)),muestras
    finally:
        page.evaluate('releaseClock()')
    opened=expect('Premio sin desplazamiento',lambda r:r==before[:5]+[prize])
    key('Escape')
    key('a')
    tail=expect('Cereal, premio y cacerola',lambda r:r==opened[1:]+[pan])
    assert tail[-3:]==[cereal,prize,pan]
    key('q')
    expect('Volver a la posición de apertura',lambda r:r==opened)
    page.click('#save')
    canvas.hover(position={'x':40,'y':90})
    key('a')
    expect('Moverse antes de cargar',lambda r:r==tail)
    page.click('#load')
    canvas.hover(position={'x':40,'y':90})
    expect('Recuperar el premio y la posición',lambda r:r==opened)
    key('a')
    expect('Cacerola tras el premio guardado',lambda r:r==tail)
    assert not errors,errors
    browser.close()
    print('OK cereal 182, premio 175, cacerola 183 y desplazamiento al cargar')
