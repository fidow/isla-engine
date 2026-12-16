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
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    # ISLA 13 inmediatamente después del robo, antes de implementar el encuentro.
    assert state[1]=='23'
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[1]='13'
    del state[-173:-102]
    state[2:5]=['53','460','121']
    page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(700)
    snap('meeting-start')
    def image():
        return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def menu(count):
        for _ in range(55):
            im=image()
            if all(any(max(im.getpixel((x,y)))>100 for x in range(1,10) for y in range(190-9*i,198-9*i)) for i in range(count)):
                return
            click(100,50)
            page.wait_for_timeout(125)
        raise AssertionError(('sin opciones',count,errors))
    menu(5)
    snap('meeting-explanations')
    click(130,176)
    page.wait_for_timeout(500)
    snap('meeting-choice')
    for _ in range(36):
        im=image()
        # El fondo del retrato es rojo en la esquina superior derecha del pelo.
        if im.getpixel((182,55))[0]>135 and im.getpixel((182,55))[1]<75:break
        click(100,50)
        page.wait_for_timeout(200)
    else:raise AssertionError(('sin primer plano',errors))
    snap('meeting-portrait')
    for i in range(3):
        menu(4)
        snap('meeting-round-'+str(i))
        press(str(i+1))
    for _ in range(55):
        click(100,48)
        page.wait_for_timeout(150)
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')").split()
        if record[1]=='23':break
    else:raise AssertionError(('sin regreso',errors))
    assert record[-103]=='2' and record[-93]=='1' and record[2]=='53',record
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(600)
    assert save(53).split()==record
    snap('meeting-back')
    # Cada explicación deja una réplica distinta en el primer plano y una elección persistente.
    echoes=set()
    for branch in range(5):
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        # La notificación de carga ocupa la misma franja que el diálogo durante 2400 ms.
        page.wait_for_timeout(2600)
        press('Escape')
        menu(5)
        press(str(branch+1))
        press('Escape')
        click(100,50)
        page.wait_for_timeout(400)
        snap('meeting-echo-'+str(branch))
        echoes.add(image().crop((0,0,320,24)).tobytes())
        press('Escape')
        press('Escape')
        result=save(53).split()
        assert result[-103]==str(branch) and result[3:5]==['365','131'],result
    assert len(echoes)==5,len(echoes)
    assert not errors,errors
    browser.close()
