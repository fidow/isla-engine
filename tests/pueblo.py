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
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(2400)
        save(room)
    load(33,715,132)
    click(160,105)
    page.wait_for_timeout(2200)
    snap('bar-left')
    save(28)
    click(313,65)
    page.wait_for_timeout(5500)
    snap('bar-right')
    assert int(save(28).split()[3])>=320
    load(41,51,129)
    page.keyboard.press('p')
    click(80,100)
    page.wait_for_timeout(1600)
    page.keyboard.press('p')
    click(110,115)
    page.wait_for_timeout(1800)
    assert save(41).split()[-12:-9]==['1','1','0']
    click(161,164)
    click(169,94)
    page.wait_for_timeout(1900)
    assert save(41).split()[-12:-9]==['2','1','0']
    page.keyboard.press('o')
    click(211,90)
    page.wait_for_timeout(2600)
    snap('kitchen')
    kitchen=save(41).split()
    assert kitchen[-1]=='GULL' and kitchen[:-1][-6]=='1',kitchen
    load(28,68,125)
    click(50,85)
    page.wait_for_timeout(4300)
    snap('river')
    page.keyboard.press('Enter')
    page.wait_for_timeout(3300)
    snap('ship')
    page.keyboard.press('Escape')
    page.wait_for_timeout(1100)
    save(33)
    load(33,992,114)
    click(310,96)
    page.wait_for_timeout(4200)
    snap('street-right')
    save(35)
    click(10,125)
    page.wait_for_timeout(3900)
    click(10,125)
    page.wait_for_timeout(3500)
    snap('street-left')
    assert int(save(35).split()[3])<=160
    assert not errors,errors
    browser.close()
