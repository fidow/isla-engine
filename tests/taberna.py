from color_vga import vga_bytes
from pathlib import Path
from PIL import Image
import json
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas, snapshot
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    preserve_canvas(page)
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
        snapshot(canvas).save(root/'build'/f'{name}.png')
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
    # El estado inicial de la partida 23 acaba en los cuatro campos del servicio.
    assert state[:2]==['ISLA','23'] and state[-4:]==['0']*4
    state[-4]='900'
    load(28,580,125)  # La zona 10 del umbral está cerrada durante la exploración.
    page.keyboard.press('o')
    click(284,92)
    page.wait_for_timeout(900)
    snap('kitchen-warning')
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    def timers():
        fields=save(28).split()
        start=fields.index('@BAR28')
        # Los cuatro campos del servicio preceden al reloj y las nueve posturas.
        assert fields[start+19:]==['@WAIT212',fields[-1]],fields[start:]
        tick,fire,pirate=map(int,fields[start+1:start+4])
        assert tick>0 and 325<=fire<=327 and pirate in (368,369)
        assert all(0<=int(x)<=2 for x in fields[start+10:start+19])
        return int(fields[start-4]),int(fields[-1]),tick
    regular,short,tick=timers()
    assert 0<short<=306<regular
    page.click('#load')
    page.wait_for_timeout(500)
    next_regular,next_short,next_tick=timers()
    assert 0<next_short<short
    assert regular-next_regular==short-next_short==next_tick-tick
    state[-4]='0'
    def talk(x,y):
        page.keyboard.press('t')
        click(x,y)
        page.wait_for_timeout(2700)
    # SC 14 conserva la fuente 1 y coloca las opciones desde (0,145).
    # Las filas se separan ocho píxeles. La seleccionada usa el color 14.
    options=json.loads((root/'game/dialogues/taberna.json').read_bytes())
    colors=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0028.json').read_bytes())]
    glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
    def first_row(key):
        with Image.open(root/'assets/fonts/1.png') as atlas:
            points=[]
            x=0
            for c in options[key][0]:
                g=glyphs[c]
                for j in range(g['h']):
                    for i in range(g['w']):
                        if atlas.getpixel((g['u']+i,g['v']+j)):
                            points.append((x+g['x']+i,145+g['y']+j))
                x+=g['w']
            assert x<=320 and points
            return points
    menus={key:first_row(key) for key in ('threat','askSword','repeatSword')}
    def wait_choices():
        for _ in range(60):
            im=snapshot(canvas)
            for key,points in menus.items():
                if any(all(im.getpixel(p)==colors[color] for p in points) for color in (2,14)):
                    return key
            page.wait_for_timeout(120)
        im.save(root/'build'/'taberna-menu-error.png')
        raise AssertionError('No apareció el menú')
    def select(index):
        wait_choices()
        page.keyboard.press(str(index))
        page.wait_for_timeout(180)
        page.keyboard.press('Escape')
        page.wait_for_timeout(250)
    for x,y,name in [(97,90,'mancomb'),(186,110,'estevan'),(263,101,'vendor')]:
        load(28,68,125)
        talk(x,y)
        page.wait_for_timeout(2350)
        snap(name)
        page.keyboard.press('Escape')
    load(28,68,125)
    for x,destination in [(314,330),(6,310)]:
        click(x,134)
        # LS 201 mueve la cámara después de que se detenga el actor.
        # Esperar el final del barrido antes del clic en sentido contrario.
        page.wait_for_timeout(3500)
        for _ in range(24):
            page.wait_for_timeout(250)
            page.click('#save')
            fields=page.evaluate("localStorage.getItem('isla.coast.save')").split()
            if fields[2:4]==['28',str(destination)] and '@FOLLOW' not in fields:
                break
        else:
            raise AssertionError((destination,fields[2:5],fields[-8:]))
    load(28,330,137)
    talk(120,100)
    wait_choices()
    snap('ambition')
    select(2)
    snap('trials')
    select(1)
    select(2)
    select(3)
    select(5)
    snap('trials-repeated')
    select(5)
    data=save(28).split()
    data=data[:data.index('@BAR28')]
    assert data[1]=='23' and data[-40:-37]==['1','0','1'],data
    assert data[-15:-12]==['1','1','1'],data
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(1300)
    talk(120,100)
    wait_choices()
    snap('trials-loaded')
    def panel(stem):
        im=Image.open(root/'build'/f'{stem}.png').convert('RGB')
        return im.crop((0,144,320,200)).tobytes()
    assert panel('trials-loaded')==panel('trials-repeated')!=panel('trials')
    assert not errors,errors
    browser.close()
