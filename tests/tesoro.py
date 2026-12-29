"""Sala 64. Excavar con la pala y recibir la camiseta con y sin Escape."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/tesoro.json').read_bytes())
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0064.json').read_bytes())]

def speech(label,x,y):
    return {p:palette[15 if ink==1 else 0] for p,ink in speech_pattern(label,x,y).items()}

def text(label,x,y,color,center=True,font=1):
    glyphs=json.loads((assets/f'fonts/{font}.json').read_bytes())['glyphs']
    if center:
        width=sum(glyphs[ch]['w'] for ch in label)
        x-=(width+1)//2
    expected={}
    with Image.open(assets/f'fonts/{font}.png') as atlas:
        for ch in label:
            g=glyphs[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    ink=atlas.getpixel((g['u']+i,g['v']+j))
                    if ink:
                        expected[x+g['x']+i,y+g['y']+j]=palette[0 if font==4 and ink==2 else color]
            x+=g['w']
    return expected

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""
        const connect=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                connect.call(this,window.meter);
                const samples=new Float32Array(window.meter.fftSize);
                window.peak=0;
                setInterval(()=>{
                    window.meter.getFloatTimeDomainData(samples);
                    for(const s of samples)window.peak=Math.max(window.peak,Math.abs(s));
                },15);
            }
            return connect.call(this,destination,...args);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def visible(name,expected,timeout=5):
        until=monotonic()+timeout
        while monotonic()<until:
            png=canvas.screenshot()
            with Image.open(BytesIO(png)) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if all(frame.getpixel(p)==rgb for p,rgb in expected.items()):
                (root/f'build/tesoro-{name}.png').write_bytes(png)
                return
            page.wait_for_timeout(120)
        (root/'build/tesoro-error.png').write_bytes(png)
        raise AssertionError((name,errors))

    def silence():
        assert page.evaluate('window.meter.context.state')=='running'
        page.evaluate('window.peak=0')
        page.wait_for_timeout(250)
        assert page.evaluate('window.peak')==0,errors

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['64','392','108']
    state[7]='1'
    state[164:166]=['1','1']  # Pala en el inventario y pagada.
    # En la franja 30 la cámara sigue en cero. La 31 inicia el seguimiento.
    probe=state.copy()
    probe[3:5]=['160','110']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(probe)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    def frame(x,left):
        until=monotonic()+6
        while monotonic()<until:
            page.wait_for_timeout(200)
            result=save()
            if result and result[3]==str(x) and '@FOLLOW' in result:
                index=result.index('@FOLLOW')
                if result[index+1:index+4]==[str(left),'0','0']:return
        raise AssertionError((x,left,result))
    frame(160,0)
    click(247,110)
    frame(247,0)
    click(248,110)
    frame(248,88)
    page.click('#load')
    page.wait_for_timeout(800)
    frame(248,88)
    print('Seguimiento del tesoro en X 247, X 248 y recarga',flush=True)
    # Identificar la franja del barrido sin depender del tiempo que tarde Chromium.
    with Image.open(assets/'backgrounds/0064.png') as background:
        background.putpalette(bytes(channel for rgb in palette for channel in rgb))
        view=background.convert('RGB')
        strips={view.crop((left,40,left+120,60)).tobytes():left for left in range(0,177,8)}
        assert len(strips)==23
    def during_pan():
        deadline=monotonic()+10
        while monotonic()<deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                image=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
            left=strips.get(image.crop((0,40,120,60)).tobytes())
            if left is not None and 56<=left<=136:
                page.keyboard.press('Escape')
                page.wait_for_timeout(120)
                page.keyboard.press('Escape')
                print('Escape durante el barrido en',left,flush=True)
                return
        raise AssertionError('No se detectó una franja intermedia del tesoro')
    for skip in ('', 'cartela', 'barrido', 'centrada'):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(900)
        loaded=save()
        assert loaded[2:5]==state[2:5] and loaded[170]==loaded[198]=='0',loaded
        visible('pala',text('pala',261,171,11,False))
        silence()
        click(270,175)
        click(392-176,110)
        visible('intro',speech(lines['quick'][0],216,28))
        click(30,25)
        assert not save(),'Se permitió guardar durante la excavación'
        if skip=='centrada':
            page.keyboard.press('Escape')
        elif skip=='barrido':
            during_pan()
        elif skip=='cartela':
            visible('primer-rotulo',text(lines['later'][0],160,8,10,font=4),15)
            page.keyboard.press('Escape')
        else:
            visible('hallazgo',speech(lines['shirt'][0],219,60),30)
            visible('rotulo',text(lines['muchLater'][0],160,8,10,font=4),30)
            click(30,25)
        # El traje 43 asigna dos efectos pero no contiene marcas 78h.
        visible(skip or 'premio',text('camiseta',261,189,11,False),8)
        assert page.evaluate('window.peak')==0,errors
        done=save()
        assert done[2]=='64' and done[170]=='1' and done[198]=='2',done
        assert done[done.index('@FOLLOW')+1]=='176',done
        click(270,193)
        page.wait_for_timeout(200)
        assert not save(),'La camiseta no abrió su descripción'
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert save()[170]=='1'
    assert not errors,errors
    browser.close()
