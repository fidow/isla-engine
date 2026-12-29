"""F8. Probar las órdenes de la pluma y la llave en la isla."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']

def name(room,number):
    data=json.loads((root/f'game/rooms/{room:04}.json').read_bytes())
    return next(obj['name'] for obj in data['objects'] if obj['id']==number)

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
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def point(x,y):
        box=canvas.bounding_box()
        return {'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200}

    def check(snapshot,text,selected=False):
        width=sum(glyphs[ch]['w'] for ch in text)
        expected=set(ink(text,(320-width)//2,144))
        item=set(ink(object_name,157,y))
        until=monotonic()+4
        while monotonic()<until:
            png=canvas.screenshot()
            with Image.open(BytesIO(png)) as image:
                frame=image.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            actual={(x,y) for y in range(144,153) for x in range(320)
                    if frame.getpixel((x,y))==palette[3]}
            if actual==expected and all(frame.getpixel(p)==palette[14 if selected else 11] for p in item):
                (root/f'build/orden-isla-{snapshot}.png').write_bytes(png)
                print(text,len(actual),flush=True)
                return
        (root/'build/orden-isla-error.png').write_bytes(png)
        raise AssertionError((text,len(expected-actual),len(actual-expected),errors))

    def key(code):
        page.keyboard.press(code)
        page.wait_for_timeout(220)

    # Cuarta parada de cada grupo. Usar los nombres originales de la sala
    # de recogida y del destino, conservando acentos y mayúsculas.
    for menu,group,room,object_name,y,link,target,xy in [
        ((258,162),'pluma',73,name(75,780),162,'con',name(73,764),(135,55)),
        ((258,32),'llave',69,name(20,277),180,'en',name(69,744),(278,58)),
    ]:
        palette=[tuple(vga_bytes(c)) for c in json.loads((assets/f'palettes/{room:04}.json').read_bytes())]
        key('F8')
        canvas.click(position=point(*menu))
        page.wait_for_timeout(250)
        key('4')
        key('u')
        canvas.click(position=point(166,y+3))
        partial=f'Usar {object_name} {link}'
        check(group,partial,True)
        canvas.hover(position=point(*xy))
        check(group+'-destino',f'{partial} {target}',True)
        key('l')
        check(group+'-cancelar',f'Mirar {target}')
        canvas.hover(position=point(166,y+3))
        check(group+'-inventario',f'Mirar {object_name}')
    assert not errors,errors
    browser.close()
