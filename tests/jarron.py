"""Usa el jarrón en el barril de la cocina antes del robo y recarga la partida."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/grog.json').read_bytes())['shattered']
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')
white=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0041.json').read_bytes())[15]))

def pattern(text):
    x=0
    ink=[]
    for char in text:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((x+g['x']+i,g['y']+j))
        x+=g['w']
    left=max(3,50-x//2)
    return [(left+i,j) for i,j in ink]

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def store(data):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(data)+'\n')
    def expect(index):
        ink=pattern(lines[index])
        until=monotonic()+6
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                scene=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            pixels=scene.load()
            if any(sum(pixels[x,y+j]==white for x,j in ink)>=.95*len(ink) for y in range(72,93)):
                scene.save(root/'build'/f'jarron-{index}.png')
                click(4,135)
                return
        scene.save(root/'build'/f'jarron-{index}-error.png')
        raise AssertionError((lines[index],errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    state[2:5]=['41','51','129']  # Entrada de cocina, dentro de la zona transitable.
    state[7]=state[-1]='1'
    state[-92:-87]=['0','0','1','1','1']  # Sin robo, perros dormidos, puerta abierta y jarrón.
    store(state)
    page.click('#load')
    page.wait_for_timeout(500)
    initial=save()
    assert initial[2:5]==state[2:5] and initial[-92:-87]==state[-92:-87],initial
    page.keyboard.press('u')
    click(20,193)
    click(20,128)
    expect(0)
    expect(1)
    page.wait_for_timeout(350)
    broken=save()
    assert broken[2]=='41' and broken[-92:-87]==['0','1','1','1','0'],broken
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(500)
    # Obligar al guardado a escribir el estado cargado para descartar una lectura obsoleta.
    store(initial)
    restored=save()
    assert restored[2:5]==broken[2:5] and restored[-92:-87]==broken[-92:-87],restored
    assert not errors,errors
    browser.close()
    print('OK jarrón pulverizado antes del robo, mensajes y persistencia')
