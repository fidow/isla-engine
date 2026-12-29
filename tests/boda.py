"""Recorrido de la cuarta parte desde el muelle hasta el altar."""
from color_vga import vga_image
import json
from pathlib import Path
from tipografia import speech_pattern
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
lines = json.loads((root/'game/dialogues/boda.json').read_bytes())


def spoken(frame, key, center, top, color):
    for line in lines[key]:
        pixels = speech_pattern(line, center, top)
        if pixels and all(frame.getpixel(p) == (color if k == 1 else (0,0,0))
                          for p, k in pixels.items()):
            return line
    raise AssertionError((key, center, top, color))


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
            assert (frame.getpixel((271,3))==(16,24,48))==debug, name
            return frame
    def crop(im,rect):return im.crop(rect).tobytes()

    key('F8')
    tap(85,160)
    snap('boda-menu',menu=True)
    key('1')
    def view(label,ms=0):
        page.wait_for_timeout(ms)
        return snap('boda-'+label,debug=True)
    def prompt(label,ms=0):
        im=view(label,ms)
        assert len(set(im.crop((0,145,300,169)).getdata()))>1,label
        return im
    dock=view('muelle')
    tap(4,92)
    redirect=view('izquierda',2250)
    spoken(redirect, 'left000D', 130, 50, (255,255,255))
    key('Escape')
    page.wait_for_timeout(4050)
    key('Escape')
    first=prompt('pirata')
    key('1')
    key('Escape')
    view('botella',1250)
    page.wait_for_timeout(6000)
    key('Escape')
    clear=view('libre')
    assert crop(clear,(208,120,256,136))!=crop(dock,(208,120,256,136))
    page.click('#save')
    key('r')
    page.click('#load')
    view('recarga')
    tap(314,101)
    street=view('calle',3500)
    # Desde la misma partida se puede usar directamente la botella o conversar.
    page.click('#save')
    key('u')
    tap(190,164)
    bottle=view('seltz')
    # La elección aparece en la orden de encima de los verbos.
    # La botella conserva su nombre y su color dentro de la bolsa.
    assert crop(street,(176,160,296,168))==crop(bottle,(176,160,296,168))
    assert crop(street,(0,144,320,152))!=crop(bottle,(0,144,320,152))
    assert list(bottle.crop((0,144,320,152)).getdata()).count((0,170,170))>120
    tap(80,110)
    view('rociando',1620)
    page.wait_for_timeout(5700)
    key('Escape')
    direct=view('sin-invitacion')
    page.click('#load')
    restored=view('con-invitacion')
    assert crop(street,(10,30,70,130))==crop(restored,(10,30,70,130))
    assert crop(street,(165,162,300,171))==crop(restored,(165,162,300,171))
    tap(80,100)
    # LS 211. El trayecto al invitado lleva 25 ciclos. La pregunta
    # aparece después del saludo. Esperar al menú si el navegador va lento.
    page.wait_for_timeout(3300)
    key('Escape')
    for _ in range(24):
        question=view('invitacion')
        if len(set(question.crop((0,145,300,169)).getdata()))>1:break
    else:raise AssertionError('No apareció la pregunta de la invitación')
    for i,k in enumerate('112121'):
        key(k)
        key('Escape')
        if i<5:prompt('pregunta'+str(i))
    page.wait_for_timeout(5900)
    key('Escape')
    free=view('arco')
    # La conversación y el uso directo dejan la calle libre en el mismo encuadre.
    assert crop(direct,(70,81,120,128))==crop(free,(70,81,120,128))
    assert crop(direct,(157,162,300,171))==crop(free,(157,162,300,171))
    tap(4,77)  # Centro 320. El arco 459 está en el borde de la pantalla.
    high=view('alta',8100)
    assert crop(high,(10,30,260,90))!=crop(free,(10,30,260,90))
    key('o')
    tap(64,92)
    view('puerta',5000)
    tap(160,94)
    church=view('iglesia',2600)
    spoken(church, 'church004A', 159, 40, (0,170,0))
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso' && window.peak()>0.001",timeout=6000)
    key('Escape')
    prompt('votos')
    key('4')
    key('Escape')
    page.wait_for_timeout(2750)
    key('Escape')
    prompt('altar')
    key('1')
    page.wait_for_timeout(8000)
    view('aparicion',2300)
    key('Escape')
    governor=view("gobernadora")
    for y in (145,153,161):
        assert len(set(governor.crop((0,y,224,y+8)).getdata()))>1, y
    murmuring=view("balbuceo",1450)
    first_line=spoken(governor, 'altar0573', 178, 52, (85,255,255))
    assert first_line!=spoken(murmuring, 'altar0573', 178, 52, (85,255,255))
    assert crop(governor,(0,145,240,169))==crop(murmuring,(0,145,240,169))
    key('1')
    key('Escape')
    quiet=view('sin-balbuceo')
    assert crop(governor,(0,153,240,169))==crop(quiet,(0,145,240,161))
    with Image.open(root/'assets/backgrounds/0045.png') as altar:
        assert crop(quiet,(140,52,216,62))==crop(vga_image(altar.convert('RGB')),(140,52,216,62))
    for k in "11":
        key(k)
        key("Escape")
    key("Escape")
    done=view('final')
    page.click('#save')
    key('r')
    page.click('#load')
    restored=view('restaurada')
    assert crop(governor,(208,67,234,121))!=crop(done,(208,67,234,121))
    # La cabeza de LeChuck sigue animada tras restaurar la partida.
    for rect in [(5,18,160,142),(160,18,197,72),(160,106,197,142),(197,18,310,142)]:
        assert crop(restored,rect)==crop(done,rect),rect
    for label,key in [('alta','0034'),('iglesia','0078'),('altar','0045')]:
        with Image.open(root/'assets/backgrounds'/f'{key}.png') as im, Image.open(root/'build'/f'debug-boda-{label}.png') as raw:
            reference=vga_image(im.convert('RGB')).crop((im.width-320,0,im.width,144))
            actual=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
            # El texto de LS 201 empieza en y=40. Contrastar el fondo superior.
            rect=(5,12,100,38) if label=="iglesia" else (5,18,55,67)
            assert crop(actual,rect)==crop(reference,rect),label
    assert not errors,errors
    browser.close()
    print('OK muelle, calles, invitación, iglesia y altar')
