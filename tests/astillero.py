from color_vga import vga_bytes
from pathlib import Path
from time import monotonic
import io,json
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
palette=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0059.json').read_bytes())]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
glyphs['™']=glyphs[chr(15)]
stan=json.loads((root/'game/dialogues/stan.json').read_bytes())
tienda=json.loads((root/'game/dialogues/tienda.json').read_bytes())
balance=172

def menu_pixels(lines,keys):
    points=set()
    with Image.open(root/'assets/fonts/1.png') as sheet:
        for i,k in enumerate(keys):
            x=0
            y=145+8*i
            for ch in lines[k][0].replace('{numero_194}',str(balance)):
                g=glyphs[ch]
                for j in range(g['h']):
                    for p in range(g['w']):
                        if sheet.getpixel((g['u']+p,g['v']+j)):
                            points.add((x+g['x']+p,y+g['y']+j))
                x+=g['w']
    return points

def order(state):
    at=state.index('@MELEEORDER')
    return list(map(int,state[at+2:at+2+int(state[at+1])]))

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
        data=record.split()
        print('Guardado',room,data[3:5],data[56:67],order(data) if '@MELEEORDER' in data else [],flush=True)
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
    state[9]=str(balance)

    # Una visita desde el mapa. Ninguna oferta ni derivación a la tienda preparada.
    def go():
        load(85,206,147)
        click(204,142)
        page.wait_for_timeout(2900)
        press('Escape')
        press('Escape')
        again=state[62]=='1'
        wait_menu('stan-tour','best affordable '+('cheapAgain' if again else 'cheap')+' blue leave')
        press('3')
        page.wait_for_timeout(6000)
        press('Escape')
        press('Escape')
        wait_menu('stan-budget','noLimit cash creditNote reconsider' if again else 'noLimit credit cash reconsider')
    def wait_menu(name,keys,lines=stan):
        expected=menu_pixels(lines,keys.split())
        for attempt in range(90):
            frame=Image.open(io.BytesIO(canvas.screenshot())).convert('RGB')
            frame=frame.resize((320,200),Image.Resampling.NEAREST)
            actual={(x,y) for y in range(144,200) for x in range(320)
                    if frame.getpixel((x,y))==palette[2]}
            if actual==expected:
                snap(name)
                print(name,len(actual),flush=True)
                return
            # SC 56 deja terminar la caminata antes de describir el barco.
            # Bajo carga, Escape puede llegar antes de la primera frase.
            # Avanzar solo las páginas de Stan mientras aún no hay opciones.
            if lines is stan and not actual and attempt%5==4:
                page.keyboard.press('Escape')
            page.wait_for_timeout(250)
        snap(name)
        raise AssertionError((name,keys,len(expected),len(actual),len(actual^expected),errors))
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
    assert order(state)==[683,800],state
    # Fijar la combinación para que los clics sean reproducibles.
    state[67:71]=['1','2','3','1']
    load(30,232,135)
    press('t');click(290,110)
    page.wait_for_timeout(400)
    press('Escape')
    wait_menu('stan-credit','master credit browse',tienda)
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
    wait_menu('stan-job','pirate waiter acrobat cleaner unemployed',tienda)
    choose('1')
    wait_menu('stan-return','master credit browse',tienda)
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
    assert state[66]=='1' and order(state)==[683,800,411],state
    go()
    choose('3')
    wait_menu('stan-negotiate','options makeOffer asking forget')
    choose('1')
    for _ in range(5):choose('2')
    wait_menu('stan-extras','soundsGood remove doneOptions')
    choose('3')
    press('3')
    click(180,112)
    snap('stan-quote')
    press('Escape')
    choose('2')
    wait_menu('stan-offers','two three four five thinkAgain')
    choose('3')
    choose('4')
    wait_menu('stan-discount','maybe leaving')
    choose('2')
    page.wait_for_timeout(5500)
    state=save(85).split()
    assert state[56:58]==['5200','4000'] and order(state)==[683,800,411,683],state
    page.click('#load')
    page.wait_for_timeout(350)
    assert order(save(85).split())==[683,800,411,683]
    click(204,142)
    page.wait_for_timeout(2900)
    press('Escape')
    page.wait_for_timeout(6000)
    press('Escape')
    wait_menu('stan-resume','options makeOffer asking forget')
    choose('2');choose('4')
    choose('2');press('4')
    snap('stan-deal')
    press('Escape')
    state=save(59).split()
    assert state[61]=='1' and state[56:58]==['4700','5000'] and int(state[9])==balance,state
    assert order(state)==[683,800,683],state
    # En el astillero vacío SC 156 sigue avanzando cada tres pasos.
    # Comparar las dos palabras y la fase, además de todos los demás campos.
    def elapsed(a,b):
        assert a[:150]==b[:150] and a[151:]==b[151:],(a,b)
        def registers(field):
            fixed,phase=field.split('/')
            prefix,first,second=fixed.rsplit(':',2)
            return prefix,int(first),int(second),int(phase)
        def advance(x,n):
            for _ in range(n):
                x=((x<<1)|(((x>>29)^(x>>30))&1))&0xffffffff
            return x
        prefix,x,y,phase=registers(a[150])
        target=registers(b[150])
        for i in range(1200):
            if (prefix,x,y,phase)==target:return i
            if not phase:x,y=advance(x,8),advance(y,13)
            phase=(phase+1)%3
        raise AssertionError((a[150],b[150]))
    # El tendero puede agotar su espera mientras se comprueba la brújula.
    if '@TRAIL' in state:
        marker=state.index('@TRAIL')
        deadline=monotonic()+35
        while '@TRAIL' in state:
            assert state[marker:marker+2]==['@TRAIL','34'],state
            previous=int(state[marker+2])
            assert 0<=previous<903 and state[marker+3:]==['0'],state
            assert monotonic()<deadline,state
            stable=state[:marker]
            page.wait_for_timeout(500)
            state=save(59).split()
            total=previous+elapsed(stable,state[:marker])
            if '@TRAIL' in state:
                assert int(state[marker+2])==total,state
            else:
                assert total>=903 and len(state)==marker,state
    page.click('#load')
    page.wait_for_timeout(2600)
    snap('stan-sold')
    for i in range(3):click(80,193)
    snap('stan-compass')
    compass=Image.open(root/'build/stan-compass.png').convert('RGB')
    compass=compass.resize((320,200),Image.Resampling.NEAREST)
    for y in (153,162):
        assert sum(n for n,c in compass.crop((157,y,320,y+9)).getcolors(9999) if c==palette[11])>100
    assert elapsed(state,save(59).split())>0 and not errors,errors
    browser.close()
