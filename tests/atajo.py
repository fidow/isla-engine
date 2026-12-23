"""Mapa de Mêlée. El destino 994 solo está disponible tras visitar la sala 61."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
objects=json.loads((root/'game/rooms/0085.json').read_bytes())['objects']
name=next(obj['name'] for obj in objects if obj['id']==994)
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
# El nombre aparece centrado sobre el cursor (94,47), en una sola línea.
x=94-sum(glyphs[c]['w'] for c in name)//2
ink=[]
with Image.open(root/'assets/fonts/1.png') as atlas:
    for char in name:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((x+g['x']+i,47-10+g['y']+j))
        x+=g['w']

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def point(x,y):
        box=canvas.bounding_box()
        return {'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200}

    def destination(visible):
        canvas.hover(position=point(94,47))
        page.wait_for_timeout(250)
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        matched=sum(frame.getpixel(p)==(255,255,255) for p in ink)
        assert (matched==len(ink) if visible else matched<len(ink)//4),(name,matched,len(ink))
        canvas.click(position=point(94,47))

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def settled(room):
        # Los desplazamientos de entrada y salida impiden guardar. No leer
        # la posición anterior mientras se completa la animación.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+15
        while monotonic()<until:
            page.wait_for_timeout(250)
            data=save()
            if data:
                assert data[2]==str(room),(room,data,errors)
                return data
        raise AssertionError((room,errors))

    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(600)
        return settled(room)

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.wait_for_timeout(350)
    state=save()
    assert state[:3]==['ISLA','23','38'] and '@HOUSE' not in state
    state[7]='1'
    # Mismo punto del mapa antes de conocer la casa. El clic no cambia de sala.
    initial=load(85,72,87)
    assert '@HOUSE' not in initial,initial
    destination(False)
    hidden=settled(85)
    assert '@HOUSE' not in hidden,hidden

    load(61,78,129)
    canvas.click(position=point(10,110))  # Camino 719.
    discovered=settled(85)
    assert discovered[3:5]==['72','86'] and discovered[-1]=='@HOUSE',discovered
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(600)
    restored=settled(85)
    assert restored[3:5]==discovered[3:5] and restored[-1]=='@HOUSE',restored
    destination(True)
    returned=settled(61)
    assert '@HOUSE' in returned and not errors,(returned,errors)
    print('Atajo 994 disponible tras recargar',returned[2:5])
    browser.close()
