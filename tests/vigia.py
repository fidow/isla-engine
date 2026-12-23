"""Vuelve desde la casa de Carla al mirador y habla dos veces con el vigía."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/vigia.json').read_bytes())
palette=json.loads((root/'assets/palettes/0038.json').read_bytes())
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')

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
    return ink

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
    def snapshot():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def wait_room(room):
        colors=[bytes.fromhex(c) for c in json.loads((root/f'assets/palettes/{room}.json').read_bytes())]
        strip=(0,14,100,24)
        with Image.open(root/f'assets/backgrounds/{room}.png') as bg:
            expected=b''.join(colors[p] for p in bg.crop(strip).getdata())
        until=monotonic()+12
        while monotonic()<until:
            frame=snapshot()
            if frame.crop(strip).tobytes()==expected:return
        frame.save(root/'build'/f'vigia-{room}-error.png')
        raise AssertionError((room,errors))
    def expect(key,index,color,exact=None):
        # El prefijo cabe en la primera línea incluso cuando la frase se reparte en dos.
        ink=pattern(exact if exact is not None else lines[key][index][:24])
        rgb=tuple(bytes.fromhex(palette[color]))
        until=monotonic()+8
        while monotonic()<until:
            frame=snapshot()
            pixels=frame.load()
            for y in range(24,52):
                for x in range(3,320-max(i for i,j in ink)):
                    if all(pixels[x+i,y+j]==rgb for i,j in ink):
                        frame.save(root/'build'/f'vigia-{key}-{index}.png')
                        click(4,135)
                        return
        frame.save(root/'build'/f'vigia-{key}-{index}-error.png')
        raise AssertionError((key,index,errors))

    # F8 → reclutar a Carla. El estado ya incluye la carta y las tres pruebas.
    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    click(60,32)
    page.wait_for_timeout(200)
    page.keyboard.press('2')
    wait_room('0061')
    click(11,110)
    wait_room('0085')
    # LS 203 no acepta órdenes durante el trayecto automático desde casa
    # de Carla. El rótulo de la zona solo aparece al recuperar el control.
    box=canvas.bounding_box()
    canvas.hover(position={'x':76.5*box['width']/320,'y':115.5*box['height']/200})
    ink=pattern('puesto de vigía')
    white=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0085.json').read_bytes())[15]))
    until=monotonic()+15
    while monotonic()<until:
        frame=snapshot()
        if all(frame.getpixel((37+x,105+y))==white for x,y in ink):break
    else:
        frame.save(root/'build/vigia-mapa-error.png')
        raise AssertionError('No se pudo elegir el puesto de vigía tras salir de casa de Carla')
    click(76,115)
    wait_room('0038')
    click(98,89,'right')
    expect('askGovernor',0,15)
    for i in range(2):expect('lostGovernor',i,7)
    page.wait_for_timeout(300)  # La conversación se cierra al actualizar el estado.
    page.keyboard.press('t')
    click(98,89)
    for i in range(3):expect('alreadyAnswered',i,7)
    # Aislar el saludo de LS 202 sin consumir los ciclos del primer diálogo.
    page.reload()
    page.wait_for_selector('#save:enabled')
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.click('#save')
    state=page.evaluate("localStorage.getItem('isla.coast.save')").split()
    assert state[2]=='38' and state[10]=='0'
    state[10]='1'  # Bit 108. El vigía ya conoce al protagonista.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(2400)
    click(98,89,'right')
    ink=pattern(lines['party'][0][:18])
    until=monotonic()+8
    while monotonic()<until:
        frame=snapshot()
        if all(frame.getpixel((13+x,154+y))==tuple(bytes.fromhex(palette[11])) for x,y in ink):
            break
    else:
        raise AssertionError('No apareció la primera opción del vigía')
    page.keyboard.press('1')
    expect('party',0,15)
    expect('help',0,7)
    expect('familiar',0,7,lines['familiar'][0].replace('{apellido}','Threewink'))
    assert not errors,errors
    browser.close()
    print('OK regreso al mirador, carta, dos conversaciones y apellido del vigía')
