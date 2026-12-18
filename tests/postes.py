"""Sala 48. Paleta opcional del cable y órdenes sobre el poste después de cargar."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0048.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')

def label(text,x,y,color):
    points=[]
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    rgb=palette[color] if isinstance(color,int) else color
    return lambda im:all(im.getpixel(p)==rgb for p in points)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""
        const connect=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                connect.call(this,window.meter);
                const samples=new Float32Array(window.meter.fftSize);
                window.peak=0;window.audible=0;
                setInterval(()=>{
                    window.meter.getFloatTimeDomainData(samples);
                    let level=0;
                    for(const s of samples)level=Math.max(level,Math.abs(s));
                    window.peak=Math.max(window.peak,level);
                    if(level>.0001)++window.audible;
                },15);
            }
            return connect.call(this,destination,...args);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def silence():
        page.evaluate('window.peak=0;window.audible=0')
        page.wait_for_timeout(170)
        assert page.evaluate('window.meter.context.state')=='running'
        assert page.evaluate('window.peak')==0,errors

    def cable_audio():
        peak,samples=page.evaluate('[window.peak,window.audible]')
        print('Pico y ventanas con sonido durante el cruce',peak,samples,flush=True)
        assert .0001<peak<1 and samples>40

    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(button=button,position={
            'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def key(code):
        page.keyboard.press(code)
        page.wait_for_timeout(200)

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def palette_test():
        # F8 Mêlée → mapa de la isla. El inventario temporal permite activar LS 200.
        key('F8')
        key('5')
        key('i')
        key('1')
        key('F8')
        click(216,24)
        deadline=monotonic()+15
        while monotonic()<deadline:
            if label('100 doblones',157,153,11)(frame()):break
        else:raise AssertionError(('Llegada a la costa',errors))
        key('q')

        def highlight(color):
            box=canvas.bounding_box()
            canvas.hover(position={'x':182*box['width']/320,'y':155*box['height']/200})
            page.wait_for_timeout(120)
            matches=label('100 doblones',176,152,color)
            # El índice 13 alterna entre rojo y amarillo cada seis pasos en modo 14.
            # La fila activa debe conservar el rojo durante ambas fases del cable.
            for _ in range(6):
                assert matches(frame()),('Resaltado de inventario',color,errors)
                page.wait_for_timeout(45)

        highlight(13)
        key('F10')
        highlight((255,85,85))
        key('F10')
        highlight(13)
        for active in (True,False):
            key('F8')
            key('i')
            for current in (not active,active):
                if current==active:key('7')
                panel=frame()
                assert label('Paleta del cable (modo 14)',36,157,15)(panel)
                assert label('Apagar' if current else 'Encender',242,157,11 if current else 14)(panel)
            key('F8')
            highlight(12 if active else 13)
        print('OK paleta del cable y resaltado 13 → 12 → 13',flush=True)

    def check(x,y,perched,far,door=0,facing=None,returned=0):
        # No aceptar una partida anterior mientras el motor impide guardar
        # durante la subida, el cruce, el descenso o la caminata.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(250)
            saved=save()
            if saved:break
        else:raise AssertionError((x,y,errors))
        assert saved[2:5]==['48',str(x),str(y)],saved
        if facing is not None:assert saved[5]==str(facing),saved
        assert saved[28]==str(perched) and saved[72]=='1',saved
        assert saved[82:85]==[str(far),str(returned),str(door)],saved
        print('Posición',saved[3:5],'en poste',saved[28],'orilla y puerta',saved[82:85],flush=True)

    palette_test()
    page.reload()
    page.wait_for_selector('#save:enabled',timeout=60000)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Mismo progreso que en meathook.py tras la visión, antes de cruzar.
    state[2:5]=['48','264','129']
    state[7]=state[8]='1'
    state[72:82]='1001011002'
    state[107]='1'
    state[108]='2'
    state[109:119]='1111010101'
    state[119]=state[121]='1'
    state[128]=state[131]='1'
    state[146:151]=['65535','65535','0','4','0']
    state[151]='1'
    state[157:162]=['1']*5
    state[164:166]=['1','1']
    state[167:169]=['1','1']
    state[170]='1'
    state[196:199]=['2','2','2']
    state[201]='3'
    state[205]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    check(264,129,0,0)
    click(264,96)  # Poste 599.
    check(248,73,1,0)
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(800)
    check(248,73,1,0)
    def look(x,y):
        page.keyboard.press('l')
        click(x,y)
        page.wait_for_timeout(450)
        page.keyboard.press('Escape')

    look(264,96)
    check(248,73,1,0,facing=1)
    click(196,109)
    check(248,73,1,0)
    click(196,135)
    check(196,135,0,0)

    silence()
    click(17,192)  # Pollo con polea.
    click(234,28)
    check(153,51,1,1)
    cable_audio()
    look(155,62)
    check(153,51,1,1,facing=2)
    click(132,55)
    check(153,51,1,1)
    far_save=page.evaluate("localStorage.getItem('isla.coast.save')")
    # Un solo clic en la casa 606 debe bajar al jugador y abrir la puerta 596.
    click(220,32,'right')
    check(240,52,0,1,1)
    # Restaurar el extremo de la casa y recorrer los seis tramos en sentido contrario.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",far_save)
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(800)
    check(153,51,1,1)
    silence()
    click(17,192)
    click(173,51)
    check(248,73,1,0,returned=1)
    cable_audio()
    assert not errors,errors
    browser.close()
