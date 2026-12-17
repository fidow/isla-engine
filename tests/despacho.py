from pathlib import Path
from PIL import Image
import io,sys,time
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
    # Partida justo antes de entrar al despacho. Los perros duermen y la puerta está abierta.
    # Los objetos nuevos añaden @MELEEORDER al final del registro.
    raid=len(state)-92
    state[raid+2]=state[raid+3]=state[raid+5]='1'
    load(53,170,97)
    click(168,76)
    full='--completa' in sys.argv
    if full:
        start=time.monotonic()
        for when,label in [(8,'noise'),(19.5,'command'),(25.8,'button'),(31,'shake'),(53.8,'tool'),(56,'fall'),(61.9,'book'),(88.7,'spray'),(108.6,'chair'),(114.9,'end')]:
            page.wait_for_timeout(max(1,1000*(when+start-time.monotonic())))
            snap('office-'+label)
        # No pulsar Esc en esta ruta. La reproducción tiene que terminar sola.
        for _ in range(35):
            click(100,50)
            page.wait_for_timeout(350)
            page.click('#save')
            if page.evaluate("localStorage.getItem('isla.coast.save')").split()[raid]=='1':break
        else:raise AssertionError(('sin salida del despacho',errors))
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
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(600)
    assert save(53).split()==after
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
