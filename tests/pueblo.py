from pathlib import Path
from time import monotonic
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
        # Al entrar en la calle aún puede estar en curso el recorrido de
        # entrada. Esperar una escritura nueva y no releer la del muelle.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+14
        while monotonic()<until:
            page.click('#save')
            record=page.evaluate("localStorage.getItem('isla.coast.save')")
            if record and record.split()[2]==str(room) and '@SLIDE' not in record.split():
                print(record)
                return record
            page.wait_for_timeout(150)
        snap('pueblo-error')
        raise AssertionError((room,record,errors))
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
    # La v23 guarda el orden de adquisición después de los campos de cocina.
    bag=save(41).split()
    def kitchen_order(fields):
        # La cocina conserva el retardo de la próxima burbuja, que
        # sigue avanzando entre las dos visitas al inventario.
        at=211
        if fields[at]=='@BUBBLE':
            assert 1<=int(fields[at+1])<=15,fields[at:]
            at+=2
        return fields[at:]
    assert bag[199:202]==['1','1','0'] and kitchen_order(bag)==['@MELEEORDER','2','331','333'],bag[199:]
    click(161,164)
    click(169,94)
    page.wait_for_timeout(1900)
    stew=save(41).split()
    assert stew[199:202]==['2','1','0'] and kitchen_order(stew)==kitchen_order(bag),stew[199:]
    page.keyboard.press('o')
    click(211,90)
    page.wait_for_timeout(2600)
    snap('kitchen')
    kitchen=save(41).split()
    assert 'GULL' in kitchen[211:] and kitchen[205]=='1',kitchen[199:]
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
    # La cámara termina el primer barrido en x=8. Un segundo clic
    # en (10,125) apunta al grupo de piratas, no al suelo de la calle.
    middle=save(35).split()
    assert middle[3]=='170' and middle[middle.index('@FOLLOW')+1]=='8',middle
    click(105,132)
    page.wait_for_timeout(3500)
    snap('street-left')
    assert int(save(35).split()[3])<=160
    assert not errors,errors
    browser.close()
