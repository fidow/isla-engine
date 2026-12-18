"""SC 140. Mide el inicio de la reunión, el regreso al muelle y la salida al mirador."""
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')
line=json.loads((root/'game/dialogues/muelle.json').read_bytes())['ohGovernor'][0]
x=160-sum(glyphs[c]['w'] for c in line)//2
ink=[]
for char in line:
    g=glyphs[char]
    for j in range(g['h']):
        for i in range(g['w']):
            if atlas.getpixel((g['u']+i,g['v']+j)):
                ink.append((x+g['x']+i,63+g['y']+j))
    x+=g['w']

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""
        const direct=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                direct.call(this,window.meter);
            }
            return direct.call(this,destination,...args);
        };
        window.measure=ms=>new Promise(resolve=>{
            const samples=new Float32Array(window.meter.fftSize);
            let peak=0;
            const timer=setInterval(()=>{
                window.meter.getFloatTimeDomainData(samples);
                for(const s of samples)peak=Math.max(peak,Math.abs(s));
            },15);
            setTimeout(()=>{clearInterval(timer);resolve(peak);},ms);
        });
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def room(number):
        until=monotonic()+(25 if number==38 else 12)
        while monotonic()<until:
            page.wait_for_timeout(250)
            saved=save()
            if saved[2]==str(number):return saved
        raise AssertionError((number,saved[:6],errors))
    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(350)
    def audio(label,playing):
        expected='Música en curso' if playing else 'Sin música en esta escena'
        page.wait_for_function("s=>document.querySelector('#audio').textContent===s",arg=expected,timeout=5000)
        page.wait_for_timeout(300)
        assert page.evaluate('window.meter.context.state')=='running'
        peak=page.evaluate('window.measure(1100)')
        print(label,peak,flush=True)
        assert (peak>.0001 if playing else peak==0),errors
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Vestíbulo con el ídolo, después de la conversación con la gobernadora.
    state[2:5]=['53','114','108']
    state[7]=state[119]=state[121]='1'
    state[108]='2'
    state[109:119]='1111010101'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    room(53)
    press('o')
    click(87,66)
    page.wait_for_timeout(5400)
    press('1')
    for _ in range(3):press('Escape')
    page.wait_for_timeout(600)
    press('p')
    click(126,120)
    page.wait_for_timeout(4700)
    page.wait_for_function('!!window.meter',timeout=5000)
    audio('Antes de la declaración',False)
    # Avanzar las páginas de una en una hasta reconocer la frase, independientemente
    # de cuántas hayan expirado mientras los protagonistas se acercaban.
    for _ in range(26):
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if all(min(frame.getpixel(p))>220 for p in ink):break
        click(80,40)
        page.wait_for_timeout(80)
    else:
        frame.save(root/'build/audio-muelle-error.png')
        raise AssertionError(('No aparece ohGovernor',errors))
    audio('Oh, Gobernadora',True)
    press('Escape')
    click(5,120)
    dock=room(33)
    assert 'PIER' in dock and int(dock[dock.index('PIER')+1])>0,dock
    audio('Muelle',True)
    click(15,75)
    lookout=room(38)
    assert 'PIER' not in lookout
    audio('Mirador',False)
    assert not errors,errors
    browser.close()
    print('OK música durante la reunión y en el muelle, silencio tras salir')
