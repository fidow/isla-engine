"""Playa norte, sala 132. Llegada de Herman, charla del barco y despedida."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from tipografia import speech_pattern
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/herman.json').read_bytes())
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0001.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
glyphs.setdefault('…',glyphs['^'])  # Mismo glifo de ocho píxeles que en recursos.py.
atlas=Image.open(assets/'fonts/1.png')
suit=json.loads((assets/'animations/0075.json').read_bytes())
herman=palette[suit['palette'][13]]

def letters(text,x,y):
    points=[]
    for ch in text:
        if ch not in glyphs:continue
        glyph=glyphs[ch]
        for j in range(glyph['h']):
            for i in range(glyph['w']):
                if atlas.getpixel((glyph['u']+i,glyph['v']+j)):
                    points.append((x+glyph['x']+i,y+glyph['y']+j))
        x+=glyph['w']
    return points

def speech(text,x,y):
    return speech_pattern(text,x,y-80)

def match(frame,points,*inks):
    if isinstance(points,dict):
        return all(frame.getpixel(p)==(inks[0] if v==1 else palette[0]) for p,v in points.items())
    return all(frame.getpixel(p) in inks for p in points)

menu=[]
for i,key in enumerate(('0673','06BE','0727')):
    menu+=letters(str(i+1),1,172+9*i)
    menu+=letters(lines['herman'+key][0],12,172+9*i)

def position(frame):
    # El color 254 del traje 75 no se usa en la barca, el fondo ni Guybrush.
    region=frame.crop((110,40,265,118))
    pixels=[(110+i%155,40+i//155) for i,color in enumerate(region.getdata()) if color==herman]
    if len(pixels)<4:return None
    return tuple(round(sum(axis)/len(axis)) for axis in zip(*pixels))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def tap(x,y):
        bounds=canvas.bounding_box()
        canvas.tap(position={'x':(x+.5)*bounds['width']/320,'y':(y+.5)*bounds['height']/200})
    def shot():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def wait(label,test,timeout=8):
        until=monotonic()+timeout
        while monotonic()<until:
            if test(shot()):
                print(label,flush=True)
                return
            page.wait_for_timeout(60)
        raise AssertionError((label,errors))

    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    tap(258,32)
    page.wait_for_timeout(250)
    page.keyboard.press('3')
    page.wait_for_timeout(450)
    assert position(shot()) is None
    # Suelo libre por encima de la barca, que empieza en y=104.
    start=monotonic()
    tap(105,100)
    path=[]
    intro=lines['herman02A0']+lines['herman02D5']
    # La altura se calcula desde los pies, independientemente de la escala del traje.
    first=speech(intro[0],135,100)
    def arrives(frame):
        point=position(frame)
        if point:path.append((monotonic()-start,*point))
        return match(frame,first,palette[14])
    wait(intro[0],arrives,14)
    assert path and path[0][0]>=2.5 and path[0][1]>200,path
    assert abs(path[-1][1]-135)<=12 and path[-1][2]>path[0][2]+10,path
    for text in intro[1:]:
        tap(42,36)
        points=speech(text,135,100)
        wait(text,lambda frame:match(frame,points,palette[14]))
    tap(42,36)
    wait('Las tres respuestas sobre el barco',lambda frame:match(frame,menu,palette[11],palette[14]))
    tap(38,193)
    reply=speech(lines['herman0727'][0],105,100)
    wait('Respuesta de Guybrush',lambda frame:match(frame,reply,palette[15]))
    page.keyboard.press('Escape')
    opening=letters('Abrir',2,153)
    wait('Vuelve el panel durante la retirada',
         lambda frame:position(frame) is not None and match(frame,opening,palette[2]))
    page.keyboard.press('l')
    # El verbo conserva su tinta normal. La orden elegida se ve en la línea superior.
    look=letters('Mirar',100,162)
    order=letters('Mirar',(320-sum(glyphs[c]['w'] for c in 'Mirar'))//2,144)
    wait('Control recuperado',
         lambda frame:match(frame,look,palette[2]) and match(frame,order,palette[3]))
    wait('Herman se marcha',lambda frame:position(frame) is None and match(frame,opening,palette[2]))
    # F8 usa la ranura temporal. La visita no debe repetirse al cargar.
    page.click('#save')
    page.keyboard.press('r')
    page.wait_for_timeout(300)
    page.click('#load')
    page.wait_for_timeout(450)
    tap(151,96)
    page.wait_for_timeout(5300)
    restored=shot()
    assert position(restored) is None and match(restored,opening,palette[2])
    print('La visita no se repite al cargar',flush=True)
    assert not errors,errors
    browser.close()
