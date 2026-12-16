"""Catalejo del fuerte y vistas del barco intacto y hundido desde la terraza."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0080.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')
lines=json.loads((root/'game/dialogues/playa.json').read_bytes())

def patch(name,x,y):
    with Image.open(assets/name) as image:
        return bytes(c for p in image.crop((x,y,x+32,y+8)).getdata() for c in palette[p])

present=patch('backgrounds/0080.png',224,120)
removed=patch('objects/0080-0843.png',0,0)
assert present!=removed

def pattern(text,center):
    rows=[]
    while text:
        end=len(text)
        while sum(glyphs[c]['w'] for c in text[:end])>290:
            end=text.rindex(' ',0,end)
        rows.append(text[:end])
        text=text[end:].lstrip()
    points=[]
    for row,line in enumerate(rows):
        width=sum(glyphs[c]['w'] for c in line)
        left=max(3,min(center-width//2,317-width))
        for char in line:
            g=glyphs[char]
            for y in range(g['h']):
                for x in range(g['w']):
                    if atlas.getpixel((x+g['u'],y+g['v'])):
                        points.append((left+x+g['x'],row*10+y+g['y']))
            left+=g['w']
    assert points
    return points

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200},button=button)
    def expect(name,predicate):
        until=monotonic()+7
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                image=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if predicate(image):return
        image.save(root/'build'/f'catalejo-{name}-error.png')
        raise AssertionError((name,errors))
    def pages(key,center):
        for n,text in enumerate(lines[key]):
            ink=pattern(text,center)
            def visible(image):
                pix=image.load()
                return any(sum(pix[x+dx,y+dy]==palette[15] for x,y in ink)>=.95*len(ink)
                           for dx in (0,-1,1) for dy in range(35,90))
            expect(f'{key}-{n}',visible)
            click(30,40)
    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    click(160,32)
    page.wait_for_timeout(250)
    page.keyboard.press('1')
    # Apartar al personaje para que no tape ningún píxel de la zona de 32 × 8.
    page.wait_for_timeout(500)
    click(176,136)
    expect('antes',lambda im:im.crop((224,120,256,128)).tobytes()==present)
    click(238,124,'right')
    pages('opticLook',223)
    page.keyboard.press('p')
    click(238,124)
    page.wait_for_timeout(500)
    click(176,136)
    expect('retirado',lambda im:im.crop((224,120,256,128)).tobytes()==removed)
    page.keyboard.press('o')
    click(170,156)
    pages('opticOpen',176)
    click(170,156,'right')
    pages('lensLook',176)

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)
    def grant(row,label):
        # Las filas del inventario de depuración muestran el nombre y el estado.
        y=49+18*(row-1)
        def marked(text,x,color):
            width=sum(glyphs[c]['w'] for c in text)
            ink=pattern(text,x+width//2)
            return lambda image:all(image.getpixel((u,y+v))==palette[color] for u,v in ink)
        expect(f'objeto-{row}',marked(label,36,15))
        expect(f'pendiente-{row}',marked('+ Añadir',242,14))
        key(str(row))
        expect(f'activado-{row}',marked('Ya tienes',242,11))
    def observe(description):
        key('F8')
        key('l')
        click(170,156)
        # SC 154 lleva a Guybrush a la escultura (262,111), sin mover la cámara.
        pages(description,262)
        page.wait_for_timeout(900)

    key('F8')
    click(160,32)
    page.wait_for_timeout(200)
    key('3')
    key('F8')
    key('i')
    grant(6,'Catalejo')
    observe('scopeShip')
    key('F8')
    key('i')
    grant(7,'Barco hundido')
    observe('scopeDebris')
    assert not errors,errors
    browser.close()
    print('OK catalejo del fuerte, lente y vistas del barco intacto y hundido desde la terraza')
