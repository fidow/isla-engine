"""Lee las dos páginas del cartel de la cubierta fantasma con el botón derecho."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')
white=bytes.fromhex(json.loads((root/'assets/palettes/0077.json').read_bytes())[15])

def pattern(text):
    """Compara la forma de cada letra con el atlas, sin depender de la altura del actor."""
    x=0
    ink=[]
    for char in text:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((x+g['x']+i,g['y']+j))
        x+=g['w']
    left=min(281-x//2,317-x)
    return [(left+i,j) for i,j in ink]

first=pattern('Pone: "HERRAMIENTAS Y MAZMORRAS"')
second=pattern('"PROHIBIDO EL PASO"')

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200},button=button)
    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def visible(image,letters):
        pixels=image.load()
        # El escalado CSS puede desplazar un trazo al volver a los 320 × 200 píxeles.
        return any(sum(pixels[x,y+j]==tuple(white) for x,j in letters)>=.95*len(letters)
                   for y in range(40,90))
    def expect(name,letters):
        until=monotonic()+5
        while monotonic()<until:
            image=frame()
            if visible(image,letters):
                image.save(root/'build'/f'cartel-{name}.png')
                return
        image.save(root/'build'/f'cartel-{name}-error.png')
        raise AssertionError(name)
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    click(258,162)
    page.wait_for_timeout(250)
    page.keyboard.press('1')
    page.wait_for_timeout(350)
    # Desplazar la cámara al extremo derecho para alcanzar la zona de x=456.
    click(300,133)
    page.wait_for_timeout(2600)
    click(304,88,'right')
    expect('herramientas',first)
    click(30,40)
    expect('prohibido',second)
    click(30,40)
    page.wait_for_timeout(300)
    end=frame()
    assert not visible(end,first) and not visible(end,second)
    assert not errors,errors
    browser.close()
    print('OK cartel 995, clic derecho, dos páginas y cierre')
