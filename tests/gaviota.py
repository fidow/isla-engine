"""Comprueba el ciclo de cinco vuelos, la recarga y la captura en Chromium."""
from pathlib import Path
from time import monotonic
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def load(data):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(data)+'\n')
        page.click('#load')
        page.wait_for_timeout(350)
        assert save()[2:5]==data[2:5]
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    state[2:5]=['41','294','131']
    state[7]=state[-6]=state[-1]='1'
    load(state)
    for i,expected in enumerate([1,2,3,4,2]):
        click(301,134)
        page.wait_for_timeout(330)
        canvas.screenshot(path=root/'build'/f'gaviota-{i}.png')
        limit=monotonic()+7
        while monotonic()<limit:
            data=save()
            if data[-5]==str(expected):break
            page.wait_for_timeout(160)
        assert data[-5]==str(expected),(expected,data[-12:],errors)
        page.wait_for_timeout(300)
        if expected in (3,4):load(data)
    click(301,134)
    page.wait_for_timeout(220)
    page.keyboard.press('p')
    click(239,131)
    page.wait_for_timeout(5400)
    canvas.screenshot(path=root/'build'/'gaviota-salida.png')
    result=save()
    assert result[-10]=='1' and result[-5]=='2',(result[-12:],errors)
    assert not errors,errors
    browser.close()
    print('OK vuelos 0,1,2,3,4,2, recarga y pescado en inventario')
