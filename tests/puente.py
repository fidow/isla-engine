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
    # La ruta completa hasta el puente se prueba en pueblo.cpp.
    state[9]='203'
    state[-44:-42]=['1','1']
    state[-10]='1'
    state[-6]='1'
    load(85,77,119)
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
    click(271,104)
    wait(57)
    snap('bridge-entrance')
    press('t');click(135,99)
    page.wait_for_timeout(1450)
    press('Escape')
    snap('bridge-talk')
    press('3');press('Escape')
    snap('bridge-cost')
    press('Escape')
    press('g');click(170,181);click(135,99)
    page.wait_for_timeout(1650)
    snap('bridge-fish')
    result=wait(85)
    assert result[-60]=='1' and result[-10]=='3' and result[9]=='203',result
    click(271,104)
    wait(43)
    snap('gym-entrance')
    press('o');click(135,73)
    page.wait_for_timeout(2800)
    snap('gym-door')
    press('Escape')
    for i in range(6):
        snap('gym-choice'+str(i))
        press('1');press('Escape')
    snap('gym-lesson')
    page.wait_for_timeout(900)
    for i in range(23):
        click(140,90)
        if i in (17,18,19,20,21,22):snap('gym-machine'+str(i))
    press('Escape')
    snap('gym-question1')
    press('2');press('Escape')
    snap('gym-question2')
    press('4');press('Escape')
    snap('gym-finished')
    press('Escape')
    result=wait(43,lambda data:data[-50]=='1')
    assert result[1]=='23' and result[-65:-60]==['130','130','0','0','0'],result
    assert result[9]=='173' and not errors,(result,errors)
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(800)
    assert save(43).split()==result
    # ISLA 8 guardaba la clase pero no las frases. La migración reconstruye las dos parejas.
    state=result.copy()
    state[1]='8'
    del state[-173:-78]
    del state[-65:-60]
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    load(43,int(result[3]),int(result[4]))
    assert save(43).split()==result
    browser.close()
