"""Entrega la carta a Carla desde F8 y comprueba la presentación, el diálogo y la puerta 722."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/carla.json').read_bytes())
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')

def colors(room):
    return [tuple(bytes.fromhex(c)) for c in json.loads((assets/f'palettes/{room}.json').read_bytes())]

def image(name,palette):
    with Image.open(assets/name) as source:
        rgb=Image.new('RGB',source.size)
        rgb.putdata([palette[i] for i in source.getdata()])
        return rgb

outside=colors('0061')
inside=colors('0044')
house=image('backgrounds/0061.png',outside)
duel=image('backgrounds/0044.png',inside)
door=image('objects/0061-0722.png',outside)

def room(background,camera=0):
    expected=background.crop((camera,14,camera+100,24)).tobytes()
    return lambda frame:frame.crop((0,14,100,24)).tobytes()==expected

def speech(text,color):
    # El prefijo se queda en el primer renglón incluso en las frases largas.
    ink=[]
    offset=0
    for char in text[:24]:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((offset+g['x']+i,g['y']+j))
        offset+=g['w']
    right=320-max(x for x,y in ink)
    def visible(frame):
        pixels=frame.load()
        return any(all(pixels[x+i,y+j]==inside[color] for i,j in ink)
                   for y in range(30,55) for x in range(3,right))
    return visible

# Traje 68, fotograma final de la acción 6 hacia la derecha. La hoja está en la mano.
reader=json.loads((assets/'animations/0068.json').read_bytes())
cell=reader['frames'][reader['actions']['25']['0']['frames'][-1]]
sprite=image('sprites/0068.png',[inside[i] for i in reader['palette']])
paper=sprite.crop((cell['u']+9,cell['v']+7,cell['u']+15,cell['v']+13)).tobytes()
def holding(frame):
    x,y=134+cell['x']+9,123+cell['y']+7
    return frame.crop((x,y,x+6,y+6)).tobytes()==paper

def door_state(opened):
    # Los dos actores pueden tapar la parte inferior del umbral.
    expected=door.crop((0,0,16,6)) if opened else house.crop((360,48,376,54))
    return lambda frame:frame.crop((216,48,232,54)).tobytes()==expected.tobytes()

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':800,'height':700})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    # Escala entera para comparar los píxeles de la sala completa.
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def expect(name,predicate,timeout=10):
        until=monotonic()+timeout
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if predicate(frame):return frame
        frame.save(root/'build'/f'carta-carla-{name}-error.png')
        raise AssertionError((name,errors))

    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    click(60,32)
    page.wait_for_timeout(200)
    page.keyboard.press('2')
    expect('casa',room(house))
    click(315,95)
    expect('sendero',room(house,144))
    click(87,192)
    page.keyboard.press('g')
    click(167,165)
    click(240,66)

    first=speech(lines['show'][0],10)
    presentation=expect('presentacion',room(duel))
    assert not first(presentation),'Carla pregunta antes de ver la nota'
    started=monotonic()
    for key in ('show','shock','terrible','sailing','join','meet'):
        for i,text in enumerate(lines[key]):
            frame=expect(f'{key}-{i}',speech(text,15 if key=='sailing' else 10))
            if key=='show':
                assert monotonic()-started>1.5,'Falta la pausa de presentación de la carta'
                assert holding(frame),'Guybrush no sostiene la carta'
            click(4,135)

    expect('regreso',room(house,144))
    expect('abrir',door_state(True))
    expect('cerrar',door_state(False))
    # Repetir el encuentro tras ganar la camiseta. La tinta del texto
    # sigue siendo la 10 de VGA aunque el fondo use el remapeo de EN 62.
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(180)

    def verify_greeting(mode4):
        key('F8')
        key('2')
        expect('casa-retrato',room(house))
        if mode4:
            for k in ('F8','i','7','F8'):key(k)
        click(315,95)
        expect('sendero-retrato',room(house,144))
        key('t')
        click(240,66)
        original=colors('0062')
        mapping={8:4,6:5,2:3,10:15} if mode4 else {}
        palette=[original[mapping.get(i,i)] for i in range(256)]
        portrait=image('backgrounds/0062.png',palette)
        eyes=image('objects/0062-0723.png',palette)
        whole=(0,0,320,144)
        expect('antes-'+str(mode4),lambda f:f.crop(whole).tobytes()==portrait.tobytes())
        for cue in ('already','what'):
            if cue=='what':portrait.paste(eyes,(184,40))
            text=lines[cue][0]
            x=240-sum(glyphs[ch]['w'] for ch in text)//2
            ink=[]
            for ch in text:
                g=glyphs[ch]
                for j in range(g['h']):
                    for i in range(g['w']):
                        if atlas.getpixel((g['u']+i,g['v']+j)):
                            ink.append((x+g['x']+i,8+g['y']+j))
                x+=g['w']
            assert ink
            expected=portrait.crop((0,24,320,144)).tobytes()
            def visible(f):
                return (f.crop((0,24,320,144)).tobytes()==expected and
                        all(f.getpixel(p)==original[10] for p in ink))
            expect(cue+'-'+str(mode4),visible)
            click(4,135)
        key('Escape')

    verify_greeting(False)
    verify_greeting(True)
    assert not errors,errors
    browser.close()
    print('OK carta a Carla, presentación en sala 44, conversación y puerta 722 en sala 61')
