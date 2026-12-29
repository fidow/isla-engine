from pathlib import Path
from time import monotonic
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
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save') || ''")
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
        # /R conserva el historial en todas las salas y añade la lista de
        # caminantes y los relojes de rótulos solo dentro del mapa (sala 85).
        if int(state[2])!=room and '/R:' in state[162]:
            prefix,road=state[162].split('/R:')
            entries=road.split('/')[0].split(':')
            state[162]=prefix+'/R:'+':'.join(entries[:4]+(['0'] if room==85 else []))
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(150 if room==85 else 2400)
        save(room)
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    state[109:119]='1111010101'
    state[119]=state[121]='1'
    state[108]='2'
    assert state[1]=='23'
    # Partida preparada con las tres pruebas, con nota.
    state[167:169]=['1','1']
    state[164:166]=['1','1']
    state[170]='1'
    state[201]='3'
    state[205]='1'
    state[151]='1'
    state[157:162]=['1']*5
    state[146:151]=['65535','65535','0','4','0']
    state[128]=state[131]='1'
    state[196:199]=['2','2','2']
    state[8]='1'
    state[107]='1'

    # Una visita desde el mapa. Ninguna oferta ni derivación a la tienda preparada.
    def go():
        load(85,206,147)
        click(204,142)
        page.wait_for_timeout(2900)
        press('Escape')
        press('Escape')
        snap('stan-tour')
        press('3')
        page.wait_for_timeout(6000)
        press('Escape')
        press('Escape')
        snap('stan-budget')
    def wait_menu(name):
        # Los menús de LS 211 arrancan en Y 145 con texto verde.
        for _ in range(90):
            frame=Image.open(io.BytesIO(canvas.screenshot())).convert('RGB')
            frame=frame.resize((320,200),Image.Resampling.NEAREST)
            colors=frame.crop((0,145,320,153)).getcolors(9999)
            if sum(n for n,c in colors if c==(0,170,0))>100:
                snap(name)
                return
            page.wait_for_timeout(250)
        snap(name)
        raise AssertionError(name)
    def choose(key):
        press(key,160)
        press('Escape',180)
    go()
    choose('2') # financiación
    choose('3') # reconsiderar
    choose('5') # dejar la tienda
    page.wait_for_timeout(5500)
    state=save(85).split()
    assert state[62]=='1' and state[47:50]==['1']*3,state
    # Fijar la combinación para que los clics sean reproducibles.
    state[67:71]=['1','2','3','1']
    load(30,232,135)
    press('t');click(290,110)
    page.wait_for_timeout(400)
    press('Escape')
    snap('stan-credit')
    choose('2');choose('1')
    page.wait_for_timeout(2200)
    # Puntas de la manija en los sprites 407 y 405. A ambos lados se debe
    # ver el mango oscuro, incluso con el tendero delante de la caja.
    visible=set()
    for _ in range(180):
        frame=Image.open(io.BytesIO(canvas.screenshot())).convert('RGB')
        frame=frame.resize((320,200),Image.Resampling.NEAREST)
        for side,x in [('left',185),('right',196)]:
            if side not in visible and frame.getpixel((x,64))==(36,24,28):
                visible.add(side)
                snap('stan-safe-'+side)
        if len(visible)==2:break
    assert visible=={'left','right'},visible
    wait_menu('stan-job')
    choose('1')
    wait_menu('stan-return')
    choose('1')
    page.wait_for_timeout(4200)
    state=save(30).split()
    # Los sufijos de paseo del tendero son opcionales en la partida 23.
    assert state[64]=='1' and state[63]=='1',state
    for i,key in enumerate('yssyyys'):
        press(key,80);click(190,66)
        page.wait_for_timeout(4500 if not i else 300)
    press('Escape')
    state=save(30).split()
    assert state[66]=='1',state
    go()
    choose('3')
    snap('stan-negotiate')
    choose('1')
    for _ in range(5):choose('2')
    snap('stan-extras')
    choose('3')
    press('3')
    click(180,112)
    snap('stan-quote')
    press('Escape')
    choose('2');choose('3')
    choose('4')
    snap('stan-discount')
    choose('1')
    choose('2');choose('4')
    choose('2');press('4')
    snap('stan-deal')
    press('Escape')
    state=save(59).split()
    assert state[61]=='1' and state[56]=='4700',state
    # El tendero puede agotar su espera mientras se comprueba la brújula.
    if '@TRAIL' in state:
        marker=state.index('@TRAIL')
        stable=state[:marker]
        deadline=monotonic()+35
        while '@TRAIL' in state:
            assert state[:marker]==stable and state[marker:marker+2]==['@TRAIL','34'],state
            assert 0<=int(state[marker+2])<=900 and state[marker+3:]==['0'],state
            assert monotonic()<deadline,state
            page.wait_for_timeout(500)
            state=save(59).split()
        assert state==stable,state
    page.click('#load')
    page.wait_for_timeout(2600)
    snap('stan-sold')
    for i in range(3):click(80,193)
    snap('stan-compass')
    compass=Image.open(root/'build/stan-compass.png').convert('RGB')
    compass=compass.resize((320,200),Image.Resampling.NEAREST)
    for y in (153,162):
        assert sum(n for n,c in compass.crop((157,y,320,y+9)).getcolors(9999) if c==(85,255,255))>100
    assert save(59).split()==state and not errors,errors
    browser.close()
