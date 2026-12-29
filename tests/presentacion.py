"""Comprobar el salto de la presentación y la exploración opcional del mirador."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_lines, speech_pattern
from avisos import frame as capture, notice, restoration

root=Path(__file__).resolve().parents[1]
palette=json.loads((root/'assets/palettes/0096.json').read_bytes())
with Image.open(root/'assets/backgrounds/0096.png') as source:
    source.putpalette(vga_bytes(''.join(palette)))
    title=source.convert('RGB')
def check_greeting(page):
    """Compara la tinta del texto en el lienzo con la fuente editable."""
    speech = json.loads((root/'game/dialogues/mirador.json').read_bytes())
    colors = json.loads((root/'assets/palettes/0038.json').read_bytes())
    canvas = page.locator('canvas')
    # Filas partidas por A422 en la fuente 2, verificadas con el guion.
    breaks = {2: 2, 4: 2, 13: 2, 14: 3, 22: 3}
    number = 0
    for i, pages in enumerate(speech):
        hero = i in (0, 2, 4, 7, 9, 11)
        center = (154 if i < 9 else 240) if hero else 107
        color = tuple(vga_bytes(colors[15 if hero else 7]))
        for text in pages:
            number += 1
            rows = list(speech_lines(text, 2*min(center,318-center)))
            assert len(rows) == breaks.get(number, 1), (number, rows)
            # SetScreen(0,144) y Var de altura -80, incluso durante la presentación.
            pixels = speech_pattern(text, center, 26)
            assert pixels
            # El clic y la tecla Intro no acortan el saludo de LS 203.
            deadline = monotonic() + (14 if number == 1 else 10)
            while monotonic() < deadline:
                with Image.open(BytesIO(canvas.screenshot())) as raw:
                    frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
                image = frame.load()
                if all(image[p] == (color if ink == 1 else (0,0,0)) for p, ink in pixels.items()):
                    break
            else:
                frame.save(root/'build'/f'mirador-{number}-error.png')
                raise AssertionError((number, rows))
            if number % 2:
                page.keyboard.press('Enter')
            else:
                canvas.click(button='left' if number % 4 else 'right')
    assert number == 25
    print('OK 25 páginas del saludo, cinco con varias filas y siete saltos de línea en el lienzo')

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
    canvas=page.locator('canvas')
    page.keyboard.press('Space')
    page.wait_for_timeout(2500)  # retirar el aviso independiente de guardado
    frozen=capture(canvas)
    for key, levels in [('NumpadAdd', [7,8,9,9]), ('-', [8,7,6,5,4,3,2,1,0,0])]:
        for level in levels:
            page.keyboard.press(key)
            assert speed()==level,(key,speed(),level)
            notice(canvas,level)
    # El segundo plazo comienza con la última tecla, incluso si ya había un aviso.
    page.wait_for_timeout(680)
    start=monotonic()
    page.keyboard.press('Shift+Equal')
    notice(canvas,1)
    page.wait_for_timeout(max(0,1230-1000*(monotonic()-start)))
    notice(canvas,1,timeout=.15)
    restoration(canvas,frozen)
    elapsed=monotonic()-start
    assert 1.23<=elapsed<=2.15,elapsed
    # Espacio se reenvía al juego, quitando la pausa. El clic de marcha
    # durante el indicador no lo interrumpe y llega al cerrar.
    page.keyboard.press('-')
    prior=notice(canvas,0)
    page.keyboard.press('Space')
    # Espacio se procesa en el ciclo de SDL. Esperar al primer fotograma
    # sin el borde antes de enviar el siguiente ajuste desde la página.
    deadline=monotonic()+1
    border=(0,80,320,81)
    while capture(canvas).crop(border).tobytes()==prior.crop(border).tobytes():
        assert monotonic()<deadline,'Espacio no retiró el aviso de velocidad'
    page.keyboard.press('NumpadAdd')
    notice(canvas,1)
    canvas.click(position={'x':271*3+1,'y':81*3+1})
    page.wait_for_timeout(320)
    notice(canvas,1)
    page.wait_for_timeout(4200)
    assert save(page,38)==(272,87)
    page.keyboard.press('r')
    assert speed()==1
    print('OK diez barras VGA, reinicio del plazo, clic y restauración en',round(elapsed,3),'s')
    page.close()
    page=intro()
    check_greeting(page)
    assert not errors,errors
    browser.close()
    print('OK Esc → primera parte → Esc → muelle y V → exploración del mirador')
