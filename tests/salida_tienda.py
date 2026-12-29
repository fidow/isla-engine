"""OC 401 y LS 211. Salir sin pagar y devolver la espada y la pala."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from escala_trajes import pixels
from tipografia import speech_pattern

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/tienda.json').read_bytes())
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0030.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
keeper=json.loads((assets/'animations/0028.json').read_bytes())

def label(key,x,y,ink=13):
    line=lines[key][0]
    if ink==13:
        pattern=speech_pattern(line,min(240,max(80,x)),max(1,y-80))
        return {p:palette[ink if value==1 else 0] for p,value in pattern.items()}
    expected={}
    with Image.open(assets/'fonts/1.png') as sheet:
        for ch in line:
            g=glyphs[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    if sheet.getpixel((g['u']+i,g['v']+j)):
                        expected[x+g['x']+i,y+g['y']+j]=palette[ink]
            x+=g['w']
    return expected

def shelf(number,placed):
    # La imagen del objeto cubre el artículo que forma parte del fondo.
    # Medir la punta de la espada fuera de la silueta de Guybrush en 408.
    x,y=(216,88) if number==402 else (136,48)
    with Image.open(assets/'backgrounds/0030.png') as bg, Image.open(assets/f'objects/0030-{number:04}.png') as empty:
        return {(x+i,y+j):palette[a if placed else b]
                for i in range(4 if number==402 else empty.width) for j in range(empty.height)
                if (a:=bg.getpixel((x+i,y+j)))!=(b:=empty.getpixel((i,j)))}

def body(x,y,depth):
    # Traje 28, mirando a la izquierda. Se excluyen la cabeza animada,
    # la parte oculta por el mostrador y las filas bajo la escena.
    cell=keeper['frames'][keeper['actions']['12']['3']['frames'][0]]
    expected={}
    with Image.open(assets/'sprites/0028.png') as sheet, Image.open(assets/f'masks/0030-{depth}.png') as mask:
        for pos,code in pixels(sheet,cell,x,y,255,True):
            if pos[1]<y-28 or pos[1]>=144 or mask.getpixel(pos):continue
            expected[pos]=palette[keeper['palette'][code]]
    assert len(expected)>300
    return expected

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def visible(name,expected,timeout=12):
        until=monotonic()+timeout
        best=0
        while monotonic()<until:
            png=canvas.screenshot()
            with Image.open(BytesIO(png)) as image:
                frame=image.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            n=sum(frame.getpixel(p)==rgb for p,rgb in expected.items())
            if n>best:
                best=n
                (root/f'build/salida-{name}.png').write_bytes(png)
            if n==len(expected):
                print(name,n,flush=True)
                return
        raise AssertionError((name,best,len(expected),errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    initial=state.copy()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['30','104','135']
    state[9]='378'
    state[64]='1'  # El tendero está fuera, sin seguimiento en la calle.
    state[67:71]=list('1234')  # Combinación de la caja fuerte ya generada.
    state[163:166]=['1','1','0']  # Puerta abierta y pala sin pagar.
    entrance=body(215,156,1)
    counter=body(289,135,2)
    menu=label('shovel',0,145,2)|label('browse',0,153,2)
    for reply in ('thief','repeatThief'):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(800)
        loaded=save()
        assert loaded[2]=='30' and loaded[64]=='1' and '@TRAIL' not in loaded,loaded
        assert loaded[163:166]==['1','1','0'] and loaded[9]=='378',loaded
        box=canvas.bounding_box()
        canvas.click(position={'x':75.5*box['width']/320,'y':109.5*box['height']/200})
        visible('aha',entrance|label('aha',215,156))
        visible(reply,entrance|label(reply,215,156))
        visible('paySingle',counter|label('paySingle',289,135))
        visible('menu',counter|menu)
        page.keyboard.press('Escape')
        page.wait_for_timeout(400)
        done=save()
        assert done and done[2]=='30' and done[64]=='0' and '@CAUGHT' in done,done
        assert done[9]==loaded[9] and done[164:166]==['1','0'],done
        state=done
        # Simular una nueva ausencia sin conservar el temporizador del mostrador.
        if '@BROWSE' in state:
            start=state.index('@BROWSE')
            del state[start:start+7]
        state[64]=state[163]='1'
    # LS 211. Confirmar que no se paga, el artículo reaparece y Guybrush
    # vuelve al mostrador antes de que el tendero permita otra elección.
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    for obj,slot,item,prompt,last in [(402,167,'sword','expected','waste'),(410,164,'shovel','putBack','afford')]:
        state=initial.copy()
        state[2:6]=['30','232','135','1']
        state[9]='70'
        state[slot]='1'
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(600)
        assert save()[slot:slot+2]==['1','0']
        page.keyboard.press('t')
        click(290,110)
        visible(item,label(item,0,145,2)|shelf(obj,False))
        page.keyboard.press('1')
        page.keyboard.press('Escape')
        visible('decline-'+item,label('decline',0,161,2))
        page.keyboard.press('3')
        click(30,40)
        visible(prompt,label(prompt,289,135))
        start=monotonic()
        click(30,40)
        visible(last,label(last,289,135),35)
        assert monotonic()-start>=(.8 if obj==402 else 8),'La reposición ha omitido el recorrido'
        click(30,40)
        visible('returned-'+item,label('browse',0,145,2)|shelf(obj,True))
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        done=save()
        assert done[2:6]==state[2:6] and done[9]=='70' and done[slot:slot+2]==['0','0'],done
        page.click('#load')
        page.wait_for_timeout(600)
        loaded=save()
        assert loaded[2:6]==done[2:6] and loaded[9]==done[9] and loaded[slot:slot+2]==['0','0'],loaded
        visible('restored-'+item,shelf(obj,True))
    assert not errors,errors
    browser.close()
