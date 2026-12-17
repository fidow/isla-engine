"""Desde el avistamiento de tierra hasta el lanzamiento. Solo entradas de la interfaz."""
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width':1000,'height':800})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas = page.locator('canvas')
    key = page.keyboard.press
    wait = page.wait_for_timeout

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        wait(100)

    def walk(x,y):
        key('w');click(x,y);wait(2300)

    key('F8');wait(300);click(100,32);wait(200);key('6');wait(600)
    # La cámara comienza en 192 y sigue al personaje hacia el centro.
    walk(12,120);walk(12,120);walk(158,71);walk(235,78)
    for _ in range(3):click(85,193)
    key('u');click(165,174);click(192,116);wait(4800)
    canvas.screenshot(path=root/'build/canon-fuego.png')
    walk(25,92);wait(2700);walk(205,124)
    key('p');click(216,129);wait(2800)
    key('p');click(102,105);wait(2300);key('Escape');wait(400)
    walk(201,56);walk(271,55)
    # Posiciones de aproximación en cubierta 164, 226 y 301.
    key('u');click(165,193);click(272-4,85);wait(2000)
    key('u');click(165,183);click(303-66,63);wait(2000)
    canvas.screenshot(path=root/'build/canon-preparado.png')
    key('u');click(165,156)
    wait(1100)
    canvas.screenshot(path=root/'build/canon-casco.png')
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso'",timeout=12000)
    wait(300);key('Escape');wait(1000)
    with Image.open(root/'assets/backgrounds/0020.png') as art:
        expected=art.convert('RGB').crop((431,65,485,113)).tobytes()
    for _ in range(16):
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        if frame.crop((247,65,301,113)).tobytes()==expected:break
        wait(250)
    else:raise AssertionError('No aparece la playa tras el título')
    assert not errors,errors
    browser.close()
    print('OK fuego, pólvora, mecha, cacerola y llegada a la playa')
