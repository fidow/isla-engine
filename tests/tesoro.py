"""Sala 64. Excavar con la pala y recibir la camiseta con y sin Escape."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/tesoro.json').read_bytes())
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0064.json').read_bytes())]

def text(label,x,y,color,center=True,font=1):
    glyphs=json.loads((assets/f'fonts/{font}.json').read_bytes())['glyphs']
    if center:
        width=sum(glyphs[ch]['w'] for ch in label)
        x=max(3,min(x-width//2,317-width))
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

    def sound(number):
        page.wait_for_function('window.peak>.0001',timeout=5000)
        print('Efecto',number,page.evaluate('window.peak'),flush=True)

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
    for skip in (False,True):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(900)
        loaded=save()
        assert loaded[2:5]==state[2:5] and loaded[170]==loaded[198]=='0',loaded
        visible('pala',text('pala',261,171,11,False))
        silence()
        click(270,175)
        click(392-176,110)
        visible('intro',text(lines['quick'][0],216,44,15))
        click(30,25)
        sound(59)
        assert not save(),'Se permitió guardar durante la excavación'
        if skip:
            visible('primer-rotulo',text(lines['later'][0],160,55,10,font=4),15)
            page.keyboard.press('Escape')
        else:
            visible('hallazgo',text(lines['shirt'][0],219,76,15),30)
            visible('rotulo',text(lines['muchLater'][0],160,55,10,font=4),30)
            click(30,25)
        # Los 22 ciclos de regreso de la cámara separan el ruido de la
        # excavación del golpe final, también al saltar el primer rótulo.
        page.wait_for_timeout(400)
        silence()
        sound(60)
        visible('salto' if skip else 'premio',text('camiseta',261,189,11,False),8)
        done=save()
        assert done[2]=='64' and done[170]=='1' and done[198]=='2',done
        click(270,193)
        page.wait_for_timeout(200)
        assert not save(),'La camiseta no abrió su descripción'
        page.keyboard.press('Escape')
        page.wait_for_timeout(300)
        assert save()[170]=='1'
    assert not errors,errors
    browser.close()
