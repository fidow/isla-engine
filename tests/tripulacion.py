from pathlib import Path
import io
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        print(record)
        return record
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(150 if room==85 else 2400)
        save(room)
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[-103]='2'
    assert state[1]=='23'
    # Partida preparada con las tres pruebas, sin nota.
    state[-44:-42]=['1','1']
    state[-47:-45]=['1','1']
    state[-41]='1'
    state[-10]='3'
    state[-6]='1'
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-65:-60]=['65535','65535','0','4','0']
    state[-83]=state[-80]='1'
    state[-15:-12]=['2','2','2']
    state[8]='1'
    state[-104]='1'
    for direct in (True,False):
        load(61,370,75)
        if direct:
            click(87,192)
            press('g')
            click(167,165)
        click(240,67)
        page.wait_for_timeout(3500)
        if not direct:
            press('Escape')
            snap('crew-options')
            press('3')
            press('Enter')
            press('Enter')
        snap('crew-note' if direct else 'crew-story')
        # La primera omisión salta la noticia. SC 136 concede el reclutamiento
        # al terminar de cruzar la puerta.
        press('Escape')
        press('Escape')
        page.wait_for_timeout(1900)
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        result=save(61).split()
        assert result[-106:-103]==['1','0','1'],result
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(2600)
    snap('crew-absent')
    click(15,118)
    page.wait_for_timeout(2700)
    click(20,118)
    page.wait_for_timeout(2400)
    click(9,119)
    page.wait_for_timeout(4100)
    snap('crew-title')
    page.wait_for_timeout(2600)
    snap('crew-river')
    press('Enter')
    page.wait_for_timeout(2500)
    snap('crew-cabin')
    for _ in range(3):press('Enter',700)
    snap('crew-disguise')
    page.wait_for_timeout(8400)
    snap('crew-captain')
    press('Escape')
    page.wait_for_timeout(250)
    result=save(85).split()
    assert result[-106:-103]==['1','1','1'] and not errors,result
    browser.close()
