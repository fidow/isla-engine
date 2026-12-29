"""OC 932. La campanilla y el regreso del tendero tras visitar a Carla."""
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

def width(line):
    return sum(glyphs[ch]['w'] for ch in line)

def label(key,x,y,ink=13):
    if ink==13:
        pattern=speech_pattern(lines[key][0],min(240,max(80,x)),max(1,y-80))
        return {p:palette[ink if value==1 else 0] for p,value in pattern.items()}
    rows=[]
    for word in lines[key][0].split(' '):
        if not rows or width(rows[-1]+' '+word)>290:
            rows.append(word)
        else:
            rows[-1]+=' '+word
    expected={}
    with Image.open(assets/'fonts/1.png') as sheet:
        for line in rows:
            left=x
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
    expected={}
    with Image.open(assets/'sprites/0028.png') as sheet, Image.open(assets/f'masks/0030-{depth}.png') as mask:
        for pos,code in pixels(sheet,cell,x,y,scale,flip):
            if pos[1]<y-28*scale//255 or mask.getpixel(pos):continue
            expected[pos]=palette[keeper['palette'][code]]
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
    menu=label('browse',0,145,2)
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
        assert monotonic()-start>=1.5,'El tendero habló antes de la espera de 51 pasos'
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

    # LS 212 comparte los dos registros de azar con SC 156. La espera
    # hasta la campanilla varía entre navegadores y puede cambiar la frase.
    cues=('sale','hurry','steal','faster','buy','museum','time','comeOn',
          'think','shelter','asleep','help','bargain')
    def browse(record=None):
        if record is None:record=save()
        assert record and record[2]=='30' and '@BROWSE' in record and '@AFTERBELL' in record,record
        begin=record.index('@BROWSE')+1
        return record[begin:begin+6]
    until=monotonic()+25
    while monotonic()<until:
        page.wait_for_timeout(250)
        first=browse()
        if first[3]!='0':
            break
    assert 1<=int(first[3])<=len(cues) and first[3]!='3',first
    cue=cues[int(first[3])-1]
    remark=counter|label(cue,289,135)
    # Guardar durante la frase antes de esperar a la captura de Chromium.
    page.wait_for_timeout(200)
    before=browse()
    assert before[2:5]==['0',first[3],str(len(lines[cue]))] and 0<int(before[5])<int(first[5]),before
    visible(cue,remark,2)
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    # Pulsar ambos botones en el mismo turno del navegador. Los cuadros
    # de espera de la captura no se descuentan del reloj restaurado.
    restored=browse(page.evaluate("""()=>{
        document.querySelector('#load').click();
        localStorage.removeItem('isla.coast.save');
        document.querySelector('#save').click();
        return localStorage.getItem('isla.coast.save')||'';
    }""").split())
    assert restored==before,(before,restored)
    page.wait_for_timeout(120)
    later=browse()
    assert later[2:5]==before[2:5] and 0<int(later[5])<int(restored[5]),(before,later)
    assert int(before[1])-int(later[1])==int(before[5])-int(later[5]),(before,later)
    visible(cue+'-restored',remark,2)
    print('Comentario guardado y recuperado',before,restored,flush=True)
    assert not errors,errors
    browser.close()
