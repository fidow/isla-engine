from pathlib import Path
from time import monotonic
import io
import json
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
    # La v23 tiene 211 campos fijos. Los sufijos de inventario y luces varían.
    assert len(state)==211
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
        page.wait_for_timeout(1150)
    talk_to_cook()
    snap('cocinero-piratas')
    click(30,157)
    page.wait_for_timeout(200)
    press('Escape')  # Terminar la pregunta y llegar al comienzo del relato.
    press('Escape')  # 01DB remite al consejo de 0393.
    snap('cocinero-consejo')
    press('Escape')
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
    assert state[95]=='1'
    state[96]='1'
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
    assert state[95:97]==['0','2'] and 0<int(state[100])<150
    before=state.copy()
    # La cerradura vecina utiliza la misma jarra, pero libera a la rata.
    state[100]='150'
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
    assert '@TORCHES' in rat
    assert rat[2:5]==['31','194','120'] and rat[102:104]==['0','1'],rat
    assert rat[96]=='0' and not errors,(rat,errors)
    page.click('#load')
    page.wait_for_timeout(500)
    snap('rat-closed')
    assert save(31).split()[102:104]==['0','1']

    # Tres píxeles de navegador por píxel lógico para comparar los glifos
    # y la cerradura sin perder columnas al reducir la captura.
    page.set_viewport_size({'width':1000,'height':750})
    palette=[bytes.fromhex(c) for c in json.loads((root/'assets/palettes/0031.json').read_bytes())]
    with Image.open(root/'assets/objects/0031-0420.png') as tile:
        lock=b''.join(palette[p] for p in tile.tobytes())
    glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
    def caption(source,key):
        line=json.loads((root/f'game/dialogues/{source}.json').read_bytes())[key][0]
        x=-(sum(glyphs[c]['w'] for c in line)//2)
        pixels=[]
        with Image.open(root/'assets/fonts/1.png') as atlas:
            for char in line:
                g=glyphs[char]
                for j in range(g['h']):
                    for i in range(g['w']):
                        if atlas.getpixel((g['u']+i,g['v']+j)):
                            pixels.append((x+g['x']+i,g['y']+j))
                x+=g['w']
        return pixels
    oops=caption('grog','oops')
    welded=caption('carcel','welded')
    def says(image,ink,x,y):
        return all(image.getpixel((x+i,y+j))==(255,255,255) for i,j in ink)
    def frame():
        with Image.open(io.BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def escape_otis(promised):
        prefix='grog-pact' if promised else 'grog'
        click(87,192)
        click(87,192)
        if promised:press('g')
        click(170,164)
        if promised:click(54,91)
        else:click(77,95)
        # Durante la fuga el motor rechaza los guardados. Solo puede quedar
        # aquí una partida nueva cuando vuelva el control al jugador.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        start=monotonic()
        poured=exclaimed=drink=door=False
        # Sin promesa hay más de un minuto de diálogo, además de los paseos.
        while monotonic()-start<125:
            if not door or not exclaimed:
                image=frame()
                if not drink and monotonic()-start>=.65:
                    image.save(root/'build'/f'{prefix}-drink.png')
                    drink=True
                if not poured:
                    # SC 67 coloca el traje 47 en (98,127) frente al cierre 416.
                    drops=[x for x in range(63,134) for y in range(78,123)
                           if image.getpixel((x,y))==(92,176,0)]
                    if drops:
                        assert max(drops)<98,(prefix,drops)
                        image.save(root/'build'/f'{prefix}-pour.png')
                        poured=True
                if any(says(image,oops,98,y) for y in (67,69)):
                    exclaimed=True
                if not door and poured and image.crop((72,88,88,112)).tobytes()==lock:
                    image.save(root/'build'/f'{prefix}-door.png')
                    door=True
            page.wait_for_timeout(85 if not door else 300)
            page.click('#save')
            record=page.evaluate("localStorage.getItem('isla.coast.save')")
            if record:break
        else:raise AssertionError((prefix,poured,exclaimed,door,errors))
        assert poured and door and exclaimed==promised,(prefix,poured,door,exclaimed)
        fields=record.split()
        assert '@TORCHES' in fields
        expected=['31','128','127'] if promised else ['31','125','136']
        assert fields[2:5]==expected and fields[96]=='0',fields
        assert fields[102:104]==['1','0'] and not errors,(fields,errors)
        snap(prefix+'-out')
        page.click('#load')
        page.wait_for_timeout(700)
        snap(prefix+'-reload')
        assert frame().crop((72,88,88,112)).tobytes()==lock,prefix
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        restored=save(31).split()
        assert restored[2:5]==expected and restored[102:105]==fields[102:105],restored
        press('l')
        click(77,95)
        until=monotonic()+6
        while monotonic()<until:
            image=frame()
            if any(says(image,welded,90,y) for y in (68,70)):break
            page.wait_for_timeout(100)
        else:raise AssertionError((prefix,'cerradura soldada',errors))
        press('Escape')
        return fields

    state=before.copy()
    load(31,90,128)
    state=escape_otis(False)
    assert state[102:105]==['1','0','0'],state
    # Volver sin grog y pedir a Otis su palabra antes de abrirle.
    state=before
    state[96]='1'
    state[100]='0'
    load(31,90,128)
    press('t')
    click(54,91)
    # La primera charla de LS 202 ya pasó y tenemos la nota. La conversación
    # vuelve directamente a las opciones, donde Escape cerraría el menú.
    page.wait_for_timeout(600)
    snap('grog-news')
    press('3')
    press('Escape')
    snap('grog-promise')
    press('3')
    press('Escape')
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    state=save(31).split()
    assert state[104]=='2',state
    state[96]='2'
    state[100]='150'
    load(31,90,128)
    state=escape_otis(True)
    assert state[102:105]==['1','0','2'] and not errors,(state,errors)
    browser.close()
