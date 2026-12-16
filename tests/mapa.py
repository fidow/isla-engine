from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        print(record.split()[:6],flush=True)
        return record
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    click(297,70)
    page.wait_for_timeout(800)
    snap('map')
    save(85)
    click(135,86)
    page.wait_for_timeout(8000)
    arrival=save(52).split()
    discovered=27  # circusDiscovered, justo después de la semilla del diálogo.
    assert int(arrival[3])>228 and arrival[discovered]=='0',arrival
    # Con cámara en 176, el destino es x=184, más allá de la zona 6.
    click(8,118)
    page.wait_for_timeout(4000)
    snap('circus')
    record=save(52)
    assert 201<=int(record.split()[3])<=214,record
    assert record.split()[discovered]=='1'
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(2700)
    snap('circus-restored')
    assert save(52)==record
    # Ya con la cámara en cero, repetir el destino debe permitir continuar.
    click(184,118)
    page.wait_for_timeout(1500)
    continued=save(52).split()
    assert int(continued[3])==184 and continued[discovered]=='1',continued
    snap('circus-continued')
    assert not errors,errors
    browser.close()
