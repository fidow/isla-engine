"""SC 140. Mide el inicio de la reunión, el regreso al muelle y la salida al mirador."""
from color_vga import vga_bytes
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels

root=Path(__file__).resolve().parents[1]
book=json.loads((root/'game/dialogues/muelle.json').read_bytes())
# LS 201, 040C. El protagonista se sitúa a 250 píxeles de Elaine, en X=290.
ink=speech_pixels(book['ohGovernor'][0],240,41)
reply=speech_pixels(book['cared'][0],80,41)
pink=tuple(vga_bytes(json.loads((root/'assets/palettes/0083.json').read_bytes())[13]))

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
    page.add_style_tag(content='canvas {width:960px!important;height:600px!important}')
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
    deadline=monotonic()+50
    while monotonic()<deadline:
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if all(min(frame.getpixel(p))>220 for p in ink):break
        # Un clic a ciegas durante los seis ciclos de marcha podría alcanzar
        # la frase siguiente. Esperar al arranque de SC 140 sin nuevos clics.
        if all(frame.getpixel(p)==pink for p in reply):
            page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso'",timeout=9000)
        elif page.locator('#audio').text_content()!='Música en curso':
            click(80,40)
        page.wait_for_timeout(80)
    else:
        frame.save(root/'build/audio-muelle-error.png')
        raise AssertionError(('No aparece ohGovernor',errors))
    audio('Oh, Gobernadora',True)
    press('Escape')
    click(5,120)
    dock=room(33)
    def cue(state):
        index=state.index('PIER')
        assert state[index+2]=='@CUE',state
        song,tick=int(state[index+1]),int(state[index+3])
        assert song==(117 if tick<1689 else 118),state
        return song,tick
    _,first=cue(dock)
    audio('Muelle',True)
    page.click('#music')
    page.wait_for_function("document.querySelector('#audio').textContent==='Audio silenciado'")
    page.wait_for_timeout(500)
    muted=cue(save())[1]
    page.wait_for_timeout(600)
    advancing=cue(save())[1]
    assert first<muted<advancing,(first,muted,advancing)
    page.click('#music')
    audio('Muelle tras M',True)
    song,before=cue(save())
    assert advancing<before
    page.click('#load')
    page.wait_for_timeout(200)
    restored,after=cue(save())
    base=0 if song==117 else 1689
    assert song==restored and base<=after<min(base+60,before),(song,before,restored,after)
    print('Muelle, reloj antes, durante M, después y tras cargar',first,muted,advancing,before,after,flush=True)
    audio('Muelle tras cargar',True)
    click(15,75)
    lookout=room(38)
    assert 'PIER' not in lookout
    audio('Mirador',False)
    assert not errors,errors
    browser.close()
    print('OK música durante la reunión y en el muelle, silencio tras salir')
