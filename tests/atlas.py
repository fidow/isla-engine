"""Mapa de Isla Mono. Ruta al fuerte, recogida de la cuerda y estela al remar."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0002.json').read_bytes())]
boat=json.loads((assets/'animations/0004.json').read_bytes())
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']

def label_pixels(text,x,y):
    left=max(40,min(280,x))-sum(glyphs[ch]['w'] for ch in text)//2
    with Image.open(assets/'fonts/1.png') as sheet:
        for ch in text:
            g=glyphs[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    if sheet.getpixel((g['u']+i,g['v']+j)):
                        yield left+g['x']+i,y-10+g['y']+j
            left+=g['w']

def flight_patterns():
    # SC 38 mueve al buitre antes de la primera cesión. Ambas pasadas
    # comparten la acción 6 frontal, con 90 píxeles de separación horizontal.
    suit=json.loads((assets/'animations/0005.json').read_bytes())
    west=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0003.json').read_bytes())]
    frames=suit['actions']['26']['0']['frames']
    with Image.open(assets/'sprites/0005.png') as sheet:
        for actor in (0,1):
            for age in range(10,21):
                c=suit['frames'][frames[age%len(frames)]]
                x=180+90*actor-9*(age+1)+c['x']
                y=240-6*(age+1)+c['y']
                points={}
                for j in range(c['h']):
                    for i in range(c['w']):
                        color=sheet.getpixel((c['u']+i,c['v']+j))
                        if color and 0<=x+i<320 and 0<=y+j<200:
                            points[x+i,y+j]=west[suit['palette'][color]]
                assert len(points)>100
                yield actor,age,points

def wake_patterns():
    # Acción 29, capa 1. Al remar al este se dibuja una marca cada tres pasos.
    # Omitir el último píxel junto a la barca, que puede tapar el propio casco.
    remap={15:palette[11],11:palette[9]}
    frames=boat['actions']['29']['1']['frames']
    with Image.open(assets/'sprites/0004.png') as sheet:
        for phase in range(3):
            marks={}
            for age in reversed(range(phase,len(frames),3)):
                c=boat['frames'][frames[age]]
                for j in range(c['h']):
                    for i in range(c['w']):
                        color=sheet.getpixel((c['u']+i,c['v']+j))
                        x=c['x']+i-age
                        if color and x< -1:
                            marks[x,c['y']+j]=remap[color]
            yield marks

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1000, 'height': 800}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    canvas = page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def tap(x, y):
        box = canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320, 'y':y*box['height']/200})
        page.wait_for_timeout(300)
    def snap(name, menu=False, debug=False):
        page.wait_for_timeout(300)
        path = root/'build'/f'debug-{name}.png'
        canvas.screenshot(path=path)
        with Image.open(path) as raw:
            frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
            assert (frame.getpixel((4,42))==(10,16,33))==menu, name
            assert (frame.getpixel((271,3))==(18,25,49))==debug, name
            return frame
    key('F8')
    tap(130,32)
    key('4')
    snap('atlas-sur',debug=True)
    def hover(x,y):
        box=canvas.bounding_box()
        canvas.hover(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    for text,x,y in [('grieta',135,96),('playa',180,141)]:
        points=set(label_pixels(text,x,y))
        hover(x,y)
        shown=snap('atlas-'+text,debug=True)
        assert points and all(shown.getpixel(p)==palette[15] for p in points),text
        # Apartar el cursor sin hacer clic ni cambiar de mapa.
        hover(250,170)
        hidden=snap('atlas-sin-'+text,debug=True)
        assert sum(hidden.getpixel(p)==palette[15] for p in points)<len(points)//4,text
    # Dejar vencer SC 40 en tierra antes de cruzar el borde.
    page.wait_for_timeout(10200)
    tap(26,28)
    patterns=list(flight_patterns())
    found=set()
    until=monotonic()+19
    while len(found)<2 and monotonic()<until:
        png=canvas.screenshot()
        with Image.open(BytesIO(png)) as raw:
            frame=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        for actor,age,points in patterns:
            if actor in found:
                continue
            if all(frame.getpixel(p)==rgb for p,rgb in points.items()):
                (root/'build'/f'debug-atlas-buitre-{actor}-{age}.png').write_bytes(png)
                found.add(actor)
                break
    assert found=={0,1},('Buitres',found,errors)
    snap('atlas-oeste',debug=True)
    tap(118,58)
    page.wait_for_timeout(13200)
    before=snap('atlas-fuerte',debug=True)
    key('p')
    tap(150,129)
    page.wait_for_timeout(1800)
    after=snap('atlas-cuerda',debug=True)
    assert before.crop((136,120,168,144)).tobytes()!=after.crop((136,120,168,144)).tobytes()
    assert len(set(after.crop((157,162,210,171)).getdata()))>1
    # F8, Rutas 6. El tramo entre x=170 y 266 es mar abierto, sin salidas.
    key('F8')
    tap(160,32)
    key('6')
    # SC 166 rotula al remero durante 60 pasos sobre la zona de comparación.
    hover(250,110)
    page.wait_for_timeout(2200)
    still=snap('atlas-mar',debug=True)
    strip=(170,160,267,176)
    patterns=list(wake_patterns())
    tap(285,168)
    seen=[]
    until=monotonic()+7
    while monotonic()<until:
        png=canvas.screenshot()
        with Image.open(BytesIO(png)) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        # La celda 4 y la 5 comparten el píxel rojo a (+1,-2) del ancla.
        for x in range(184,265):
            if frame.getpixel((x+1,166))!=palette[12]:continue
            if seen and x<seen[-1]+8:continue
            if any(all(frame.getpixel((x+dx,168+dy))==rgb!=still.getpixel((x+dx,168+dy))
                       for (dx,dy),rgb in marks.items()) for marks in patterns):
                seen.append(x)
                (root/'build'/f'debug-atlas-estela-{len(seen)}.png').write_bytes(png)
                break
        if len(seen)>=3:break
    assert len(seen)>=3,('Estela',seen,errors)
    # Tras alcanzar el destino deben desaparecer también las marcas más antiguas.
    page.wait_for_timeout(4500)
    stopped=snap('atlas-mar-reposo',debug=True)
    assert stopped.crop(strip).tobytes()==still.crop(strip).tobytes()
    assert stopped.crop((278,160,294,176)).tobytes()!=still.crop((278,160,294,176)).tobytes()
    assert not errors,errors
    browser.close()
    print('OK mapa sur, oeste, dos buitres, fuerte, cuerda y estela',seen)
