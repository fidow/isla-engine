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
    # La ruta completa hasta la tienda se prueba en pueblo.cpp.
    state[9]='378'
    load(34,750,128)
    def press(key,delay=330):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    def wait(room,condition=lambda data:True):
        for i in range(50):
            page.wait_for_timeout(300)
            page.click('#save')
            data=page.evaluate("localStorage.getItem('isla.coast.save')").split()
            if data[2]==str(room) and condition(data):
                print(room,data[3:5],data[9],flush=True)
                return data
        raise AssertionError((data,errors))
    click(124,85)
    page.wait_for_timeout(2400)
    snap('alley-entry')
    press('Escape')
    snap('alley-reply')
    click(90,196)
    page.wait_for_timeout(500)
    press('Escape')
    snap('alley-name')
    press('2')
    press('Escape')
    first=wait(32)
    assert 'ALLEY' in first
    snap('alley-free')
    press('r')
    page.click('#load')
    page.wait_for_timeout(700)
    click(20,99)
    second=wait(34)
    assert 'ALLEY' in second
    click(604-max(0,min(480,int(second[3])-160)),85)
    third=wait(32)
    assert 'ALLEY' in third and int(third[3])<60
    snap('alley-revisit')
    assert not errors,errors
    browser.close()
    print('OK callejón, conversación, guardado y segunda visita')
