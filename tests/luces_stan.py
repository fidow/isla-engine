"""Sala 59. LS 202 solo al activar las luces desde el inventario de F8."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[vga_bytes(c) for c in json.loads((assets/'palettes/0059.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']

def tile(number):
    with Image.open(assets/f'objects/0059-{number:04}.png') as image:
        return b''.join(palette[p] for p in image.crop((0,0,40,16)).getdata())

# La primera variante es idéntica a la parte superior de la puerta abierta.
door=tile(682)
frames={tile(n):n for n in (687,688,689)}
assert len(frames)==3 and frames[door]==687

def label(frame,text,x,ink):
    with Image.open(assets/'fonts/1.png') as sheet:
        for ch in text:
            g=glyphs[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    if sheet.getpixel((g['u']+i,g['v']+j)):
                        p=(x+g['x']+i,157+g['y']+j)
                        assert frame.getpixel(p)==tuple(palette[ink]),(text,p)
            x+=g['w']

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def lights(active):
        key('F8')
        key('i')
        for current in (not active,active):
            if current==active:key('7')
            panel=frame()
            label(panel,'Luces de Stan (LS 202)',36,15)
            label(panel,'Apagar' if current else 'Encender',242,11 if current else 14)
        key('F8')

    def check(active):
        # Al terminar el paseo Stan queda a la izquierda de la puerta, con la cámara en cero.
        seen=set()
        deadline=monotonic()+(8 if active else 1)
        while monotonic()<deadline:
            image=frame()
            assert image.getpixel((271,3))==(16,24,48)
            pixels=image.crop((192,40,232,56)).tobytes()
            assert pixels in frames,('Fotograma desconocido',errors)
            if not active:assert pixels==door,frames[pixels]
            seen.add(frames[pixels])
            if len(seen)==3:break
        assert seen==({687,688,689} if active else {687}),seen

    key('v')
    page.click('#save')
    original=page.evaluate("localStorage.getItem('isla.coast.save')")
    assert original and original.split()[2]=='38'
    key('F8')
    box=canvas.bounding_box()
    canvas.click(position={'x':63.5*box['width']/320,'y':32.5*box['height']/200})
    page.wait_for_timeout(200)
    key('5')
    # Fijar el reloj al terminar el paseo. En el área del cuerpo, los
    # índices 7 y 228 del traje 21 se vuelven negros. El fondo no aplica
    # ninguna de esas dos sustituciones.
    page.wait_for_timeout(2200)
    key('Space')
    # El primer saludo de Stan cruza la franja de las luces mientras camina.
    check(False)
    def toggle():
        for name in ('F8','c','F8'):key(name)
    region=(78,75,120,123)
    normal=frame().crop(region)
    toggle()
    changed=frame().crop(region)
    pairs=list(zip(normal.getdata(),changed.getdata()))
    for index in (7,228):
        assert pairs.count((tuple(palette[index]),tuple(palette[0])))>0,index
    toggle()
    assert frame().crop(region).tobytes()==normal.tobytes()
    key('Space')
    lights(True)
    check(True)
    lights(False)
    check(False)
    key('F9')
    assert frame().getpixel((271,3))!=(16,24,48)
    assert page.evaluate("localStorage.getItem('isla.coast.save')")==original
    page.click('#save')
    assert page.evaluate("localStorage.getItem('isla.coast.save')").split()[2:5]==original.split()[2:5]
    assert not errors,errors
    browser.close()
    print('OK puerta estática, luces 687–689, apagado y regreso con F9')
