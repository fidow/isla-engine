from pathlib import Path
from PIL import Image
import sys
from playwright.sync_api import sync_playwright
from reloj_vga import comprobar_recarga, instalar_reloj
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    instalar_reloj(page)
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
    # Partida justo antes de entrar al despacho. Los perros duermen y la puerta está abierta.
    # Los objetos nuevos añaden @MELEEORDER al final del registro.
    raid=len(state)-92
    state[raid+2]=state[raid+3]=state[raid+5]='1'
    load(53,170,97)
    full='--completa' in sys.argv
    if full:page.evaluate('holdClock()')
    click(168,76)
    if full:
        # Con la puerta abierta, la salida de LS 210 se ve en el paso 4.267.
        # Un ciclo son tres pasos de SDL. El navegador no avanza durante las capturas.
        start=0
        for when,label in [(120,'noise'),(260,'command'),(360,'button'),(387,'shake'),(658,'tool'),(699,'fall'),(785,'book'),(970,'spray'),(1310,'chair'),(1422,'end')]:
            page.evaluate('n=>gameCycles(n)',when-start)
            snap('office-'+label)
            start=when
        # En 4.266 el despacho sigue activo. Dejar terminar también las dos
        # páginas de la salida sin pulsar Esc ni hacer clic en el lienzo.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        assert page.evaluate("localStorage.getItem('isla.coast.save')") is None
        page.evaluate('gameCycles(1)')
        snap('office-return')
        page.evaluate('gameCycles(62)')
        completed=save(53).split()
        assert completed[raid:raid+2]==['1','1'] and int(completed[3])>=520,completed
        page.evaluate('releaseClock()')
    else:
        page.wait_for_timeout(3800)
        snap('office-sheriff')
        page.keyboard.press('Escape')
    page.wait_for_timeout(450)
    snap('office-exit')
    page.keyboard.press('Escape')
    page.wait_for_timeout(500)
    after=save(53).split()
    assert after[raid:raid+2]==['1',str(int(full))] and int(after[3])>=520 and after[raid+5]=='0',after
    assert after[after.index('@MELEEORDER'):]==['@MELEEORDER','4','892','890','891','889'],after
    comprobar_recarga(page,after)
    click(90,192)
    page.wait_for_timeout(350)
    snap('office-items')
    click(185,164)
    page.wait_for_timeout(350)
    snap('office-manual')
    page.keyboard.press('Escape')
    click(90,192)
    click(50,130)
    page.wait_for_timeout(4900)
    snap('office-hole')
    assert not errors,errors
    browser.close()
