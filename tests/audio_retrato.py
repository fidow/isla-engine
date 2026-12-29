"""Música de Elaine en el retrato, cambio de pista y reloj al silenciar."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels

root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/desenlace.json').read_bytes())
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')
# SC 140 vuelve a consultar AD 117 cada tres pasos. La traza original
# de research/partituras_ad.py termina en la muestra 2.481.095.
loop=1689

def letters(key,menu=False):
    if not menu:return speech_pixels(lines[key][0],92,8)
    row=[glyphs[c] for c in lines[key][0] if c in glyphs]
    x,y=0,181
    points=[]
    for g in row:
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return points

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""
        const connect=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                meter.fftSize=4096;
                meter.smoothingTimeConstant=0;
                connect.call(this,meter);
            }
            return connect.call(this,destination,...args);
        };
        window.measure=ms=>new Promise(resolve=>{
            const wave=new Float32Array(meter.fftSize);
            const spectrum=new Float32Array(meter.frequencyBinCount);
            // AD 118 abre con A0=ABh, B0=22h y portadora x2.
            const bin=Math.round(64.77*meter.fftSize/meter.context.sampleRate);
            let peak=0,bass=0;
            const timer=setInterval(()=>{
                meter.getFloatTimeDomainData(wave);
                for(const v of wave)peak=Math.max(peak,Math.abs(v));
                meter.getFloatFrequencyData(spectrum);
                const side=Math.max(spectrum[bin-3],spectrum[bin+3]);
                if(spectrum[bin]>-45 && spectrum[bin]>side+8)bass++;
            },20);
            setTimeout(()=>{clearInterval(timer);resolve({peak,bass});},ms);
        });
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def tap(x,y):
        box=canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320,'y':y*box['height']/200})
        page.wait_for_timeout(220)
    def wait_text(name,menu=False):
        pixels=letters(name,menu)
        colors=((0,170,0),(255,255,85)) if menu else ((255,85,255),)
        # Desde la cerveza todavía se muestran el disparo, el mapa, el cielo
        # y el reencuentro. Con varios Chromium la escena puede superar 50 s.
        until=monotonic()+(120 if name=='end00AA' else 50)
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if all(frame.getpixel(p) in colors for p in pixels):return
            # Escape borra la cola de diálogo. Un toque avanza una sola página.
            tap(90,90)
        raise AssertionError((name,errors))
    def status(text):
        page.wait_for_function("s=>document.querySelector('#audio').textContent===s",
                               arg=text,timeout=4000)
    def measure(label,ms=850,silent=False):
        assert page.evaluate('window.meter.context.state')=='running'
        data=page.evaluate('ms=>window.measure(ms)',ms)
        print(label,data,flush=True)
        assert (data['peak']==0 if silent else data['peak']>.0001),errors
        return data
    key('F8')
    tap(27,162)
    key('6')
    key('u')
    tap(190,163)
    tap(117,91)
    wait_text('end00AA')
    status('Sin música en esta escena')
    wait_text('end0110')
    status('Música en curso')
    measure('AD 117 durante end0110')
    wait_text('end0263',menu=True)
    # F8 usa un guardado temporal independiente. El reloj exacto se prueba en debug.cpp.
    before=page.evaluate("localStorage.getItem('isla.coast.save')")
    page.click('#music')
    status('Audio silenciado')
    page.wait_for_timeout(400)
    measure('Silencio',silent=True)
    page.click('#music')
    status('Música en curso')
    measure('AD 117 reanudada')
    # Dejar que la pista termine sin modificar la partida del jugador.
    page.wait_for_timeout((loop//30+3)*1000)
    status('Música en curso')
    measure('AD 118 en el menú')
    page.click('#save')
    key('2')
    wait_text('end059D',menu=True)
    measure('AD 118 en la lección')
    page.click('#load')
    wait_text('end0263',menu=True)
    status('Música en curso')
    measure('AD 118 tras cargar')
    assert page.evaluate("localStorage.getItem('isla.coast.save')")==before
    assert not errors,errors
    browser.close()
