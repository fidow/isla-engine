"""Navega por el inspector F8 con teclado y táctil sin alterar las dos partidas."""
from color_vga import vga_bytes
from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')
palette=json.loads((root/'assets/palettes/0038.json').read_bytes())


def label(text,x,y,ink):
    color=tuple(vga_bytes(palette[ink]))
    points=[]
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return lambda image:all(image.getpixel(p)==color for p in points)


with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(150)

    def tap(x,y):
        box=canvas.bounding_box()
        canvas.tap(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(150)

    def expect(name,*checks):
        until=monotonic()+5
        while monotonic()<until:
            data=canvas.evaluate("c=>c.toDataURL().split(',')[1]")
            with Image.open(BytesIO(b64decode(data))) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if all(check(frame) for check in checks):return frame
            page.wait_for_timeout(50)
        frame.save(root/'build'/f'inspector-{name}-error.png')
        raise AssertionError((name,errors))

    def scene(room,testing=False):
        return expect(f'escena-{room}',label('Escena',14,8,14),label('Sala',14,32,15),
                      label(str(room),204,32,11),label('Sesión',14,160,15),
                      label('Prueba' if testing else 'Partida',204,160,11)).crop((8,24,312,174)).tobytes()

    def destinations():
        expect('destinos',label('Mirador',36,49,15),label('Muelle',36,67,15))

    def slot():
        return page.evaluate("localStorage.getItem('isla.coast.save')")

    def unchanged():
        assert slot()==original
        # En este perfil desechable se fuerza una escritura nueva para comparar el estado vivo.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        assert slot()==original

    key('v')
    key('Space')
    page.click('#save')
    original=slot()
    assert original and original.split()[2]=='38'
    key('F8')
    destinations()
    key('v')
    lookout=scene(38)
    key('ArrowRight')
    expect('barco',label('Barco',14,8,14))
    key('ArrowLeft')
    assert scene(38)==lookout
    key('Escape')
    destinations()
    key('F8')
    unchanged()

    # El muelle pertenece a la sesión de prueba y usa su propia ranura en memoria.
    key('F8')
    key('2')
    expect('muelle',label('DBG  F8',273,1,14))
    key('Space')
    page.click('#save')
    assert slot()==original
    key('F8')
    destinations()
    tap(268,185)
    dock=scene(33,True)
    tap(290,185)
    expect('barco-tactil',label('Barco',14,8,14))
    tap(25,185)
    assert scene(33,True)==dock
    tap(155,185)
    destinations()
    key('v')
    assert scene(33,True)==dock
    key('F8')
    expect('cierre',label('DBG  F8',273,1,14))

    # Saltar a otro destino y recargar permite verificar la ranura temporal.
    key('F8')
    key('1')
    key('F8')
    key('v')
    scene(38,True)
    key('F8')
    page.click('#load')
    key('F8')
    key('v')
    assert scene(33,True)==dock
    key('F9')
    unchanged()
    key('F8')
    key('v')
    assert scene(38)==lookout
    key('F8')
    unchanged()
    assert not errors,errors
    browser.close()
    print('OK inspector F8, teclado, táctil, guardado temporal y regreso con F9')
