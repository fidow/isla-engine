from pathlib import Path
import io
from PIL import Image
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
        page.wait_for_timeout(150 if room==85 else 2400)
        save(room)
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[-103]='2'
    assert state[1]=='23'
    # Partida preparada con las tres pruebas, sin nota.
    state[-44:-42]=['1','1']
    state[-47:-45]=['1','1']
    state[-41]='1'
    state[-10]='3'
    state[-6]='1'
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-65:-60]=['65535','65535','0','4','0']
    state[-83]=state[-80]='1'
    state[-15:-12]=['2','2','2']
    state[8]='1'
    for room,x,y,tx,ty in [(38,244,106,242,125),(85,77,119,66,124),(35,413,131,277,88)]:
        load(room,x,y)
        assert save(room).split()[-104]=='0'
        click(tx,ty)
        # La marcha y el arco tienen duraciones distintas. Esperar al panel vacío de la cinemática.
        def panel():
            return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST).crop((0,151,320,200))
        for _ in range(45):
            if panel().getbbox() is None:break
            page.wait_for_timeout(130)
        else:raise AssertionError(('sin barco',room))
        snap(f'kidnap-ship-{room}')
        press('Escape')
        assert panel().getbbox(),room
        snap(f'kidnap-menu-{room}')
        press('4')
        press('Escape')
        click(4,110)
        page.wait_for_timeout(2400)
        result=save(33).split()
        assert result[-2:]==['DOCK','308'] and result[3]=='308',result
        assert result[:-2][-104]=='1',result
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(2500)
    click(87,192)
    click(167,165)
    page.wait_for_timeout(400)
    snap('kidnap-letter')
    for _ in range(3):press('Enter',120)
    snap('kidnap-signature')
    press('Enter')
    assert save(33).split()==result and not errors
    browser.close()
