"""Visita al camarote, llave y sala de las ratas."""
from color_vga import vga_image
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
    def jump(n):
        key('F8')
        tap(291,32)
        snap('lava-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    key('F8')
    tap(192,162)
    snap('iman-menu',menu=True)
    key('1')
    key('o')
    tap(70,80)
    tap(70,80)
    page.wait_for_timeout(600)
    cabin=snap('iman-camarote',debug=True)
    assert len(set(cabin.crop((265,49,295,119)).getdata()))>1
    key('p')
    tap(149,63)
    page.wait_for_timeout(1200)
    snap('iman-alarma',debug=True)
    key('Escape')
    page.wait_for_timeout(1400)
    key('Escape')
    page.wait_for_timeout(1100)
    key('u')
    tap(166,165)
    tap(149,63)
    # Tras los 63 pasos de LS 202 se restablece la interfaz. Comparar todo
    # el OI 759 distingue la pared repintada de la mera retirada del actor.
    for _ in range(15):
        picked=snap('iman-llave',debug=True)
        if len(set(picked.crop((157,180,291,189)).getdata()))>1:break
    assert len(set(picked.crop((157,180,291,189)).getdata()))>1
    rect=(144,56,160,72)
    with Image.open(root/'assets/objects/0072-0759.png') as image:
        wall=vga_image(image.convert('RGB')).tobytes()
    assert crop(cabin,rect)!=wall and crop(picked,rect)==wall
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('iman-carga',debug=True)
    assert crop(loaded,rect)==wall
    tap(280,80)
    page.wait_for_timeout(1000)
    assert crop(snap('iman-cubierta',debug=True),rect)!=wall
    tap(70,80)
    page.wait_for_timeout(900)
    assert crop(snap('iman-regreso',debug=True),rect)==wall
    key('F8')
    tap(192,162)
    key('4')
    key('u')
    tap(166,182)
    tap(194,99)
    page.wait_for_timeout(800)
    snap('iman-escotilla',debug=True)
    tap(159,99)
    page.wait_for_timeout(850)
    cellar=snap('iman-rata',debug=True)
    key('u')
    tap(166,174)
    tap(114,131)
    page.wait_for_timeout(6500)
    fed=snap('iman-plato',debug=True)
    assert crop(cellar,(153,102,192,132))!=crop(fed,(153,102,192,132))
    key('p')
    tap(270,114)
    page.wait_for_timeout(1500)
    key('Escape')
    grease=snap('iman-manteca',debug=True)
    assert len(set(grease.crop((157,189,291,198)).getdata()))>1
    def cross(x,y,ms=1750):
        tap(x,y)
        page.wait_for_timeout(ms)
    cross(54,80,2050)
    cross(10,65)
    cross(35,60,2200)
    key('o')
    cross(270,86,900)
    # OC 803. La hoja se retira al paso 186. Los verbos vuelven al acabar la ronda.
    with Image.open(root/'assets/objects/0077-0802.png') as image:
        ajar=vga_image(image.convert('RGB')).getpixel((28,26))
    with Image.open(root/'assets/backgrounds/0077.png') as image:
        closed=vga_image(image.convert('RGB')).getpixel((444,90))
    assert ajar!=closed
    saw_ajar=saw_closed=False
    for _ in range(40):
        frame=snap('iman-ronda',debug=True)
        actions=len(set(frame.crop((0,153,146,189)).getdata()))>1
        pixel=frame.getpixel((284,90))
        if not actions and pixel==ajar:
            saw_ajar=True
        if saw_ajar and not actions and pixel==closed:
            saw_closed=True
        if saw_closed and actions and pixel==closed:
            break
    else:raise AssertionError(('ronda del marinero',saw_ajar,saw_closed,actions,pixel))
    key('u')
    tap(166,193)
    cross(270,86,650)
    key('Escape')
    key('o')
    cross(270,86,500)
    cross(270,86,650)
    guard=snap('iman-guardia',debug=True)
    key('p')
    cross(120,72,1250)
    key('Escape')
    tools=snap('iman-herramientas',debug=True)
    # El fondo incluye las herramientas. La capa 749 muestra el soporte vacío.
    def blue(frame):
        return sum(b>100 for r,g,b in frame.crop((104,56,144,104)).getdata())
    assert blue(guard)>blue(tools)
    assert len(set(tools.crop((157,153,291,162)).getdata()))>1
    cross(230,81,1200)
    cross(200,124,1200)
    cross(270,72,1800)
    key('u')
    tap(166,157)
    cross(312,88,2100)
    key('Escape')
    # OC 781 espera la pieza AD 53 tras los golpes y la apertura.
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso'",timeout=9000)
    page.wait_for_function("document.querySelector('#audio').textContent==='Sin música en esta escena'",timeout=4500)
    snap('iman-cajon',debug=True)
    key('l')
    cross(233,88,700)
    key('Escape')
    rootItem=snap('iman-raiz',debug=True)
    assert len(set(rootItem.crop((157,162,291,171)).getdata()))>1
    assert not errors,errors
    browser.close()
    print('OK camarote, alarma, llave, guardado, escotilla, rata, manteca, herramientas y raiz')
