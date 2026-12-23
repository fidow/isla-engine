from pathlib import Path
import sys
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
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    # Partida previa al intercambio, con la menta y los objetos del despacho.
    assert state[1]=='23' and len(state)==211
    state[-102]=state[-101]=state[-92]=state[-90]=state[-89]='1'
    load(31,90,128)
    snap('jail-entry')
    click(87,192)
    click(170,192)
    click(55,94)
    page.wait_for_timeout(800)
    snap('jail-mint')
    press('Escape')
    snap('jail-menu')
    press('3')
    press('Escape')
    press('Escape')
    check=save(31).split()
    assert check[111]=='1' and check[114]=='1' and '@TORCHES' in check,check
    click(170,183)
    click(55,94)
    page.wait_for_timeout(600)
    snap('jail-spray')
    press('Escape')
    state=save(31).split()
    assert state[116:119]==['1','0','0'],state
    snap('jail-cake')
    press('o')
    click(170,183)
    page.wait_for_timeout(450)
    snap('jail-file')
    press('Escape')
    state=save(31).split()
    assert state[116:119]==['1','1','0'],state
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(600)
    # La luz de las antorchas continúa tras la carga. Su estado solo pertenece a sala 31.
    reloaded=save(31).split()
    assert reloaded[:211]==state[:211] and '@TORCHES' in reloaded
    state=state[:211]
    load(53,318,135)
    click(130,65)
    page.wait_for_timeout(6400)
    snap('idol-pan')
    if '--completa' in sys.argv:
        page.wait_for_timeout(3800)
        snap('idol-shred')
        page.wait_for_timeout(36000)
        # La primera elección solo aparece tras la llegada del sheriff.
        for _ in range(70):
            click(60,40)
            page.wait_for_timeout(210)
    else:
        press('Escape',40)
        snap('idol-window')
        press('Escape')
        snap('idol-land')
        press('Escape')
    snap('idol-exit')
    press('3')
    press('Escape')
    press('Escape')
    press('Escape')
    after=save(53).split()
    assert after[108]=='2' and after[116:119]==['1','0','1'] and after[122]=='0',after
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(600)
    assert save(53).split()==after
    click(87,192)
    page.wait_for_timeout(450)
    snap('idol-inventory')
    assert not errors,errors
    browser.close()
