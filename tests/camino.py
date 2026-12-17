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
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(400)
        save(room)
    # Partida en la bifurcación, recién terminada la clase.
    state[9]='173'
    state[-44:-42]=['1','1']
    state[-10]='3'
    state[-6]='1'
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-65:-63]=['130','130']
    load(85,72,86)
    snap('road-map')
    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(240)
    def frame():
        return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    # La zona inferior del mapa se vuelve negra al cambiar a la sala 49.
    for i in range(90):
        page.wait_for_timeout(350)
        if frame().crop((4,148,308,186)).getbbox() is None:break
    else:raise AssertionError(('sin encuentro',errors))
    snap('road-hello')
    press('Escape')
    snap('road-talk')
    press('2')
    press('Escape')
    snap('road-attack')
    press('3')
    snap('road-say')
    # Dejar pasar las dos réplicas y los cinco intercambios sin saltar el punto.
    poses=set()
    for i in range(52):
        page.wait_for_timeout(225)
        image=frame()
        poses.add(image.crop((85,74,225,129)).tobytes())
        if i==28:snap('road-animation')
    assert len(poses)>=8,len(poses)
    press('Escape')
    press('Escape')
    snap('road-reply')
    for _ in range(3):press('8')
    snap('road-end')
    press('6')
    press('Escape')
    snap('road-return')
    result=save(85).split()
    assert int(result[-65]).bit_count()==3 and result[-64]=='130',result
    assert result[3:5]==state[3:5] and result[-61]==f'1:2:{0x43de35f7}:{0x3da4f63e}' and not errors,(result,errors)
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(450)
    assert save(85).split()==result
    browser.close()
