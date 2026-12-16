from pathlib import Path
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
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    def offer():
        press('t')
        click(290,110)
        page.wait_for_timeout(2400)
        press('1')
        press('Escape')
        return save(30).split()

    # En el primer menú, sin mercancía pendiente, sólo aparece la despedida.
    state[9]='1'
    load(30,232,135)
    before=offer()
    assert before[9]=='1' and before[-102:-100]==['0','0']
    state[-102]='1'
    state[9]='0'
    load(30,232,135)
    poor=offer()
    assert poor[9]=='0' and poor[-102:-100]==['1','0']
    state[9]='1'
    load(30,232,135)
    paid=offer()
    assert paid[9]=='0' and paid[-102:-100]==['1','1']
    state=paid.copy()
    state[9]='2'
    load(30,232,135)
    again=offer()
    assert again[9]=='2' and again[-102:-100]==['1','1']
    assert not errors,errors
    browser.close()
