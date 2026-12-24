"""Sala 31. Repelente en la celda vecina, persistencia e intercambio con Otis."""
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels

root=Path(__file__).resolve().parents[1]

assets=root/'assets'
lines=json.loads((root/'game/dialogues/carcel.json').read_bytes())

glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')
spray=json.loads((root/'game/dialogues/despacho.json').read_bytes())['items'][3]
reply='Ya no necesito eso.'

def label(text):
    width=0
    ink=[]
    for char in text:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((width+g['x']+i,g['y']+j))
        width+=g['w']
    return width,ink

def matches(image,pattern,x,y,color):
    _,ink=pattern
    return all(image.getpixel((x+i,y+j))==color for i,j in ink)

# OC 415 se proyecta en (180,121). El inventario conserva la fuente 1.
response=speech_pixels(reply,180,41)
repellent=label(spray)
cake=label(lines['cake'][0])
cyan=(87,255,255)
yellow=(255,255,87)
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

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()


    def select():
        until=monotonic()+8
        while not matches(frame(),repellent,157,180,cyan):
            assert monotonic()<until,(spray,errors)
            page.wait_for_timeout(150)
        click(170,183)
        page.wait_for_timeout(160)
        assert matches(frame(),repellent,157,180,yellow),errors

    def apply_again():
        select()
        click(154,109)
        # Buscar el mensaje completo en la franja sobre el protagonista.
        until=monotonic()+5
        while monotonic()<until:
            image=frame()
            if all(image.getpixel(p)==(255,255,255) for p in response):
                page.keyboard.press('Escape')
                page.wait_for_timeout(350)
                return
            page.wait_for_timeout(100)
        raise AssertionError((reply,errors))

    def checkpoint(exchanged):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+10
        while monotonic()<until:
            page.wait_for_timeout(250)
            record=save()
            if record:break
        else:raise AssertionError(errors)
        assert record[2]=='31' and record[116:119]==[str(exchanged),'0','0'],record
        return record

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Menta entregada, Otis conocido, despacho saqueado y repelente en la bolsa.
    state[2:5]=['31','90','128']
    state[7]=state[119]=state[121]=state[122]='1'
    state[109:113]=['1']*4
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(1200)
    checkpoint(0)
    click(87,192)
    page.wait_for_timeout(200)
    select()
    # La celda 415 ocupa x=136..183. La cerradura 417 empieza en x=176.
    click(154,109)
    page.wait_for_timeout(1900)
    page.keyboard.press('Escape')
    page.wait_for_timeout(400)
    apply_again()
    before=checkpoint(0)
    assert before[3:5]==["180","121"] and "SPRAY" in before,before
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(1200)
    restored=checkpoint(0)
    assert restored[3:5]==before[3:5] and "SPRAY" in restored,restored
    click(87,192)
    page.wait_for_timeout(200)
    apply_again()

    select()
    click(55,94)
    page.wait_for_timeout(1800)
    page.keyboard.press('Escape')
    checkpoint(1)
    assert matches(frame(),cake,157,180,cyan),errors
    assert not errors,errors
    print('Respuesta tras recargar',reply,'Intercambio',lines['cake'][0])
    browser.close()
