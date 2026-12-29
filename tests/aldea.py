"""Prueba la fruta, las respuestas y la fuga del poblado en la compilación web con un perfil desechable."""
from color_vga import vga_bytes
from pathlib import Path
from PIL import Image
from tipografia import speech_pattern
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
    key('F8')
    tap(194,32)
    snap('aldea-menu',menu=True)
    key('3')
    bowl=snap('aldea-fruta',debug=True)
    key('p')
    tap(103,131)
    page.wait_for_timeout(800)
    picked=snap('aldea-recogida',debug=True)
    def crop(im,rect):return im.crop(rect).tobytes()
    assert crop(bowl,(96,128,112,136))!=crop(picked,(96,128,112,136))
    assert crop(bowl,(157,153,227,162))!=crop(picked,(157,153,227,162))
    tap(301,139)
    page.wait_for_timeout(3500)
    snap('aldea-encuentro',debug=True)
    key('Escape')
    options=snap('aldea-respuestas',debug=True)
    assert len(set(options.crop((10,164,309,194)).getdata()))>1
    key('3')
    for _ in range(3):key('Escape')
    # SC 102 vuelve al exterior para la réplica del portavoz. Comprueba los
    # píxeles del texto antes de saltar su retirada y actuar en la choza.
    assets=root/'assets'
    phrase=json.loads((root/'game/dialogues/playa.json').read_bytes())['villageLocked'][0]
    ink=tuple(vga_bytes(json.loads((assets/'palettes/0025.json').read_bytes())[12]))
    # EN de la aldea sustituye la altura del actor por la línea 14.
    points=speech_pattern(phrase,206,14)
    outline=tuple(vga_bytes(json.loads((assets/'palettes/0025.json').read_bytes())[0]))
    for _ in range(24):
        locked=snap('aldea-cerrojo',debug=True)
        if all(locked.getpixel(p)==(ink if v==1 else outline) for p,v in points.items()):break
    else:raise AssertionError('No se vio la réplica del cerrojo')
    key('Escape')
    hut=snap('aldea-choza',debug=True)
    key('p')
    tap(96,128)
    page.wait_for_timeout(2000)
    skull=snap('aldea-calavera',debug=True)
    assert crop(hut,(88,120,104,136))!=crop(skull,(88,120,104,136))
    key('o')
    tap(112,126)
    opened=snap('aldea-agujero',debug=True)
    assert crop(opened,(80,120,128,136))!=crop(skull,(80,120,128,136))
    page.click('#save')
    key('r')
    page.click('#load')
    restored=snap('aldea-restaurada',debug=True)
    assert crop(opened,(80,120,128,136))==crop(restored,(80,120,128,136))
    # El extremo derecho de la herramienta no queda tapado por Guybrush.
    rack=(148,96,168,120)
    key('p')
    tap(130,105)
    page.wait_for_timeout(1300)
    taken=snap('aldea-herramienta',debug=True)
    assert crop(taken,rack)!=crop(restored,rack)
    tap(112,126)
    page.wait_for_timeout(1300)
    prompt=snap('aldea-no-cabe',debug=True)
    assert crop(prompt,rack)==crop(taken,rack)
    tap(20,20)
    # LS 200 retira el objeto del inventario al llegar al soporte.
    # Aún debe verse la choza mientras regresa al agujero.
    from time import monotonic
    until=monotonic()+4
    while monotonic()<until:
        returned=snap('aldea-devolucion',debug=True)
        if crop(returned,rack)==crop(restored,rack):break
    else:raise AssertionError('No se repuso el recoge-plátanos')
    assert crop(returned,(0,40,50,100))==crop(restored,(0,40,50,100))
    page.wait_for_timeout(3200)
    snap('aldea-fuga',debug=True)
    for _ in range(85):
        north=snap('aldea-norte',debug=True)
        if len(set(north.crop((0,160,150,198)).getdata()))>20:break
    else:raise AssertionError('No termina la fuga al norte')
    key('F8')
    tap(194,32)
    key('4')
    key('i')
    key('6')
    key('F8')
    page.wait_for_timeout(1700)
    key('Escape')
    key('1')
    key('Escape')
    offer=snap('aldea-ofrenda',debug=True)
    assert len(set(offer.crop((157,171,275,180)).getdata()))>1
    key('g')
    tap(165,174)
    tap(141,116)
    # LS 205 tarda 30 pasos en pasar el ídolo. Esc durante ese gesto no
    # puede adelantar una réplica que aún no ha comenzado.
    thanks=json.loads((root/'game/dialogues/playa.json').read_bytes())['villageThanks']
    patterns=[speech_pattern(phrase,141,14) for phrase in thanks[:4]]
    for _ in range(24):
        reply=snap('aldea-gracias',debug=True)
        if any(all(reply.getpixel(p)==(ink if v==1 else outline) for p,v in pattern.items())
               for pattern in patterns):break
    else:raise AssertionError('No se vio la aceptación del ídolo')
    key('Escape')
    page.wait_for_timeout(500)
    tap(1,135)
    page.wait_for_timeout(2400)
    door=snap('aldea-puerta',debug=True)
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('aldea-puerta-carga',debug=True)
    # Al volver desde la devolución del ídolo la cámara queda en la franja 18.
    # Hay que pulsar la puerta en coordenadas de pantalla tras cargar.
    left=18*8
    rect=(168-left,88,200-left,120)
    assert crop(door,rect)==crop(loaded,rect)
    tap(181-left,110)
    page.wait_for_timeout(1300)
    unlocked=snap('aldea-interior',debug=True)
    assert crop(unlocked,(0,40,70,111))==crop(hut,(0,40,70,111))
    assert crop(unlocked,(224,80,248,112))!=crop(hut,(224,80,248,112))
    # F8 usa una ranura en memoria, aislada de la partida del navegador.
    def use_door(name):
        key('u')
        tap(230,110)
        page.wait_for_timeout(900)
        return snap(name,debug=True)
    def panel(frame):
        return crop(frame,(224,80,248,112))
    closed=use_door('aldea-puerta-cerrada')
    page.click('#save')
    reopened=use_door('aldea-puerta-reabierta')
    assert panel(reopened)!=panel(closed)
    page.click('#load')
    assert panel(snap('aldea-cierre-cargado',debug=True))==panel(closed)
    tap(230,110)
    page.wait_for_timeout(600)
    assert panel(snap('aldea-paso-bloqueado',debug=True))==panel(closed)
    assert panel(use_door('aldea-abrir-tras-carga'))==panel(reopened)
    assert not errors,errors
    browser.close()
    print('OK plátanos, encuentro, choza, partida y fuga')
