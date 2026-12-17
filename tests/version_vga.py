"""Ctrl+V en el mirador del paquete web servido en 8138."""
from io import BytesIO
import json
from pathlib import Path
from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
ink=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0038.json').read_bytes())[9]))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')

    def frame():
        page.wait_for_timeout(120)
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)

    page.keyboard.press('Space')
    before=frame()
    page.keyboard.press('v')
    assert frame().tobytes()==before.tobytes()
    page.keyboard.press('Control+v')
    shown=frame()
    bounds=ImageChops.difference(before,shown).getbbox()
    assert bounds and bounds[3]<=24 and bounds[2]-bounds[0]>180,bounds
    changed=sum(a!=b and b==ink for a,b in zip(before.getdata(),shown.getdata()))
    assert changed>100,(ink,changed)
    page.wait_for_timeout(2500)
    assert frame().tobytes()==before.tobytes() and not errors,errors
    browser.close()
    print('Ctrl+V, tinta 9, restauración del mirador',bounds,changed)
