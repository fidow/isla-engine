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
        page.evaluate("localStorage.removeItem('isla.coast.save')")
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
        assert save(room).split()[2:5]==state[2:5]
    # La visita previa de Stan y la salida del tendero se preparan en la partida.
    assert state[1]=='23'
    # Los giros de la caja usan los campos 67 a 71 de la versión 23.
    # Cuando se obtiene la nota aparece un sufijo de inventario variable.
    state[62:72]=['1','1','1','0','0','1','2','3','1','-']
    load(30,173,77)
    snap('safe-start')
    def turn(key):
        page.keyboard.press(key)
        click(190,66)
        page.wait_for_timeout(380)
    turn('y')
    state=save(30).split()
    assert state[71]=='-T' and state[66]=='0',state
    snap('safe-turn')
    page.click('#load')
    page.wait_for_timeout(550)
    for key in 'ssyyys':turn(key)
    snap('safe-note')
    page.keyboard.press('Escape')
    page.wait_for_timeout(450)
    state=save(30).split()
    assert state[66]=='1' and state[71]=='-',state
    order=state.index('@MELEEORDER')
    assert state[order+1:order+3]==['1','411'],state
    page.click('#load')
    page.wait_for_timeout(2550)
    restored=save(30).split()
    assert restored[62:72]==state[62:72] and restored[order:order+3]==state[order:order+3],restored
    click(84,193)
    snap('safe-inventory')
    click(20,193)
    page.wait_for_timeout(300)
    snap('safe-read')
    from PIL import Image,ImageChops
    def capture(name):
        return Image.open(root/'build'/('safe-'+name+'.png')).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def changed(a,b,region):
        return ImageChops.difference(capture(a),capture(b)).crop(region).getbbox()
    assert changed('start','turn',(178,56,200,76))
    assert changed('turn','note',(186,45,200,73))
    assert changed('inventory','read',(0,0,320,42))
    assert not errors,errors
    browser.close()
