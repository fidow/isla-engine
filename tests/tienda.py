from color_vga import vga_bytes
from pathlib import Path
from PIL import Image
from tipografia import speech_pattern
import io,json
from time import monotonic
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/tienda.json').read_bytes())
palette=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0030.json').read_bytes())]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']

def label(key,x,y,color):
    line=lines[key][0]
    if color==13:
        pixels=speech_pattern(line,min(240,max(80,x)),max(1,y-80))
        return {p:palette[color if value==1 else 0] for p,value in pixels.items()}
    expected={}
    with Image.open(root/'assets/fonts/1.png') as atlas:
        for ch in line:
            g=glyphs[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    if atlas.getpixel((g['u']+i,g['v']+j)):
                        expected[x+g['x']+i,y+g['y']+j]=palette[color]
            x+=g['w']
    return expected

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200},button=button)
    def record():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
    def save(room):
        data=record()
        assert data and data[2]==str(room),data
        return data
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38)
    assert state[:2]==['ISLA','23']
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(2400)
        save(room)
    # La ruta completa hasta la tienda se prueba en pueblo.cpp.
    state[9]='378'
    load(34,750,128)
    def press(key,delay=330):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    def wait(room,condition=lambda data:True):
        for i in range(50):
            page.wait_for_timeout(300)
            data=record()
            if data and data[2]==str(room) and condition(data):
                print(room,data[3:5],data[9],flush=True)
                return data
        raise AssertionError((data,errors))
    def give():
        press('g')
        click(270,175)
        click(290,110)
    def visible(name,expected,timeout=12):
        until=monotonic()+timeout
        while monotonic()<until:
            png=canvas.screenshot()
            with Image.open(io.BytesIO(png)) as image:
                frame=image.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if all(frame.getpixel(p)==rgb for p,rgb in expected.items()):
                (root/f'build/{name}.png').write_bytes(png)
                return
            page.wait_for_timeout(120)
        snap('shop-error')
        raise AssertionError((name,errors))
    snap('shop-street')
    press('o');click(188,111)
    wait(34,lambda d:d[163]=='1')
    click(188,111)
    entry=wait(30)
    snap('shop-entry')
    if entry[64]=='1':
        click(268,117,'right')
        visible('shop-bell',label('browse',0,145,2),30)
        press('Escape')
    # EN 30 y LS 212 comparten el sorteo con SC 156. Comprobar la
    # frase elegida sin abrir el menú, incluso si hubo que llamar.
    cues=('sale','hurry','steal','faster','buy','museum','time','comeOn',
          'think','shelter','asleep','help','bargain')
    def comment(data):
        return '@BROWSE' in data and 1<=int(data[data.index('@BROWSE')+4])<=len(cues)
    start=monotonic()
    while monotonic()-start<27:
        page.wait_for_timeout(250)
        first=record()
        if comment(first):break
    assert first and first[2]=='30' and comment(first),first
    cue=cues[int(first[first.index('@BROWSE')+4])-1]
    assert cue!='steal',first
    visible('shop-idle',label(cue,289,135,13),2)
    assert save(30)[9]=='378'
    press('p');click(143,60)
    taken=wait(30,lambda d:d[164]=='1')
    assert taken[165]=='0' and taken[9]=='378',taken
    snap('shop-shovel')
    menu=label('shovel',0,145,2)|label('browse',0,153,2)
    press('t');click(290,110)
    visible('shop-menu',menu)
    press('Escape')
    wait(30)
    give()
    visible('shop-give',menu)
    press('1');press('Escape')
    press('2');press('Escape')
    snap('shop-price')
    press('1');press('Escape')
    # Después del cobro LS 211 vuelve al menú. Salir antes de guardar.
    visible('shop-after-sale',label('browse',0,145,2))
    press('Escape')
    state=wait(30,lambda d:d[9]=='303' and d[165]=='1')
    snap('shop-paid')
    give()
    visible('shop-refund',label('returnShovel',289,135,13))
    press('Escape')
    after=wait(30)
    assert after[9]==state[9] and after[164:166]==['1','1'],after
    click(75,109)
    state=wait(34)
    if 'TRAFFIC' in state:state=state[:state.index('TRAFFIC')]
    load(64,392,108)
    click(270,175);click(216,110)
    page.wait_for_timeout(3500)
    snap('dig-start')
    page.wait_for_timeout(9600)
    snap('dig-hole')
    for n in range(65):
        click(150,145)
        page.wait_for_timeout(290)
        if n in (10,27,42):snap('dig-'+str(n))
        done=record()
        if done and done[170]=='1':break
    assert done and done[198]=='2',done
    assert done[170]=='1' and done[9]=='303',done
    snap('dig-finished')
    click(270,193)
    page.wait_for_timeout(360)
    snap('dig-shirt')
    assert not errors,errors
    browser.close()
