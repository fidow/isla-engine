"""Sala 30. Recoger primero la espada y luego la pala, y recuperar ese orden al cargar."""
from color_vga import vga_bytes
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas,snapshot
from tipografia import speech_pattern

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0030.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
items=['100 doblones','cacho de carne','cacerola','pescado','mapa','pétalo','espada','pala']

def letters(text):
    points=set()
    x=0
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    points.add((x+g['x']+i,g['y']+j))
        x+=g['w']
    return points

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(200)

    def saved():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()

    def listing(offset):
        # Los botones HTML pueden dejar el cursor sobre la última fila.
        canvas.hover(position={'x':40,'y':40})
        expected=list(map(letters,items[offset:offset+6]))
        deadline=monotonic()+9
        while monotonic()<deadline:
            im=snapshot(canvas)
            pixels=im.load()
            actual=[{(x,y) for y in range(8) for x in range(144)
                     if pixels[176+x,152+8*i+y]==palette[5]} for i in range(6)]
            if actual==expected:return
        raise AssertionError((offset,list(map(len,expected)),list(map(len,actual)),errors))

    key('v')
    state=saved()
    assert state[:3]==['ISLA','23','38'] and state.count('-1')==1
    # Guardado de exploración en la tienda con seis objetos y ambos artículos en venta.
    state[2:5]=['30','232','135']
    state[9]='100'
    seller=state.index('-1')+25
    state[seller:seller+3]=['1','1','1']   # Vendedor conocido, oferta y mapa comprado.
    state[seller+10]='1'                   # Pétalo.
    state[-12:-9]=['1','1','1']           # Carne, cacerola y pescado en la bolsa.
    state[-6]='1'                          # El pescado ya ha salido de la cocina.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(500)
    assert saved()[2]=='30'
    key('q')
    listing(0)
    # SC 2 y 3. La cacerola y el dinero se reenvían Usar sin consumir nada.
    reply=json.loads((assets.parent/'game/dialogues/respuestas.json').read_bytes())['other'][0]
    def check_refusal(first,second,position):
        x,y=map(int,position[3:5])
        points=speech_pattern(reply,min(240,max(80,x)),max(1,y-80))
        # Desde el altillo la frase empieza en y=1, justo bajo el aviso
        # de carga. Esperar a que quede libre la franja antes de dar la orden.
        if y<=92:
            deadline=monotonic()+5
            while monotonic()<deadline:
                frame=snapshot(canvas)
                if not all(frame.getpixel((4+i,2+j))==palette[15]
                           for i,j in letters('Partida cargada.')):break
                page.wait_for_timeout(80)
            else:raise AssertionError('El aviso de carga sigue tapando la voz')
        def refusal_visible(frame):
            return all(frame.getpixel(p)==palette[15 if ink==1 else 0] for p,ink in points.items())
        def check_verb(verb):
            frame=snapshot(canvas)
            start=(320-sum(glyphs[ch]['w'] for ch in verb))//2
            expected={(start+x,144+y) for x,y in letters(verb)}
            actual={(x,y) for x in range(320) for y in range(144,152)
                    if frame.getpixel((x,y))==palette[3]}
            assert actual==expected and refusal_visible(frame),(verb,len(actual),len(expected))
        key('u')
        key(first)
        if first=='6':
            key('q')
            key('q')
        key(second)
        # SC 2 solo procesa una inversión por ciclo antes de encadenar SC 3.
        deadline=monotonic()+3
        while not refusal_visible(snapshot(canvas)):
            assert monotonic()<deadline,(first,second,reply)
            page.wait_for_timeout(40)
        click(104,165)
        check_verb('Mirar')
        key('o')
        check_verb('Abrir')
        key('Escape')
        listing(0)
    check_refusal('1','3',state)
    check_refusal('3','1',state)
    key('p')
    click(230,96)
    listing(1)
    key('p')
    click(143,60)
    listing(2)
    key('a')
    listing(2)
    # Cambiar la posición visible antes de cargar, sin sobrescribir el guardado.
    record=saved()
    assert record[2]=='30' and '@MELEELIST' in record
    key('q')
    key('q')
    listing(0)
    page.click('#load')
    listing(2)
    key('q')
    listing(1)
    key('a')
    listing(2)
    check_refusal('6','1',record)  # Pala y doblones en filas de páginas distintas.
    assert not errors,errors
    browser.close()
    print('OK tienda, espada antes que pala, desplazamiento al final y orden guardado')
