"""OC 932. La campanilla y el regreso del tendero tras visitar a Carla."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/tienda.json').read_bytes())
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0030.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
keeper=json.loads((assets/'animations/0028.json').read_bytes())

def width(line):
    return sum(glyphs[ch]['w'] for ch in line)

def label(key,x,y,ink=13):
    rows=[]
    for word in lines[key][0].split(' '):
        if not rows or width(rows[-1]+' '+word)>290:
            rows.append(word)
        else:
            rows[-1]+=' '+word
    if ink==13:y-=53+10*len(rows)
    expected={}
    with Image.open(assets/'fonts/1.png') as sheet:
        for line in rows:
            w=width(line)
            left=max(3,min(x-w//2,317-w)) if ink==13 else x
            for ch in line:
                g=glyphs[ch]
                for j in range(g['h']):
                    for i in range(g['w']):
                        if sheet.getpixel((g['u']+i,g['v']+j)):
                            expected[left+g['x']+i,y+g['y']+j]=palette[ink]
                left+=g['w']
            y+=10
    return expected

def body(x,y,depth,scale,flip):
    # Capa del cuerpo del traje 28, sin la cabeza que cambia al hablar.
    cell=keeper['frames'][keeper['actions']['12' if flip else '13']['3']['frames'][0]]
    w,h=(cell[key]*scale//255 for key in ('w','h'))
    left=x+int((-cell['x']-cell['w'] if flip else cell['x'])*scale/255)
    top=y+int(cell['y']*scale/255)
    expected={}
    with Image.open(assets/'sprites/0028.png') as sheet, Image.open(assets/f'masks/0030-{depth}.png') as mask:
        for j in range(h):
            for i in range(w):
                pos=left+i,top+j
                if pos[1]<y-28*scale//255 or mask.getpixel(pos):continue
                u=cell['u']+(w-i-1 if flip else i)*cell['w']//w
                v=cell['v']+j*cell['h']//h
                code=sheet.getpixel((u,v))
                if code:expected[pos]=palette[keeper['palette'][code]]
    assert len(expected)>100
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
                (root/f'build/campanilla-{name}.png').write_bytes(png)
            if n==len(expected):
                print(name,n,flush=True)
                return
        raise AssertionError((name,best,len(expected),errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['30','232','135']
    state[64]='1'
    state[67:71]=list('1234')  # Combinación de la caja fuerte ya generada.
    entrance=body(80,126,1,215,False)
    counter=body(289,135,2,255,True)
    menu=label('browse',13,190,11)
    for reply in ('neverFails','youAgain'):
        errand=reply=='youAgain'
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(800)
        loaded=save()
        assert loaded[2]=='30' and loaded[64]=='1' and '@TRAIL' not in loaded,loaded
        assert ('@ERRAND' in loaded)==errand and loaded[65]==str(int(errand)),loaded
        assert loaded[164]==loaded[167]=='0',loaded
        box=canvas.bounding_box()
        start=monotonic()
        canvas.click(position={'x':268.5*box['width']/320,'y':117.5*box['height']/200},button='right')
        visible(reply,entrance|label(reply,80,126))
        assert monotonic()-start>=1.35,'El tendero habló antes de la espera de 45 pasos'
        if errand:
            visible('masterSays',counter|label('masterSays',289,135))
        visible('ask',counter|label('ask',289,135))
        visible('menu',counter|menu)
        page.keyboard.press('Escape')
        page.wait_for_timeout(400)
        done=save()
        assert done and done[2]=='30' and done[64:66]==['0','1'],done
        assert '@ERRAND' not in done and done[9]==loaded[9],done
        if not errand:
            # Reutilizar la escena de ausencia sin el reloj de la tienda atendida.
            state[65]=done[65]
            state.append('@ERRAND')

    # LS 212. La primera frase espontánea con la semilla inicial es la del museo.
    # Guardar a mitad de frase permite detectar un reinicio de su duración.
    remark=counter|label('museum',289,135)
    visible('museum',remark,25)
    page.wait_for_timeout(900)
    def browse():
        record=save()
        assert record and record[2]=='30' and '@BROWSE' in record,record
        begin=record.index('@BROWSE')+1
        return record[begin:begin+6]
    before=browse()
    assert before[2:5]==['0','6','1'] and int(before[5])>0,before
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    visible('museum-restored',remark,2)
    restored=browse()
    assert restored[0]==before[0] and restored[2:5]==before[2:5],(before,restored)
    assert 0<int(restored[5])<=int(before[5]),(before,restored)
    assert int(before[1])-int(restored[1])==int(before[5])-int(restored[5]),(before,restored)
    print('Comentario guardado y recuperado',before,restored,flush=True)
    assert not errors,errors
    browser.close()
