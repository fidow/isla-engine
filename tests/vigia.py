"""Vuelve desde la casa de Carla al mirador y habla dos veces con el vigía."""
from color_vga import vga_bytes
from reloj_vga import instalar_reloj
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern, speech_pixels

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
    instalar_reloj(page)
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
        colors=[vga_bytes(c) for c in json.loads((root/f'assets/palettes/{room}.json').read_bytes())]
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
        text=exact if exact is not None else lines[key][index]
        ink=speech_pattern(text,154 if color==15 else 107,26)
        rgb=tuple(vga_bytes(palette[color]))
        until=monotonic()+8
        while monotonic()<until:
            frame=snapshot()
            pixels=frame.load()
            if all(pixels[p]==(rgb if c==1 else (0,0,0)) for p,c in ink.items()):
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
    ink=speech_pixels('puesto de vigía',76,115)
    white=tuple(vga_bytes(json.loads((root/'assets/palettes/0085.json').read_bytes())[15]))
    until=monotonic()+15
    while monotonic()<until:
        frame=snapshot()
        if all(frame.getpixel(p)==white for p in ink):break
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
    state[150]='0'  # Registros iniciales y fase 0 para SC 156.
    state[10]='1'  # Bit 108. El vigía ya conoce al protagonista.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.evaluate('holdClock()')
    page.click('#load')
    page.evaluate('gameCycles(24)')
    click(98,89,'right')
    page.evaluate('gameCycles(70)')
    ink=pattern(lines['party'][0][:18])
    until=monotonic()+8
    while monotonic()<until:
        frame=snapshot()
        if all(frame.getpixel((13+x,154+y))==tuple(vga_bytes(palette[11])) for x,y in ink):
            break
    else:
        raise AssertionError('No apareció la primera opción del vigía')
    page.keyboard.press('1')
    page.evaluate('gameCycles(2)')
    expect('party',0,15)
    page.evaluate('gameCycles(1)')
    expect('help',0,7)
    page.evaluate('gameCycles(1)')
    # Al avanzar ¡Socorro! el reloj lleva 24 + 70 + 2 + 1 ciclos.
    # Tras esos 97 sorteos, SC 141 obtiene (0, 2, 1, 2) en apellidos.py.
    expect('familiar',0,7,lines['familiar'][0].replace('{apellido}','Thrabword'))
    assert not errors,errors
    browser.close()
    print('OK regreso al mirador, carta, dos conversaciones y apellido del vigía')
