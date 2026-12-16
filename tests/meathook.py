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
    page.keyboard.press('Escape')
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
    # Partida preparada con las tres pruebas, con nota.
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
    load(29,122,106)
    snap('fortune-front')
    press('p')
    click(244,111)
    page.wait_for_timeout(3900)
    snap('fortune-chicken')
    press('Escape')
    state=save(29).split()
    assert state[-139]=='1'
    click(290,116)
    page.wait_for_timeout(2600)
    press('Escape')
    snap('fortune-menu')
    press('2')
    press('Escape')
    press('2')
    press('Escape')
    press('1')
    page.wait_for_timeout(500)
    snap('fortune-vision')
    press('Escape')
    state=save(29).split()
    assert state[-130]=='2',state
    state[-137]='0'
    load(48,264,129)
    click(17,192)
    click(234,28)
    page.wait_for_timeout(1550)
    snap('hook-pole')
    page.wait_for_timeout(1300)
    snap('hook-slide')
    page.wait_for_timeout(1900)
    snap('hook-far')
    state=save(48).split()
    assert state[-129]=='1',state
    click(155,62)
    page.wait_for_timeout(2050)
    press('o')
    click(220,32)
    page.wait_for_timeout(1800)
    click(238,46)
    page.wait_for_timeout(3000)
    press('Escape')
    snap('hook-menu')
    press('1')
    press('Escape')
    snap('hook-plan')
    press('3')
    for _ in range(24):press('Escape',300)
    snap('hook-door')
    state=save(37).split()
    assert state[-126]=='1' and state[-117]=='0'
    press('o')
    click(215,80)
    page.wait_for_timeout(3600)
    snap('hook-close')
    page.wait_for_timeout(4100)
    snap('hook-bird')
    state=save(37).split()
    assert state[-117]=='1'
    page.click('#load')
    page.wait_for_timeout(450)
    press('u')
    click(215,80)
    page.wait_for_timeout(650)
    snap('hook-join')
    press('Escape')
    page.wait_for_timeout(1300)
    state=save(48).split()
    assert state[-118]=='1' and not errors,(state,errors)
    browser.close()
