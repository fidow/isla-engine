"""Recorrido desde la despedida de Elaine hasta el regreso al astillero."""
from color_vga import vga_image
import json
from pathlib import Path
from tipografia import speech_pattern
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
lines = json.loads((root/'game/dialogues/desenlace.json').read_bytes())


def speech(im, key, center, top):
    expected = speech_pattern(lines[key][0], center, top)
    assert expected and all(im.getpixel(p) == ((255,255,255) if k == 1 else (0,0,0))
                            for p, k in expected.items()), key


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1000, 'height': 800}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
        const direct=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                direct.call(this,window.meter);
            }
            return direct.call(this,destination,...args);
        };
        window.peak=()=>{
            if(!window.meter)return -1;
            const data=new Float32Array(window.meter.fftSize);
            window.meter.getFloatTimeDomainData(data);
            return Math.max(...data.map(x=>Math.abs(x)));
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    canvas = page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def tap(x, y):
        box = canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320, 'y':y*box['height']/200})
        page.wait_for_timeout(300)
    def snap(name, menu=False, debug=False):
        page.wait_for_timeout(300)
        path = root/'build'/f'debug-{name}.png'
        canvas.screenshot(path=path)
        with Image.open(path) as raw:
            frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
            assert (frame.getpixel((4,42))==(8,16,32))==menu, name
            assert any(frame.getpixel((271,y))==(16,24,48) for y in (3,192))==debug, name
            return frame
    def crop(im,rect):return im.crop(rect).tobytes()


    def shot(name,ms=0):
        page.wait_for_timeout(ms)
        return snap('final-'+name,debug=True)
    def jump(n):
        key('F8')
        tap(27,162)
        snap('final-menu',menu=True)
        key(str(n))
    def check(im,room,x=0):
        with Image.open(root/'assets/backgrounds'/f'{room:04}.png') as art:
            ref=vga_image(art.convert('RGB')).crop((x,0,x+320,144))
            assert crop(im,(4,15,37,48))==crop(ref,(4,15,37,48)),room
    jump(1)
    check(shot('altar'),45)
    key('1')
    speech(shot('replica-hablada'), 'duel0907', 136, 52)
    key('Escape')
    full=shot('replicas')
    key('6')
    key('Escape')
    short=shot('cinco')
    assert crop(short,(0,144,320,200))!=crop(full,(0,144,320,200))
    page.click('#save')
    key('r')
    page.click('#load')
    restored=shot('carga')
    assert crop(restored,(0,144,320,200))==crop(short,(0,144,320,200))
    key('5')
    key('Escape')
    key('4')
    key('Escape')
    check(shot('mapa',540),85)
    key('Escape')
    shot('choque',920)
    check(shot('stan',3900),59,120)
    key('Escape')
    key('Escape')
    key('Escape')
    shot('maquina',500)
    tap(100,85)
    ready=shot('suelo',1400)
    # F8 usa un guardado en memoria separado del de la partida normal.
    pile=(136,96,160,104)
    page.click('#save')
    key('p')
    tap(146,100)
    picked=shot('doblones')
    assert crop(ready,pile)!=crop(picked,pile)
    page.click('#load')
    assert crop(shot('doblones-restaurados'),pile)==crop(ready,pile)
    key('p')
    tap(146,100)
    page.click('#save')
    page.click('#load')
    assert crop(shot('doblones-cobrados'),pile)==crop(picked,pile)
    key('p')
    tap(151,107)
    held=shot('cerveza')
    assert crop(ready,(144,104,160,112))!=crop(held,(144,104,160,112))
    key('u')
    tap(170,157)
    tap(117,91)
    # SC 129. La segunda pasada empieza al caer el último rótulo.
    # No avanzar los textos, solo la frase de dos páginas retiene al guion.
    points=speech_pattern(lines['foam006D'][0],123,24)
    assert points
    for moment in ('espuma','repeticion'):
        for _ in range(26):
            frame=shot(moment)
            if all(frame.getpixel(p)==((85,255,255) if v==1 else (0,0,0))
                   for p,v in points.items()):break
        else:raise AssertionError(moment)
        page.wait_for_function('window.peak()===0',timeout=2000)
        page.wait_for_function('window.peak()>0.001',timeout=12500)
        print('Estallido',moment,page.evaluate('window.peak()'),flush=True)
        page.wait_for_timeout(500)
        page.wait_for_function('window.peak()===0',timeout=6000)
    check(shot('aerea',1700),85)
    shot('cielo',6200)
    def wait_prompt(label,rows):
        for _ in range(40):
            frame=shot(label,250)
            # PortraitLights::menu dibuja directamente sobre el retrato.
            # Cada opción empieza en verde o en amarillo si está seleccionada.
            ink={(0,170,0),(255,255,85)}
            if all(sum(p in ink for p in frame.crop((0,y,310,y+9)).getdata())>20 for y in rows):
                check(frame,89)
                return
            key('Escape')
        raise AssertionError(label)
    wait_prompt('elaine',(171,181))
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso' && window.peak()>0.001",timeout=6000)
    key('2')
    portrait=shot('respuesta-retrato')
    assert portrait.getpixel((271,192))==(16,24,48)
    speech(portrait, 'end0263', 220, 8)
    key('Escape')
    shot('stan-agua',850)
    wait_prompt('leccion',(161,181,191))
    key('3')
    key('Escape')
    title=shot('creditos',1300)
    assert len(set(title.crop((0,76,320,110)).getdata()))>1
    key('Escape')
    key('Escape')
    shot('creditos2')
    for _ in range(14):key('Escape')
    final=shot('fin')
    if len(set(final.crop((0,80,320,120)).getdata()))==1:final=shot('fin',1200)
    assert len(set(final.crop((0,80,320,120)).getdata()))>1
    assert not errors,errors
    browser.close()
    print('OK réplicas, mapa, astillero, cerveza, epílogo y créditos')
