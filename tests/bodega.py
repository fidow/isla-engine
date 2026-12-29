"""Observa las dos animaciones de la bodega en el mismo fotograma web."""
from color_vga import vga_bytes
from io import BytesIO
from pathlib import Path
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=[vga_bytes(c) for c in json.loads((root/'assets/palettes/0008.json').read_bytes())]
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
    def click(x,y):
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def floor():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST).crop((200,120,232,144)).tobytes()
    with Image.open(root/'assets/backgrounds/0008.png') as background:
        initial=b''.join(palette[p] for p in background.crop((200,120,232,144)).getdata())
    assert floor()==initial and initial!=tile(95)
    click(55,165)
    click(216,132)
    page.wait_for_timeout(1600)
    click(155,125)
    for _ in range(24):
        if floor()==tile(95):break
        page.wait_for_timeout(150)
    else:
        canvas.screenshot(path=root/'build/bodega-suelo.png')
        raise AssertionError('No aparece la imagen 95 del suelo tras recoger la cuerda')
    assert not errors,errors
    browser.close()
    print('OK animación de bodega y retirada de la cuerda píxel a píxel')
