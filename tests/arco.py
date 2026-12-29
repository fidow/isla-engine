"""Cruce del arco y conversación con el encargado tras completar las tres pruebas."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern

root=Path(__file__).resolve().parents[1]
colors=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0034.json').read_bytes())]
with Image.open(root/'assets/backgrounds/0034.png') as bg:
    # La franja superior evita el aviso de guardado y el paso de los peatones.
    strips={x:[colors[p] for p in bg.crop((x,15,x+120,29)).getdata()] for x in (0,368)}

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        bounds=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*bounds['width']/320,'y':(y+.5)*bounds['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def check(name,camera,x,y):
        until=monotonic()+15
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                scene=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            sample=scene.crop((0,15,120,29)).getdata()
            if sum(a==b for a,b in zip(sample,strips[camera]))>=.95*len(sample):
                data=save()
                if data[2:5]==['34',str(x),str(y)]:
                    scene.save(root/'build'/f'arco-{name}.png')
                    return
            page.wait_for_timeout(120)
        scene.save(root/'build'/f'arco-{name}-error.png')
        raise AssertionError((name,camera,x,y,save()[2:5],errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    # Partir del acceso a la cárcel en la mitad del pueblo.
    state[2:5]=['34','463','79']
    state[7]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    check('inicio',368,463,79)
    click(380-368,110)
    check('oeste',0,229,98)
    click(270,110)
    check('pueblo',368,397,108)
    # Partida previa al secuestro, con las tres pruebas de secuestro.py.
    assert state[:2]==['ISLA','23'] and len(state)==211
    state[3:5]=['397','108']
    state[8]='1'
    state[-103]='2'
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[-83]=state[-80]='1'
    state[-65:-60]=['65535','65535','0','4','0']
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-47:-45]=['1','1']
    state[-44:-42]=['1','1']
    state[-41]='1'
    state[-15:-12]=['2','2','2']
    state[-10]='3'
    state[-6]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    check('pruebas',368,397,108)
    assert save()[196:199]==['2']*3
    lines=json.loads((root/'game/dialogues/callejon.json').read_bytes())
    def phrase(key,color):
        expected={p:colors[color if ink==1 else 0]
                  for p,ink in speech_pattern(lines[key][0],80,30).items()}
        until=monotonic()+10
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                scene=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if all(scene.getpixel(p)==rgb for p,rgb in expected.items()):
                scene.save(root/'build'/f'arco-{key}.png')
                return
            page.wait_for_timeout(50)
        scene.save(root/'build'/f'arco-{key}-error.png')
        raise AssertionError((key,errors))
    click(380-368,110)
    phrase('reserve008F',11)
    # Avanzar de la bienvenida al menú y repetir la primera opción con voz de Guybrush.
    click(200,40)
    page.wait_for_timeout(200)
    page.keyboard.press('1')
    phrase('reserve011E',15)
    assert not errors,errors
    browser.close()
    print('OK arco, marcha, cámara, reserva y primera contestación')
