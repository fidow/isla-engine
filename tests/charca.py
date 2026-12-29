"""Prueba la charca antes y después de restablecer el agua en depuración en la compilación web con un perfil desechable."""
from color_vga import vga_bytes
from pathlib import Path
from PIL import Image
import json
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1000, 'height': 800}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    canvas = page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def tap(x, y):
        box = canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320, 'y':y*box['height']/200})
        page.wait_for_timeout(300)
    def snap(name, menu=False, debug=False):
        page.wait_for_timeout(300)
        path = root/'build'/f'debug-{name}.png'
        canvas.screenshot(path=path)
        with Image.open(path) as raw:
            frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
            assert (frame.getpixel((4,42))==(8,16,32))==menu, name
            assert (frame.getpixel((271,3))==(16,24,48))==debug, name
            return frame
    key('F8')
    tap(130,32)
    key('4')
    tap(121,3)
    page.wait_for_timeout(12000)
    snap('centro',debug=True)
    tap(116,131)
    page.wait_for_timeout(8500)
    snap('cauce',debug=True)
    tap(162,139)
    page.wait_for_timeout(1000)
    tap(221,157)
    page.wait_for_timeout(10500)
    dry=snap('charca-seca',debug=True)
    key('i')
    key('5')
    key('F8')
    wet=snap('charca-llena',debug=True)
    palette=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0040.json').read_bytes())]
    def matches(im,n,x,y):
        with Image.open(root/f'assets/objects/0040-{n:04}.png') as src:
            return all(im.getpixel((x+i,y+j))==palette[src.getpixel((i,j))]
                       for i in range(src.width) for j in range(src.height))
    def waterfall(im):
        return [i for i in range(3) if matches(im,576+i,120,24) and matches(im,579+i,120,56)]
    assert not waterfall(dry) and len(waterfall(wet))==1
    assert not matches(wet,582,168,128)
    def region(im):
        return im.crop((120,24,200,72)).tobytes()
    assert region(wet)!=region(dry)
    assert any(region(snap('charca-agua',debug=True))!=region(wet) for _ in range(5))
    key('p')
    tap(178,132)
    # La marcha inicia el contador de 60 pasos de Herman. Verificar la
    # cuerda antes de que su entrada oculte el objeto y bloquee el guardado.
    page.wait_for_timeout(500)
    taken=snap('charca-cuerda',debug=True)
    assert matches(taken,582,168,128) and len(waterfall(taken))==1
    def cord(im):
        return im.crop((157,153,220,162)).tobytes()
    assert len(set(taken.crop((157,153,220,162)).getdata()))>1
    assert cord(taken)!=cord(wet)
    page.click('#save')
    key('r')
    page.click('#load')
    restored=snap('charca-cargada',debug=True)
    assert matches(restored,582,168,128) and len(waterfall(restored))==1
    assert region(restored)!=region(dry)
    assert taken.crop((168,128,192,136)).tobytes()==restored.crop((168,128,192,136)).tobytes()
    assert not errors,errors
    browser.close()
    print('OK cauce, charca, agua animada, cuerda y carga')
