"""Sala 59. Pasos 680 y 681, recarga en la zona alta y barco superpuesto."""
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]

assets=root/'assets'

# Reconocer la descripción del barco 678 sin suponer la altura exacta del
# protagonista en la rampa. La frase cabe en una línea.
line=json.loads((root/'game/dialogues/astillero.json').read_bytes())['before_luxury'][0]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
width=0
ink=[]
with Image.open(assets/'fonts/1.png') as atlas:
    for char in line:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((width+g['x']+i,g['y']+j))
        width+=g['w']

def description(image):
    pixels=image.load()
    return any(all(pixels[x+i,y+j]==(255,255,255) for i,j in ink)
               for y in range(2,80) for x in range(3,320-width-2))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()


    def position(x,ys):
        # Al caminar el motor puede rechazar el guardado. No aceptar en su
        # lugar la partida anterior, en particular después de recargar.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(300)
            fields=save()
            if fields and fields[2:4]==['59',str(x)] and int(fields[4]) in ys:
                print('Posición',fields[3:5],flush=True)
                return fields[3:5]
        raise AssertionError((x,ys,fields[:6],errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['59','520','115']
    state[7]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    position(520,{115})
    click(310,111)
    upper=position(496,{53,54})
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    assert position(496,{53,54})==upper
    click(185,36)
    position(600,{115})

    # En (625,54) coinciden el barco 678 y los dos pasos.
    # Mirar debe conservar el barco como objetivo.
    page.keyboard.press('l')
    click(305,54)
    until=monotonic()+8
    while monotonic()<until:
        if description(frame()):break
        page.wait_for_timeout(110)
    else:raise AssertionError((line,errors))
    assert not errors,errors
    browser.close()
