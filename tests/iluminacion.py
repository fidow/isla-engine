"""F8, iluminación del muelle y texto visible con la escena apagada."""
from io import BytesIO
from pathlib import Path
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=[tuple(bytes.fromhex(c)) for c in json.loads((root/'assets/palettes/0033.json').read_bytes())]

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(160)

    def image():
        page.wait_for_timeout(180)
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)

    def tap(x,y):
        box=canvas.bounding_box()
        canvas.tap(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(180)

    key('F8')
    key('2')
    scene=(0,12,320,144)
    normal=image().crop(scene)
    assert len(set(normal.getdata()))>20
    key('F8')
    key('l')
    key('F8')
    dark=image()
    # La luz de la sala no altera la paleta del actor en la edición VGA.
    unlit=list(dark.crop(scene).getdata())
    assert unlit.count(palette[0])>len(unlit)*0.90
    colors={a for a,b in zip(unlit,normal.getdata()) if a==b and a!=palette[0]}
    assert len(colors)>3,colors
    assert sum(a==b and a!=palette[0] for a,b in zip(unlit,normal.getdata()))>20
    print('Colores conservados con el fondo apagado',len(colors))
    assert len(set(dark.crop((0,153,320,200)).getdata()))>2
    key('l')
    tap(268-147,117)
    assert list(image().crop(scene).getdata()).count(palette[15])>30
    key('Escape')
    key('F8')
    tap(32,185)
    key('F8')
    assert len(set(image().crop(scene).getdata()))>20
    key('F9')
    # EN 18 consulta el modo global al llegar andando, con el ajuste local apagado.
    key('F8')
    key('c')
    tap(127,30)
    key('4')
    tap(148,100)
    page.wait_for_timeout(1750)
    frame=image()
    phrase=json.loads((root/'game/dialogues/playa.json').read_bytes())['crackFirst'][0]
    glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
    white=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0018.json').read_bytes())[15]))
    points=[]
    x=0
    with Image.open(root/'assets/fonts/1.png') as sheet:
        for ch in phrase:
            g=glyphs[ch]
            points.extend((x+g['x']+i,g['y']+j) for i in range(g['w']) for j in range(g['h'])
                          if sheet.getpixel((g['u']+i,g['v']+j)))
            x+=g['w']
    def caption(pic):
        return any(all(pic.getpixel((i+dx,j+dy))==white for dx,dy in points)
                   for j in range(2,133) for i in range(3,321-x))
    assert points and caption(frame),phrase
    tap(12,12)
    assert not caption(image())
    key('F9')
    assert not errors,errors
    browser.close()
    print('Muelle, iluminación con teclado y tacto, texto en la oscuridad')
