"""Observa la olla y el fuego de la cocina del barco en el mismo fotograma web."""
from color_vga import vga_bytes
from io import BytesIO
from pathlib import Path
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=[vga_bytes(c) for c in json.loads((root/'assets/palettes/0014.json').read_bytes())]
def tile(n):
    with Image.open(root/f'assets/objects/0014-{n:04}.png') as im:
        return b''.join(palette[p] for p in im.getdata())
phases={(tile(177+i),tile(179+i)):i for i in range(2)}
assert len(phases)==2
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    box=canvas.bounding_box()
    canvas.click(position={'x':100*box['width']/320,'y':32*box['height']/200})
    page.wait_for_timeout(250)
    page.keyboard.press('2')
    page.wait_for_timeout(600)
    seen=set()
    for _ in range(36):
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        pair=tuple(frame.crop((x,y,x+w,y+h)).tobytes() for x,y,w,h in [(176,96,48,16),(184,112,16,8)])
        assert pair in phases,'Fotogramas desincronizados o distintos de los recursos de cocina'
        seen.add(phases[pair])
        if len(seen)==2:break
        page.wait_for_timeout(43)
    assert seen=={0,1} and not errors,(seen,errors)
    browser.close()
    print('OK olla y fuego sincronizados en ambas fases de la cocina del barco')
