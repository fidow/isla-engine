"""Observa las dos animaciones de la bodega en el mismo fotograma web."""
from io import BytesIO
from pathlib import Path
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=[bytes.fromhex(c) for c in json.loads((root/'assets/palettes/0008.json').read_bytes())]
def tile(n):
    with Image.open(root/f'assets/objects/0008-{n:04}.png') as im:
        return b''.join(palette[p] for p in im.getdata())
phases={(tile(99+i),tile(102+i)):i for i in range(3)}
assert len(phases)==3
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
    page.keyboard.press('3')
    page.wait_for_timeout(600)
    seen=set()
    for _ in range(36):
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        pair=tuple(frame.crop((x,y,x+16,y+16)).tobytes() for x,y in [(248,88),(64,112)])
        assert pair in phases,'Fotogramas desincronizados o distintos de los recursos de bodega'
        seen.add(phases[pair])
        if len(seen)==3:break
        page.wait_for_timeout(43)
    assert seen=={0,1,2} and not errors,(seen,errors)
    browser.close()
    print('OK tres parejas sincronizadas en la bodega')
