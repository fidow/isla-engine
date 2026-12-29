"""Comprueba la entrega del folleto, el cruce entre mitades y el acantilado."""
from pathlib import Path
from time import monotonic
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
            assert any(frame.getpixel((271,y))==(16,24,48) for y in (3,192))==debug, name
            return frame
    def wait_scene(name, ready):
        deadline=monotonic()+35
        while monotonic()<deadline:
            image=snap(name,debug=True)
            if ready(image):return image
        raise AssertionError(name)
    def jump(n):
        key('F8')
        tap(291,32)
        snap('lava-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    jump(1)
    snap('lava-folleto',debug=True)
    key('g')
    tap(166,165)
    tap(78,116)
    for i in range(6):
        if i==4:page.wait_for_timeout(450)
        tap(158,90)
    # La marcha y la recogida de la cabeza siguen sus propios ciclos.
    # El fondo del primer plano ocupa también el área de los verbos.
    for _ in range(10):
        handoff=snap('navegante-entrega',debug=True)
        if len(set(handoff.crop((0,153,146,189)).getdata()))>10:break
        tap(158,90)
    else:raise AssertionError('No se abrió el primer plano del navegante')
    key('Escape')
    for _ in range(8):
        advice=snap('navegante-consejo',debug=True)
        if len(set(advice.crop((0,153,146,189)).getdata()))==1:break
    else:raise AssertionError('No se volvió al poblado para el consejo')
    assert crop(handoff,(12,115,300,140))!=crop(advice,(12,115,300,140))
    key('Escape')
    for _ in range(20):
        guide=snap('lava-guia',debug=True)
        if len(set(guide.crop((157,189,292,198)).getdata()))>1:break
    else:raise AssertionError('La cabeza no llegó al inventario')
    key('l')
    tap(166,193)
    portrait=snap('navegante-mirar',debug=True)
    assert crop(portrait,(30,40,295,140))!=crop(guide,(30,40,295,140))
    assert crop(handoff,(12,115,300,140))==crop(portrait,(12,115,300,140))
    for i in range(12):
        eyes=snap('navegante-mirada',debug=True)
        if crop(eyes,(0,20,320,144))!=crop(portrait,(0,20,320,144)):break
    else:raise AssertionError('La mirada no se mueve')
    tap(158,90)
    returned=snap('navegante-volver',debug=True)
    assert crop(returned,(0,153,146,189))==crop(guide,(0,153,146,189))
    jump(3)
    tap(304,85)
    for i in range(15):
        entrance=snap('lava-entrada',debug=True)
        if len(set(entrance.crop((0,153,146,189)).getdata()))==1:break
    else:raise AssertionError('Falta la primera indicación')
    assert entrance.getpixel((271,192))==(16,24,48)
    assert entrance.getpixel((271,3))!=(16,24,48)
    key('Escape')
    ready=snap('navegante-listo',debug=True)
    assert (170,0,0) in set(ready.crop((0,153,146,189)).getdata())
    jump(4)
    left=snap('lava-oeste',debug=True)
    assert (170,0,0) in set(left.crop((0,153,147,189)).getdata())
    assert (170,0,0) in set(left.crop((157,153,320,198)).getdata())
    key('l')
    tap(316,53)
    page.wait_for_timeout(2000)
    inspected=snap('lava-mirar-paso',debug=True)
    assert crop(left,(20,20,110,130))==crop(inspected,(20,20,110,130))
    tap(316,53)
    # La marcha hasta el borde varía con la carga de Chromium.
    # Esperar al cambio de sala y a que la cámara termine de desplazarse.
    region=(20,20,110,130)
    previous=crop(left,region)
    stable=0
    for _ in range(32):
        right=snap('lava-este',debug=True)
        current=crop(right,region)
        stable=stable+1 if current==previous and current!=crop(left,region) else 0
        if stable>=3:break
        previous=current
    else:raise AssertionError('No se completó el cruce al este')
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('lava-carga',debug=True)
    assert crop(right,(120,15,320,140))==crop(loaded,(120,15,320,140))
    # Tras cruzar, la pieza este 12 tiene el corazón 529 y las cabezas 537.
    def inspect_detail(x,y,name):
        key('l')
        tap(x,y)
        for i in range(40):
            image=snap(name,debug=True)
            if len(set(image.crop((0,153,146,189)).getdata()))==1:
                return image
        raise AssertionError(name)
    page.wait_for_timeout(2500)  # El aviso de carga cubre la primera línea de diálogo.
    first=inspect_detail(96,28,'detalle-corazon')
    key('Escape')
    page.click('#save')
    key('r')
    page.click('#load')
    page.wait_for_timeout(2400)
    repeated=inspect_detail(96,28,'detalle-repetido')
    assert crop(first,(40,0,144,14))==crop(repeated,(40,0,144,14))
    key('Escape')
    changed=inspect_detail(164,124,'detalle-cabezas')
    assert crop(changed,(120,65,215,88))!=crop(first,(120,65,215,88))
    key('Escape')
    jump(6)
    cliff=snap('lava-acantilado',debug=True)
    key('t')
    tap(166,193)
    key('Escape')
    choices=snap('collar-saludo',debug=True)
    assert crop(cliff,(0,152,320,200))!=crop(choices,(0,152,320,200))
    # LS 204. La zona de selección ocupa toda la fila, aunque el texto sea corto.
    box=canvas.bounding_box()
    def hover(y):
        canvas.hover(position={'x':310*box['width']/320,'y':y*box['height']/200})
        return snap('collar-fila-'+str(y),debug=True)
    above=hover(159)
    for row in range(4):
        highlighted=hover(165+row*10)
        for i in range(4):
            band=(0,161+i*10,240,min(200,171+i*10))
            assert (crop(above,band)!=crop(highlighted,band))==(row==i),(row,i)
    # El toque no desplaza el puntero del ratón en Chromium.
    hover(159)
    tap(310,158)
    assert crop(above,(0,161,240,200))==crop(snap('collar-fuera',debug=True),(0,161,240,200))
    for y in (172,179,175,196):
        tap(310,y)
        key('Escape')
    page.click('#save')
    key('r')
    page.click('#load')
    page.wait_for_timeout(600)
    key('t')
    tap(166,193)
    key('Escape')
    snap('collar-reanudar',debug=True)
    for answer in '22':
        key(answer)
        key('Escape')
    # Al volver al acantilado LS 200 ya ha guardado la cabeza.
    tap(85,193)
    before=snap('collar-antes',debug=True)
    key('u')
    tap(166,157)
    page.wait_for_timeout(2300)
    key('Escape')
    after=snap('collar-puesto',debug=True)
    assert crop(before,(157,153,305,162))!=crop(after,(157,153,305,162))
    tap(211,77)
    # La pasarela, el abordaje y SC 138 terminan antes de devolver los verbos.
    deck=wait_scene('fantasma-cubierta',lambda im:
        (0,170,0) in im.crop((0,181,125,198)).getdata() and
        crop(cliff,(5,26,85,65))!=crop(im,(5,26,85,65)))
    assert crop(deck,(5,26,118,90))!=crop(cliff,(5,26,118,90))
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('fantasma-carga',debug=True)
    assert crop(deck,(5,26,118,65))==crop(loaded,(5,26,118,65))
    tap(160,63)
    wait_scene('fantasma-desembarco',lambda im:crop(cliff,(5,26,85,65))==crop(im,(5,26,85,65)))
    tap(8,92)
    hall=wait_scene('lava-regreso',lambda im:crop(cliff,(5,26,85,65))!=crop(im,(5,26,85,65)))
    assert crop(cliff,(0,0,320,140))!=crop(hall,(0,0,320,140))
    jump(6)
    tap(211,77)
    # El fondo ya está visible durante «Uhh...». Solo el menú de excusas
    # tiene las cuatro filas de texto y ningún verbo en la zona inferior.
    excuses=wait_scene('fantasma-excusas',lambda im:
        all((0,170,0) in im.crop((0,y,220,y+8)).getdata() for y in range(145,177,8))
        and im.crop((0,181,125,198)).getbbox() is None)
    assert crop(excuses,(0,152,320,200))!=crop(deck,(0,152,320,200))
    key('3')
    key('Escape')
    escaped=wait_scene('fantasma-huida',lambda im:crop(cliff,(5,26,85,65))==crop(im,(5,26,85,65)))
    assert crop(cliff,(5,26,85,65))==crop(escaped,(5,26,85,65))
    assert not errors,errors
    browser.close()
    print('OK folleto, laberinto, cambio de mitad, carga, collar, cubierta y huida')
