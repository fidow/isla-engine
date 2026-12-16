"""Cruza el arco de la calle alta en ambos sentidos antes de completar las pruebas."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
colors=[tuple(bytes.fromhex(c)) for c in json.loads((root/'assets/palettes/0034.json').read_bytes())]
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
    assert not errors,errors
    browser.close()
    print('OK arco de la calle alta, cámara y posición al ir y volver')
