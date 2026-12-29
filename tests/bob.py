"""Amenaza a Bob, protesta, reducción y retirada en la pantalla del acantilado."""
from color_vga import vga_image
import json
from pathlib import Path
from tipografia import speech_pattern
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
# Bajo la imagen 746 y a la izquierda de la 747 se ve el suelo de la sala.
feet = (148, 88, 164, 99)
with Image.open(root/'assets/backgrounds/0070.png') as raw:
    ground = vga_image(raw.convert('RGB')).crop(feet).tobytes()

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width':1000, 'height':800}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    canvas = page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)

    def tap(x, y):
        box = canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320, 'y':y*box['height']/200})
        page.wait_for_timeout(260)

    def snap(name):
        path = root/'build'/f'debug-bob-{name}.png'
        canvas.screenshot(path=path)
        with Image.open(path) as raw:
            return raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)

    key('F8')
    tap(132, 162)
    key('6')
    key('Escape')
    greeting = snap('saludo')
    assert greeting.crop(feet).tobytes() != ground
    key('2')
    tap(70, 90)
    page.wait_for_timeout(450)
    raised = snap('botella')
    hero = (99, 50, 129, 97)
    assert raised.crop(hero).tobytes() != greeting.crop(hero).tobytes()
    key('Escape')
    menu = snap('opciones')
    key('2')
    # Dejar que SC 14 entregue el verbo de la protesta tras leer la frase.
    page.wait_for_timeout(3100)
    bob_ink = (85,255,255)  # EN y LS 201, color de diálogo 11.
    lines = json.loads((root/'game/dialogues/playa.json').read_bytes())
    # El sorteo de LS 204 permite cuatro intervenciones. Ancla del actor 6 en (158,99).
    answers = [speech_pattern(line, 158, 19)
               for offset in ('041E', '0453', '049D', '04C1')
               for line in lines['returnGhost'+offset]]
    for _ in range(12):
        answer = snap('protesta')
        if any(shape and all(answer.getpixel(p) == (bob_ink if k==1 else (0,0,0))
                             for p, k in shape.items()) for shape in answers):
            break
        page.wait_for_timeout(160)
    else:
        raise AssertionError('No apareció la protesta de Bob')
    assert answer.crop(feet).tobytes() != ground
    assert answer.crop((0,145,320,161)).tobytes() != menu.crop((0,145,320,161)).tobytes()
    key('Escape')
    for number in '11111':
        key(number)
        key('Escape')
    page.wait_for_timeout(2450)
    before = snap('rociado')
    assert before.crop(feet).tobytes() != ground
    page.wait_for_timeout(4100)
    gone = snap('retirada')
    assert gone.crop(feet).tobytes() == ground
    page.wait_for_timeout(1750)
    key('Escape')
    page.wait_for_timeout(4300)
    key('Escape')
    crew = snap('rescate')
    assert crew.crop(feet).tobytes() == ground
    assert (0,170,0) in crew.crop((0,145,320,153)).getdata()
    assert not errors, errors
    browser.close()
    print('OK botella, protesta, retirada de Bob y menú de rescate')
