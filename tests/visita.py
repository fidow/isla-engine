"""Visita del tendero. Reconoce las salas 61 y 44 antes de salir con Escape."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'

def background(room,offset=0):
    colors=json.loads((assets/f'palettes/{room:04}.json').read_bytes())
    palette=[tuple(vga_bytes(c)) for c in colors]
    with Image.open(assets/f'backgrounds/{room:04}.png') as art:
        return {(x,y):palette[art.getpixel((x+offset,y))]
                for y in range(20,144,4) for x in range(0,320,4)}

outside=background(61,144)
inside=background(44)
# Descartar los píxeles compartidos entre ambos fondos, como el negro.
points=[p for p in outside if outside[p]!=inside[p]]
assert len(points)>500

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def wait(room,condition):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(120)
            data=save()
            if data and data[2]==str(room) and condition(data):return data
        raise AssertionError((room,data,errors))

    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(280)

    page.wait_for_timeout(500)
    press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Ya conoce la primera prueba y puede preguntar por la maestra.
    state[2:5]=['30','232','135']
    state[7]=state[196]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    wait(30,lambda s:s[64]=='0')
    press('t')
    click(290,110)
    page.wait_for_timeout(550)
    press('Escape')
    press('1')
    press('Escape')
    away=wait(30,lambda s:s[64]=='1')

    def scene(room,expected,timeout):
        until=monotonic()+timeout
        best=0
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                image=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            matched=sum(image.getpixel(p)==expected[p] for p in points)
            best=max(best,matched)
            if matched>.80*len(points):
                print('Sala',room,'píxeles coincidentes',matched,'de',len(points),flush=True)
                return
            page.wait_for_timeout(90)
        raise AssertionError((room,best,len(points),errors))

    # Mantener el estado real de la tienda y adelantar solo el recorrido.
    assert away[-4:-2]==['@TRAIL','34'] and '@VISIT' not in away,away
    away[2:5]=['61','78','129']
    away[-3:]=['61','0','0']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(away)+'\n')
    page.click('#load')
    scene(61,outside,4)
    scene(44,inside,12)
    # La primera visita queda registrada al terminar los dos saludos.
    for _ in range(3):
        page.wait_for_timeout(350)
        click(260,30)
    press('Escape')
    scene(61,background(61,128),12)
    restored=wait(61,lambda s:s[-1]=='@VISIT')
    assert '@TRAIL' not in restored and not errors,(restored,errors)
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    scene(61,background(61,max(0,min(144,int(restored[3])-160))),5)
    loaded=wait(61,lambda s:s[-1]=='@VISIT')
    assert loaded[3:5]==restored[3:5] and not errors,(loaded,errors)
    browser.close()
