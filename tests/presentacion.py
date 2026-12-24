"""Comprobar el salto de la presentación y la exploración opcional del mirador."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=json.loads((root/'assets/palettes/0096.json').read_bytes())
with Image.open(root/'assets/backgrounds/0096.png') as source:
    source.putpalette(bytes.fromhex(''.join(palette)))
    title=source.convert('RGB')
def check_greeting(page):
    """Compara la tinta del texto en el lienzo con la fuente editable."""
    speech = json.loads((root/'game/dialogues/mirador.json').read_bytes())
    colors = json.loads((root/'assets/palettes/0038.json').read_bytes())
    font = json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
    atlas = Image.open(root/'assets/fonts/1.png')
    canvas = page.locator('canvas')
    # Longitudes anteriores al espacio sustituido por CR en LS 203.
    breaks = {13: 32, 14: 40, 22: 25}
    number = 0
    for i, pages in enumerate(speech):
        hero = i in (0, 2, 4, 7, 9, 11)
        center = (154 if i < 9 else 240) if hero else 107
        color = tuple(bytes.fromhex(colors[15 if hero else 7]))
        for text in pages:
            number += 1
            split = breaks.get(number)
            rows = [text] if split is None else [text[:split], text[split+1:]]
            pixels = []
            y = 16 + 106 - 80
            for row in rows:
                width = sum(font[c]['w'] for c in row)
                x = center - (width + 1)//2
                for c in row:
                    g = font[c]
                    for v in range(g['h']):
                        for u in range(g['w']):
                            if atlas.getpixel((g['u']+u, g['v']+v)):
                                pixels.append((x+g['x']+u, y+g['y']+v))
                    x += g['w']
                y += 8
            assert pixels
            deadline = monotonic() + (14 if number == 1 else 6)
            while monotonic() < deadline:
                with Image.open(BytesIO(canvas.screenshot())) as raw:
                    frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
                image = frame.load()
                if all(image[p] == color for p in pixels):
                    break
            else:
                frame.save(root/'build'/f'mirador-{number}-error.png')
                raise AssertionError((number, rows))
            page.keyboard.press('Enter')
    assert number == 25
    print('OK 25 páginas del saludo y tres saltos de línea en el lienzo')

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    errors=[]
    def intro():
        page=browser.new_page(viewport={'width':1200,'height':900})
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto('http://127.0.0.1:8138/')
        page.wait_for_selector('#save:enabled',timeout=60000)
        # Mostrar cada píxel lógico en un cuadrado de 3 × 3 sin redondeo de CSS.
        page.add_style_tag(content='canvas {width:960px!important;height:600px!important}')
        page.wait_for_timeout(450)
        return page
    def save(page,room):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        page.wait_for_function("localStorage.getItem('isla.coast.save')!==null",timeout=5000)
        fields=page.evaluate("localStorage.getItem('isla.coast.save')").split()
        assert fields[0]=='ISLA' and int(fields[2])==room,fields[:9]
        return tuple(map(int,fields[3:5]))

    def cursor(page,hidden,timeout=3000):
        page.wait_for_function(
            "hidden => (getComputedStyle(document.querySelector('canvas')).cursor==='none')===hidden",
            arg=hidden,timeout=timeout)

    page=intro()
    canvas=page.locator('canvas')
    canvas.hover()
    cursor(page,False)
    page.keyboard.press('Escape')
    cursor(page,True)
    for _ in range(12):
        page.wait_for_timeout(100)
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if frame.tobytes()==title.tobytes():break
    else:
        frame.save(root/'build/presentacion-error.png')
        raise AssertionError('No se mostró el título 0096 de la primera parte')
    # LS 200 no debe dejar invisible el puntero al interrumpir la cartela.
    page.locator('#save').hover()
    assert page.locator('#save').evaluate("button=>getComputedStyle(button).cursor")!='none'
    canvas.hover()
    cursor(page,True)
    for key in ('Space','F8','F6'):
        page.keyboard.press(key)
        cursor(page,False)
        page.keyboard.press(key)
        cursor(page,True)
    page.keyboard.press('r')
    cursor(page,False)
    page.keyboard.press('Escape')
    cursor(page,True)
    page.keyboard.press('Escape')
    cursor(page,False)
    # LS 202 cambia la velocidad en la bajada de 86 ciclos (258 pasos).
    # Durante la marcha no se guarda.
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    for _ in range(100):
        page.wait_for_timeout(250)
        page.click('#save')
        if page.evaluate("localStorage.getItem('isla.coast.save')!==null"):break
    else:raise AssertionError('No terminó el descenso al muelle')
    assert save(page,33)==(346,133)
    page.close()

    page=intro()
    page.locator('canvas').hover()
    page.keyboard.press('Escape')
    cursor(page,True)
    cursor(page,False,timeout=20000)
    print('OK cursor del título al interrumpir, saltar y terminar el tema 104')
    page.close()

    page=intro()
    page.keyboard.press('v')
    page.wait_for_timeout(350)
    start=save(page,38)
    page.locator('canvas').click(position={'x':175*3+1,'y':106*3+1})
    page.wait_for_timeout(3500)
    moved=save(page,38)
    assert moved==(175,106) and moved!=start,(start,moved)
    # En el juego interactivo no hay margen superior. Este clic cae fuera del camino.
    page.locator('canvas').click(position={'x':271*3+1,'y':81*3+1})
    page.wait_for_timeout(3500)
    slope=save(page,38)
    assert slope==(272,87),slope
    print('OK clic en la pendiente del mirador',slope)
    # Repetir la orden antes de que transcurran los tres pasos de un ciclo.
    box=page.locator('canvas').bounding_box()
    for _ in range(100):
        page.mouse.click(box['x']+175*3+1,box['y']+106*3+1)
        page.wait_for_timeout(35)
    assert save(page,38)==(175,106)
    print('OK marcha con clics repetidos')
    def speed():
        return page.evaluate('Module._text_speed(0)')
    assert speed()==6
    for key, levels in [('NumpadAdd', [7,8,9,9]), ('-', [8,7,6,5,4,3,2,1,0,0]), ('Shift+Equal', [1])]:
        for level in levels:
            page.keyboard.press(key)
            assert speed()==level,(key,speed(),level)
    page.keyboard.press('r')
    assert speed()==1
    print('OK diez velocidades de lectura y límites del teclado')
    page.close()
    page=intro()
    check_greeting(page)
    assert not errors,errors
    browser.close()
    print('OK Esc → primera parte → Esc → muelle y V → exploración del mirador')
