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
            # Los campos numerados desde el final pertenecen al bloque común.
            # El tráfico de la sala 34 tampoco se traslada al cargar el tesoro.
            if 'TRAFFIC' in data:data=data[:data.index('TRAFFIC')]
            if data[2]==str(room) and condition(data):
                print(room,data[3:5],data[9],flush=True)
                return data
        raise AssertionError((data,errors))
    snap('shop-street')
    press('o');click(188,111)
    wait(34,lambda d:d[-48]=='1')
    click(188,111)
    wait(30)
    snap('shop-entry')
    press('p');click(143,60)
    wait(30,lambda d:d[-47]=='1')
    snap('shop-shovel')
    press('t');click(290,110)
    page.wait_for_timeout(7400)
    snap('shop-menu')
    press('1');press('Escape')
    press('2');press('Escape')
    snap('shop-price')
    press('1');press('Escape')
    state=wait(30,lambda d:d[9]=='303' and d[-46]=='1')
    snap('shop-paid')
    click(75,109)
    state=wait(34)
    load(64,392,108)
    click(270,175);click(216,110)
    page.wait_for_timeout(3500)
    snap('dig-start')
    page.wait_for_timeout(9600)
    snap('dig-hole')
    for n in range(65):
        click(150,145)
        page.wait_for_timeout(290)
        if n in (10,27,42):snap('dig-'+str(n))
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')").split()
        if record[-41]=='1':break
    assert record[-13]=='2',record
    assert record[-41]=='1' and record[9]=='303',record
    snap('dig-finished')
    click(270,193)
    page.wait_for_timeout(360)
    snap('dig-shirt')
    assert not errors,errors
    browser.close()
