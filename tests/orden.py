"""Sala 30. Comprobar la línea de órdenes con la pala y el tendero."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
room=json.loads((root/'game/rooms/0030.json').read_bytes())
objects={obj['id']:obj['name'] for obj in room['objects']}
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0030.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
keeper,shovel=objects[408],objects[410]

def ink(text,x,y):
    with Image.open(assets/'fonts/1.png') as sheet:
        for ch in text:
            g=glyphs[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    if sheet.getpixel((g['u']+i,g['v']+j)):
                        yield x+g['x']+i,y+g['y']+j
            x+=g['w']

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def point(x,y):
        box=canvas.bounding_box()
        return {'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200}

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def check(name,text,selected=False,title=3):
        width=sum(glyphs[ch]['w'] for ch in text)
        expected=set(ink(text,(320-width)//2,144))
        item=set(ink(shovel,261,171))
        until=monotonic()+4
        while monotonic()<until:
            png=canvas.screenshot()
            with Image.open(BytesIO(png)) as image:
                frame=image.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            actual={(x,y) for y in range(144,153) for x in range(320)
                    if frame.getpixel((x,y))==palette[title]}
            if actual==expected and all(frame.getpixel(p)==palette[14 if selected else 11] for p in item):
                (root/f'build/orden-{name}.png').write_bytes(png)
                print(text,len(actual),flush=True)
                return
        (root/'build/orden-error.png').write_bytes(png)
        raise AssertionError((text,len(expected-actual),len(actual-expected),errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['30','232','135']
    state[164]='1'  # Pala en el inventario.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    loaded=save()
    assert loaded[2]=='30' and loaded[64]=='0' and loaded[164]=='1',loaded
    page.keyboard.press('g')
    canvas.click(position=point(270,175))
    check('parcial',f'Dar {shovel} a',True)
    canvas.hover(position=point(290,110))
    check('dar',f'Dar {shovel} a {keeper}',True)
    # Cambiar solo el verbo, sin mover el cursor, debe borrar el primer objeto.
    page.keyboard.press('l')
    check('mirar',f'Mirar {keeper}')
    canvas.hover(position=point(270,175))
    check('inventario',f'Mirar {shovel}')
    # SC 12 usa la tinta 3 al mover el puntero. Al enviar la orden, SC 4
    # pasa a 11 y conserva el destino mientras Guybrush se acerca a la puerta.
    page.keyboard.press('o')
    canvas.hover(position=point(75,109))
    check('puerta',f'Abrir {objects[401]}')
    canvas.click(position=point(75,109))
    canvas.hover(position=point(30,50))
    check('en-curso',f'Abrir {objects[401]}',title=11)
    check('ejecutada','Ir a')
    assert not errors,errors
    browser.close()
