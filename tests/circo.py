from pathlib import Path
from PIL import Image
import io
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
        page.wait_for_timeout(2400)
        save(room)
    # La ruta completa para obtener la cacerola se prueba sin inyección en pueblo.cpp.
    state[-11]='1'
    state[26]='1'
    load(52,215,118)
    def press(key,delay=240):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    click(93,60)
    page.wait_for_timeout(3300)
    press('Escape',2700)
    snap('circus-intro')
    press('1')
    press('Escape',900)
    press('Escape')
    snap('circus-deal')
    press('2')
    press('Escape')
    press('1')
    press('Escape')
    press('2')
    press('Escape')
    snap('circus-give')
    press('u')
    click(175,175)
    page.wait_for_timeout(1050)
    snap('circus-pan')
    for i in range(32):
        press('Escape',450)
        if i in (9,17,26):snap('circus-act'+str(i))
    snap('circus-reply')
    press('1')
    for i in range(5):press('Escape',380)
    snap('circus-done')
    data=save(52).split()
    assert data[9]=='478' and data[-11]=='3',data
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(2200)
    assert save(52).split()==data
    state=data.copy()
    load(35,413,131)
    press('t')
    click(164,93)
    page.wait_for_timeout(2300)
    press('Escape')
    snap('seller-first')
    press('4');press('Escape')
    snap('seller-offer')
    press('2');press('Escape')
    assert save(35).split()[9]=='378'
    click(270,155)
    press('Escape')
    snap('treasure-map')
    click(150,90)
    page.wait_for_timeout(900)
    assert save(35).split()[9]=='378'
    assert not errors,errors
    browser.close()
