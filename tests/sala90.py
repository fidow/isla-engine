"""Comprueba la sala 90 en el paquete web de Isla servido en el puerto 8138."""
from io import BytesIO
import json
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
palette = bytes.fromhex(''.join(json.loads((root/'assets/palettes/0090.json').read_bytes())))
objects = json.loads((root/'game/rooms/0090.json').read_bytes())['objects']


def candidates(top, mode4=False):
    colors = bytearray(palette)
    if mode4:
        colors[3:6] = palette[9:12]
        colors[24:27] = palette[15:18]
    for obj in objects:
        if (obj['id'] >= 985) != top:
            continue
        band = Image.new('P', (64, 32 if top else 24), 1)
        band.putpalette(colors)
        with Image.open(root/f"assets/objects/0090-{obj['id']:04}.png") as sprite:
            band.paste(sprite, (obj['x']-136, obj['y']-(56 if top else 88)))
        yield band.convert('RGB').tobytes()


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 950, 'height': 850}, has_touch=True)
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#historical:enabled', timeout=60000)
    page.add_style_tag(content='canvas {width:640px!important;height:400px!important}')
    page.keyboard.press('v')
    page.wait_for_timeout(500)

    def capture():
        page.wait_for_timeout(100)
        with Image.open(BytesIO(page.locator('canvas').screenshot())) as raw:
            return raw.convert('RGB').resize((320, 200), Image.Resampling.NEAREST)

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        page.wait_for_function("localStorage.getItem('isla.coast.save')!==null", timeout=5000)
        return page.evaluate("localStorage.getItem('isla.coast.save')")

    before = save()
    page.keyboard.press('F3')
    page.wait_for_selector('#save:disabled')
    assert page.evaluate('Module._historical_active()') == 1
    page.keyboard.press('Escape')
    page.wait_for_timeout(700)
    greeting = capture()
    assert greeting.getpixel((0, 0)) == (0, 0, 0) and greeting.getbbox()
    page.keyboard.press('Enter')
    page.wait_for_selector('#digits:visible', timeout=4000)
    start = capture()
    assert (0, 171, 171) in start.crop((0, 0, 320, 40)).getdata()
    assert start.crop((136, 56, 200, 88)).tobytes() in candidates(True)
    assert start.crop((136, 88, 200, 112)).tobytes() in candidates(False)
    start.save(root/'build/sala90.png')
    page.keyboard.press('a')
    assert capture().tobytes() == start.tobytes()
    page.keyboard.press('0')
    page.keyboard.press('9')
    assert capture().crop((0, 140, 320, 160)).tobytes() != start.crop((0, 140, 320, 160)).tobytes()
    page.keyboard.press('Backspace')
    assert capture().tobytes() == start.tobytes()
    for digit in '147':
        page.tap(f'#digits [data-key="{ord(digit)}"]')
    page.wait_for_timeout(600)
    assert page.evaluate('Module._historical_active()') == 2
    page.tap('#digits [data-key="48"]')
    page.wait_for_function('!Module._historical_active() && Module._prologue_active()', timeout=4000)
    page.wait_for_timeout(4600)
    assert capture().getbbox()
    page.keyboard.press('Escape')
    page.wait_for_selector('#save:enabled')
    assert save() == before
    page.tap('#historical')
    page.wait_for_selector('#historicalKeys:visible')
    page.tap('#historical')
    page.wait_for_selector('#save:enabled')
    assert save() == before
    # La orden de SC 152 conserva el negro inicial aun con el modo 4.
    page.keyboard.press('F8')
    page.wait_for_timeout(200)
    page.keyboard.press('c')
    page.wait_for_timeout(200)
    page.keyboard.press('F8')
    # F8 se procesa en el siguiente ciclo de SDL. F3 entra directamente desde la web.
    page.wait_for_timeout(200)
    page.keyboard.press('F3')
    page.wait_for_selector('#save:disabled')
    page.keyboard.press('Escape')
    page.wait_for_timeout(700)
    assert capture().getpixel((0, 0)) == (0, 0, 0)
    page.keyboard.press('Enter')
    page.wait_for_selector('#digits:visible', timeout=4000)
    changed = capture()
    assert changed.getpixel((0, 0)) == tuple(palette[9:12])
    assert changed.crop((136, 56, 200, 88)).tobytes() in candidates(True, True)
    assert changed.crop((136, 88, 200, 112)).tobytes() in candidates(False, True)
    page.keyboard.press('Escape')
    page.wait_for_selector('#save:enabled')
    page.keyboard.press('F8')
    page.wait_for_timeout(200)
    canvas = page.locator('canvas')
    box = canvas.bounding_box()
    canvas.tap(position={'x': box['width']*42/320, 'y': box['height']*12/200})
    page.keyboard.press('F8')
    # F8 se procesa en el siguiente ciclo de SDL. F3 entra directamente desde la web.
    page.wait_for_timeout(200)
    page.keyboard.press('F3')
    page.wait_for_selector('#save:disabled')
    page.keyboard.press('Escape')
    page.wait_for_timeout(700)
    page.keyboard.press('Enter')
    page.wait_for_selector('#digits:visible', timeout=4000)
    assert capture().getpixel((0, 0)) == start.getpixel((0, 0))
    page.keyboard.press('Escape')
    page.wait_for_selector('#save:enabled')
    assert save() == before
    assert not errors, errors
    browser.close()
    print('Sala 90 OK: saludo, mosaicos, teclado, borrado, tacto, presentación y partida.')
