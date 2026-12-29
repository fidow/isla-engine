"""Catalejo del fuerte y vistas del barco intacto y hundido desde la terraza."""
from color_vga import vga_image, vga_bytes
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern
from lienzo_320 import preserve_canvas, snapshot

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0080.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')
lines=json.loads((root/'game/dialogues/playa.json').read_bytes())

def patch(name,x,y):
    with Image.open(assets/name) as image:
        return bytes(c for p in image.crop((x,y,x+32,y+8)).getdata() for c in palette[p])

present=patch('backgrounds/0080.png',224,120)
removed=patch('objects/0080-0843.png',0,0)
assert present!=removed

def sprite(number,room,cell,x,y):
    suit=json.loads((assets/f'animations/{number:04}.json').read_bytes())
    colors=json.loads((assets/f'palettes/{room:04}.json').read_bytes())
    rgb=[tuple(vga_bytes(colors[i])) for i in suit['palette']]
    c=suit['frames'][cell]
    with Image.open(assets/f'sprites/{number:04}.png') as sheet:
        points=[(x+c['x']+i,y+c['y']+j,rgb[p])
                for i in range(c['w']) for j in range(c['h'])
                if (p:=sheet.getpixel((c['u']+i,c['v']+j)))]
    return lambda im:all(im.getpixel((x,y))==color for x,y,color in points)

def background(room,offset=0):
    with Image.open(assets/f'backgrounds/{room:04}.png') as data:
        bg=vga_image(data.convert('RGB'))
        points=[(x,y,bg.getpixel((x+offset,y))) for x in range(5,266,11) for y in range(12,104,9)]
    return lambda im:sum(im.getpixel((x,y))==color for x,y,color in points)>.78*len(points)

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
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200},button=button)
    def expect(name,predicate,timeout=7):
        until=monotonic()+timeout
        while monotonic()<until:
            image=snapshot(canvas)
            if predicate(image):return
        image.save(root/'build'/f'catalejo-{name}-error.png')
        raise AssertionError((name,errors))
    def pages(key,center,earliest=None):
        for n,text in enumerate(lines[key]):
            y={262:42,223:46,176:56,60:57}[center]
            ink=speech_pattern(text,max(80,min(center,240)),y)
            def visible(image):
                return all(image.getpixel(p)==palette[15 if c==1 else 0] for p,c in ink.items())
            expect(f'{key}-{n}',visible)
            if not n and earliest is not None:
                assert monotonic()>=earliest, f'Comentario prematuro: {key}'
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
    def controls():
        # Las fases Level y Lower todavía bloquean el ratón al cerrar la frase.
        expect('verbos',lambda im:len(set(im.crop((0,153,49,162)).getdata()))>1)
    def observe(description,tilted=False):
        controls()
        key('l')
        start=monotonic()
        click(170,156)
        # SC 154 mantiene la celda 9 durante delay(60) antes del comentario.
        # La ruta proyecta la aproximación de 248 sobre la línea y=122.
        expect('alzado',sprite(100,16,9,262,122))
        if tilted:expect('inclinado',sprite(100,16,13,262,122))
        # Mínimos a 30 Hz con margen de dos pasos para la presentación de SDL.
        pages(description,262,start+((96 if tilted else 66)-2)/30)
        if tilted:pages('scopeTreeRight',262)
        controls()

    # Mantener la lente de la partida al salir del fuerte. En F8, el cauce
    # empieza sin catalejo y no permite añadirlo desde su inventario.
    for x,y,room,offset in [(311,123,3,0),(316,123,4,0),(116,131,15,0)]:
        click(x,y)
        expect(f'ruta-{room}',background(room,offset),15)
    key('Escape')
    controls()
    def focus(sun):
        key('u')
        click(170,156)
        start=monotonic()
        click(sun,18)
        return start
    # LS 200. La lente proyecta el reflejo 20 píxeles a la izquierda.
    flashes=[sprite(63,15,i,144,137) for i in range(6,11)]
    start=focus(277)
    expect('reflejo',lambda im:any(match(im) for match in flashes))
    controls()
    assert monotonic()-start>=(45-2)/30, 'La lente se retiró antes de completar el reflejo'
    click(60,137)
    page.wait_for_timeout(1700)
    start=focus(277)
    pages('focusShade',60,start+(6-2)/30)

    key('F8')
    click(160,32)
    page.wait_for_timeout(200)
    key('3')
    key('F8')
    key('i')
    grant(6,'Catalejo')
    key('F8')
    observe('scopeShip')
    key('F8')
    key('i')
    grant(7,'Barco hundido')
    key('F8')
    observe('scopeDebris')
    key('s')
    click(232,92)
    page.wait_for_timeout(400)
    controls()
    observe('scopeDebrisLeft',tilted=True)
    assert not errors,errors
    browser.close()
    print('OK catalejo, reflejo y sombra del río, vistas recta e inclinada desde la terraza')
