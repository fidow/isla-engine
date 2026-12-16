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
    # Partida preparada con las tres pruebas, con nota.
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
    state[-104]='1'
    # La conversación usa la misma partida base que la ruta de las jarras.
    load(28,473,140)
    def talk_to_cook():
        box=canvas.bounding_box()
        canvas.click(button='right',position={'x':108.5*box['width']/320,'y':100.5*box['height']/200})
        page.wait_for_timeout(700)
    talk_to_cook()
    snap('cocinero-piratas')
    click(30,185)
    page.wait_for_timeout(200)
    press('Escape')
    press('Escape')
    snap('cocinero-consejo')
    press('2')
    press('Escape')
    press('2')
    press('Escape')
    record=save(28).split()
    assert record[-4:]==['RESERVE','1','KITCHEN','39'],record[-8:]
    page.click('#load')
    page.wait_for_timeout(500)
    talk_to_cook()
    snap('cocinero-regreso')
    press('3')
    press('Escape')
    press('2')
    press('Escape')
    assert save(28).split()[-4:]==['RESERVE','1','KITCHEN','55']
    print('OK saqueo, consejo, despedida, carga y bebida')
    load(28,68,125)
    snap('grog-bar')
    press('p')
    click(110,102)
    page.wait_for_timeout(1300)
    snap('grog-bag')
    state=save(28).split()
    assert state[-116]=='1'
    state[-115]='1'
    load(41,51,129)
    click(87,192)
    click(87,192)
    click(170,155)
    click(17,124)
    page.wait_for_timeout(1650)
    snap('grog-fill')
    press('Escape')
    click(170,155)
    click(170,164)
    page.wait_for_timeout(350)
    state=save(41).split()
    assert state[-116:-114]==['0','2'] and 0<int(state[-111])<150
    before=state.copy()
    # La cerradura vecina utiliza la misma jarra, pero libera a la rata.
    state[-111]='150'
    load(31,194,120)
    click(87,192)
    click(87,192)
    click(170,164)
    click(178,94)
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    poured=False
    for i in range(90):
        # El verde de la jarra debe caer a la izquierda, hacia la cerradura.
        if not poured and i<16:
            with Image.open(io.BytesIO(canvas.screenshot())) as raw:
                image=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            drops=[x for x in range(162,224) for y in range(78,116)
                   if image.getpixel((x,y))==(92,176,0)]
            if drops:
                assert max(drops)<194,drops
                poured=True
                image.save(root/'build'/'rat-pour.png')
        # Escape durante la aproximación cancelaría la orden de usar la jarra.
        if i>=28:press('Escape',180)
        else:page.wait_for_timeout(120)
        if i in (12,24,36):snap('rat-flight-'+str(i))
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        if record:break
    else:raise AssertionError(errors)
    assert poured,"No se ha visto el vertido del grog"
    rat=record.split()
    assert rat[2:5]==['31','194','120'] and rat[-109:-107]==['0','1'],rat
    assert rat[-115]=='0' and not errors,(rat,errors)
    page.click('#load')
    page.wait_for_timeout(500)
    snap('rat-closed')
    assert save(31).split()[-109:-107]==['0','1']
    state=before.copy()
    load(31,90,128)
    click(87,192)
    click(87,192)
    click(170,164)
    click(77,95)
    page.wait_for_timeout(650)
    snap('grog-drink')
    for i in range(24):
        press('Escape',240)
        if i==4:snap('grog-door')
    snap('grog-out')
    state=save(31).split()
    assert state[-109:-107]==['1','0'] and not errors,(state,errors)
    page.click('#load')
    page.wait_for_timeout(500)
    snap('grog-reload')
    assert save(31).split()[-109]=='1'
    # Volver sin grog y pedir a Otis su palabra antes de abrirle.
    state=before
    state[-115]='1'
    state[-111]='0'
    load(31,90,128)
    press('t')
    click(54,91)
    page.wait_for_timeout(600)
    press('Escape')
    snap('grog-news')
    press('3')
    press('Escape')
    snap('grog-promise')
    press('3')
    press('Escape')
    state=save(31).split()
    assert state[-107]=='2',state
    state[-115]='2'
    state[-111]='150'
    load(31,90,128)
    click(87,192)
    click(87,192)
    click(170,164)
    click(54,91)
    page.wait_for_timeout(650)
    for i in range(24):press('Escape',240)
    state=save(31).split()
    assert state[-109:-106]==['1','0','2'] and not errors,(state,errors)
    browser.close()
