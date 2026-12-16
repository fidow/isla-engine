"""Comprobar el salto de la presentación y la exploración opcional del mirador."""
from io import BytesIO
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=json.loads((root/'assets/palettes/0096.json').read_bytes())
with Image.open(root/'assets/backgrounds/0096.png') as source:
    source.putpalette(bytes.fromhex(''.join(palette)))
    title=source.convert('RGB')
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    errors=[]
    def intro():
        page=browser.new_page(viewport={'width':1200,'height':900})
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto('http://127.0.0.1:8138/')
        page.wait_for_selector('#save:enabled',timeout=60000)
        # Mostrar cada píxel lógico en un cuadrado de 3 × 3 sin redondeo de CSS.
        page.add_style_tag(content='canvas {width:960px!important;height:600px!important}')
        page.wait_for_timeout(450)
        return page
    def save(page,room):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        page.wait_for_function("localStorage.getItem('isla.coast.save')!==null",timeout=5000)
        fields=page.evaluate("localStorage.getItem('isla.coast.save')").split()
        assert fields[0]=='ISLA' and int(fields[2])==room,fields[:9]
        return tuple(map(int,fields[3:5]))

    page=intro()
    page.keyboard.press('Escape')
    canvas=page.locator('canvas')
    for _ in range(12):
        page.wait_for_timeout(100)
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if frame.tobytes()==title.tobytes():break
    else:
        frame.save(root/'build/presentacion-error.png')
        raise AssertionError('No se mostró el título 0096 de la primera parte')
    page.keyboard.press('Escape')
    page.wait_for_timeout(4500)
    assert save(page,33)==(346,133)
    page.close()

    page=intro()
    page.keyboard.press('v')
    page.wait_for_timeout(350)
    start=save(page,38)
    page.locator('canvas').click(position={'x':175*3+1,'y':106*3+1})
    page.wait_for_timeout(3500)
    moved=save(page,38)
    assert moved==(175,106) and moved!=start,(start,moved)
    assert not errors,errors
    browser.close()
    print('OK Esc → primera parte → Esc → muelle y V → exploración del mirador')
