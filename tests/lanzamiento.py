"""Cima, sala 11. Hundir el barco con el ángulo inicial y reponer la roca."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[vga_bytes(c) for c in json.loads((assets/'palettes/0011.json').read_bytes())]

def colors(image):
    return b''.join(palette[i] for i in image.tobytes())

with Image.open(assets/'backgrounds/0011.png') as background:
    ship=colors(background.crop((232,32,256,48)))
with Image.open(assets/'objects/0011-0952.png') as sea:
    sunk=colors(sea)
assert ship!=sunk

# Guybrush tapa la izquierda del hueco al empujar y colocar la roca.
rocks={}
for n in range(123,127):
    with Image.open(assets/f'objects/0011-{n:04}.png') as layer:
        rocks[n]=colors(layer.crop((13,0,24,24)))
assert rocks[126] not in [rocks[n] for n in range(123,126)]

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def tap(x,y):
        box=canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320,'y':y*box['height']/200})
    def wait(label,condition,timeout=15):
        deadline=monotonic()+timeout
        while monotonic()<deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if condition(frame):
                return frame
            page.wait_for_timeout(80)
        frame.save(root/'build'/f'lanzamiento-{label}.png')
        raise AssertionError((label,errors))
    def water(frame,camera):
        return frame.crop((232-camera,32,256-camera,48)).tobytes()
    def rock(frame,camera):
        return frame.crop((213-camera,88,224-camera,112)).tobytes()
    def verbs(frame):
        return frame.crop((2,153,31,161)).tobytes()

    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    tap(160,32)
    page.wait_for_timeout(250)
    page.keyboard.press('4')
    start=wait('barco',lambda f:water(f,0)==ship and palette[2] in verbs(f))
    page.keyboard.press('s')
    tap(212,100)
    # En la partida original el empujón termina en (204,103) con cámara cero.
    camera=0
    wait('hundimiento',lambda f:water(f,camera)==sunk and rock(f,camera)==rocks[126],25)
    # La aproximación pone en marcha a Herman. Esperar a su primera intervención
    # y cerrar las opciones antes de volver a probar una orden sobre el montón.
    wait('visita',lambda f:tuple(palette[14]) in f.crop((0,0,265,50)).getdata() and verbs(f)!=verbs(start))
    page.keyboard.press('Escape')
    wait('opciones',lambda f:len(set(f.crop((4,171,280,195)).getdata()))>1,6)
    page.keyboard.press('3')
    page.wait_for_timeout(200)
    page.keyboard.press('Escape')
    wait('control',lambda f:water(f,camera)==sunk and rock(f,camera)==rocks[126]
         and verbs(f)==verbs(start),12)

    page.keyboard.press('p')
    tap(280-camera,108)
    # Al volver a (201,104) desde el montón, la cámara conserva nueve franjas.
    camera=72
    wait('reposicion',lambda f:water(f,camera)==sunk and verbs(f)==verbs(start)
         and rock(f,camera) in (rocks[123],rocks[124],rocks[125]))
    assert not errors,errors
    browser.close()
    print('OK cima, ángulo 2, barco hundido y nueva roca del montón')
