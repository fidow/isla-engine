"""Comprueba el diálogo de la tripulación desde la cocina del barco en Chromium."""
from color_vga import vga_bytes
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern
from lienzo_320 import preserve_canvas, snapshot

root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/camarote.json').read_bytes())
palette=json.loads((root/'assets/palettes/0019.json').read_bytes())
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')

def pattern(key):
    x=0
    ink=[]
    for char in lines[key][0]:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((x+g['x']+i,g['y']+j))
        x+=g['w']
    return ink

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
    def wait_room(room):
        colors=[vga_bytes(c) for c in json.loads((root/f'assets/palettes/{room}.json').read_bytes())]
        with Image.open(root/f'assets/backgrounds/{room}.png') as bg:
            # La cámara de cubierta puede desplazarse 32 píxeles antes del avistamiento.
            strips={b''.join(colors[p] for p in bg.crop((x,14,x+110,24)).getdata())
                    for x in range(min(32,bg.width-320)+1)}
        until=monotonic()+12
        while monotonic()<until:
            frame=snapshot(canvas)
            if frame.crop((0,14,110,24)).tobytes() in strips:return
        frame.save(root/'build'/f'motin-{room}-error.png')
        raise AssertionError((room,errors))
    def expect(key,color,menu=False):
        if menu:
            ink=pattern(key)
        else:
            center,y=(199,39) if color==14 else (114,45)
            speech=speech_pattern(lines[key][0],center,y)
        rgb=tuple(vga_bytes(palette[color]))
        until=monotonic()+6
        while monotonic()<until:
            frame=snapshot(canvas)
            pixels=frame.load()
            if not menu:
                if all(pixels[p]==(rgb if c==1 else (0,0,0)) for p,c in speech.items()):
                    frame.save(root/'build'/f'motin-{key}.png')
                    return y
                continue
            for y in range(145,192,8):
                if all(pixels[i,y+j]==rgb for i,j in ink):
                    frame.save(root/'build'/f'motin-{key}.png')
                    return y
        frame.save(root/'build'/f'motin-{key}-error.png')
        raise AssertionError((key,errors))

    def esperar_verbos():
        # LS 204 devuelve los verbos al terminar el diálogo. Pulsar sobre
        # el decorado mientras responden no adelanta esa devolución.
        until=monotonic()+8
        while monotonic()<until:
            frame=snapshot(canvas)
            if len(set(frame.crop((157,153,291,198)).getdata()))>1:return
        frame.save(root/'build/motin-verbos-error.png')
        raise AssertionError(('Falta el inventario al volver a cubierta',errors))

    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    click(100,32)
    page.wait_for_timeout(250)
    page.keyboard.press('5')
    wait_room('0014')
    click(25,92)
    wait_room('0009')
    click(271,55)
    wait_room('0019')
    click(201,118,'right')
    first=expect('crewGuys',2,True)
    click(45,first+3)
    expect('crewGuys',15)
    click(90,38)
    expect('crewEnough',14)
    esperar_verbos()
    page.keyboard.press('t')
    click(201,118)
    expect('crewHelp',2,True)
    back=expect('crewBack',2,True)
    click(44,back+3)
    expect('crewBack',15)
    esperar_verbos()
    click(201,118,'right')
    expect('crewHelp',2,True)
    assert not errors,errors
    browser.close()
    print('OK cocina, pasillo, cubierta, diálogo de la tripulación y segunda visita')
