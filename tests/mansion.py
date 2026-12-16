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
    page.keyboard.press('Escape')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(2400)
        save(room)
    # La prueba nativa llega desde la cocina y el bosque.
    state[-12]='1'
    state[-68]='1'
    load(34,82,47)
    def press(key,delay=330):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    def wait(room,condition=lambda data:True):
        for i in range(50):
            page.wait_for_timeout(300)
            page.click('#save')
            data=page.evaluate("localStorage.getItem('isla.coast.save')").split()
            if data[2]==str(room) and condition(data):
                print(room,data[3:5],data[9],flush=True)
                return data
        raise AssertionError((data,errors))
    click(55,40)
    wait(36)
    def dogs():
        with Image.open(io.BytesIO(canvas.screenshot())) as frame:
            return frame.convert('RGB').resize((320,200)).crop((44,112,112,142)).tobytes()
    snap('estate-guard')
    awake=dogs()
    click(110,90)
    wait(36,lambda d:int(d[3])<=200)
    click(267,165)
    click(166,165)
    wait(36,lambda d:d[-85]=='1' and d[-68]=='0')
    snap('estate-inventory')
    click(166,165)
    click(70,128)
    page.wait_for_timeout(480)
    snap('estate-feed')
    for _ in range(55):
        page.wait_for_timeout(350)
        frame=Image.open(io.BytesIO(canvas.screenshot())).convert('RGB')
        x,y=frame.width*61//320,frame.height*14//200
        if min(frame.getpixel((x,y)))>220:break
    else:raise AssertionError(('sin aviso',errors))
    snap('estate-notice')
    press('Escape')
    wait(36,lambda d:d[-90]=='1' and d[-12]=='0')
    snap('estate-asleep')
    asleep=dogs()
    assert asleep!=awake, 'La postura de guardia coincide con el sueño'
    page.wait_for_timeout(900)
    assert dogs()==asleep, 'Se reactivaron los perros dormidos'
    press('o');click(110,90)
    wait(36,lambda d:d[-89]=='1')
    click(110,90)
    wait(53)
    snap('estate-foyer')
    press('p');click(215,75)
    data=wait(53,lambda d:d[-88]=='1')
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(600)
    assert save(53).split()==data
    snap('estate-vase')
    click(91-int(data[3])+160 if int(data[3])>160 else 91,75)
    wait(36)
    click(305,100)
    wait(34)
    assert not errors,errors
    browser.close()
