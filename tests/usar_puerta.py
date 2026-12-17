"""Usar las dos caras de la puerta de la tienda, OC 446 y OC 401."""
from pathlib import Path
from time import monotonic

from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def check(room,opened):
        until=monotonic()+10
        while monotonic()<until:
            page.wait_for_timeout(200)
            data=save()
            if data and data[2]==str(room) and data[163]==str(int(opened)):
                print(room,data[3:5],'abierta' if opened else 'cerrada',flush=True)
                return
        raise AssertionError((room,opened,data,errors))

    def click(room):
        x,y=(188,111) if room==34 else (75,109)
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['34','750','128']
    state[7]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    check(34,False)
    for room,other,door in [(34,30,446),(30,34,401)]:
        # La puerta sigue abierta al atravesarla. Cerrarla desde dentro
        # antes de repetir la misma secuencia en la cara opuesta.
        if room==30:
            page.keyboard.press('u')
            click(room)
            check(room,False)
        for opened in (True,False,True):
            page.keyboard.press('u')
            click(room)
            check(room,opened)
            status='abierta' if opened else 'cerrada'
            canvas.screenshot(path=root/f'build/puerta-{door}-{status}.png')
        click(room)
        check(other,True)
    assert not errors,errors
    browser.close()
