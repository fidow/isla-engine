"""Parte II. Embarque, título sin saltar, bandera y narración de la travesía."""
from color_vga import vga_bytes
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

assets = Path(__file__).resolve().parents[1] / 'assets'


def data(name):
    return json.loads((assets / name).read_bytes())


def background(room):
    palette = [vga_bytes(c) for c in data(f'palettes/{room}.json')]
    with Image.open(assets / f'backgrounds/{room}.png') as art:
        return Image.frombytes('RGB', art.size, b''.join(palette[p] for p in art.tobytes()))


def signature(image):
    value = 2166136261
    for r, g, b in image.getdata():
        value = ((value ^ (r << 16 | g << 8 | b)) * 16777619) & 0xffffffff
    return value


sea = background('0087')
colors = [tuple(vga_bytes(c)) for c in data('palettes/0087.json')]
# Fin de AD 105 medido por research/partituras_ad.py en el controlador.
duration = 1000 * 405037 / 44100


def flags():
    costume = data('animations/0049.json')
    with Image.open(assets / 'sprites/0049.png') as sheet:
        for index in (3, 4, 5, 6, 1):
            image = sea.copy()
            c = costume['frames'][index]
            for j in range(c['h']):
                for i in range(c['w']):
                    p = sheet.getpixel((c['u'] + i, c['v'] + j))
                    if p:
                        pos = 156 - c['x'] - i, 108 + c['y'] + j
                        image.putpixel(pos, colors[costume['palette'][p]])
            yield signature(image.crop((164, 62, 174, 68)))


def narration(key, line):
    assert data('../game/dialogues/zarpar.json')[key][0].startswith(line + ' ')
    glyphs = data('fonts/4.json')['glyphs']
    image = sea.copy()
    x = 20
    with Image.open(assets / 'fonts/4.png') as sheet:
        for index,letter in enumerate(line):
            c = glyphs[letter]
            if index:
                x += c['x']
            for j in range(c['h']):
                for i in range(c['w']):
                    p = sheet.getpixel((c['u'] + i, c['v'] + j))
                    if p:
                        pos = x + i, 20 + c['y'] + j
                        image.putpixel(pos, colors[{1: 14, 2: 0}[p]])
            x += c['w']
    return signature(image.crop((20, 20, 300, 35)))


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 800, 'height': 700})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
        const connect=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                connect.call(this,window.meter);
            }
            return connect.call(this,destination,...args);
        };
        window.playing=()=>{
            if(!window.meter)return false;
            const wave=new Float32Array(meter.fftSize);
            meter.getFloatTimeDomainData(wave);
            return wave.some(v=>Math.abs(v)>.001);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas = page.locator('canvas')
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")

    def key(name, delay=220):
        page.keyboard.press(name)
        page.wait_for_timeout(delay)

    key('F8')
    key('ArrowRight')
    key('6', 600)
    # LS 200. Avanzar las réplicas de Stan, sin saltarse la entrega.
    assert not page.evaluate('playing()')
    start=monotonic()
    for _ in range(150):
        canvas.click(position={'x':120,'y':180})
        page.wait_for_timeout(130)
        if page.evaluate('playing()'):
            break
    else:
        raise AssertionError('No se oyó el casco durante la entrega')
    # Ni los clics ni el avance del texto omiten las tres pausas de la presentación.
    assert monotonic()-start>=6.0
    # El segundo efecto debe oírse pasado el corte del primero a los 0,9 s.
    page.wait_for_timeout(1050)
    page.wait_for_function('playing()', timeout=1000)
    key('Escape', 400)
    assert not page.evaluate('playing()')
    print('OK sonido del casco y silencio al saltar a Otis', flush=True)
    # La misma conversación debe aparecer tras la despedida completa.
    def panel():
        return canvas.evaluate('''src=>{
            const c=document.createElement('canvas');
            c.width=320;c.height=56;
            const ctx=c.getContext('2d');
            ctx.imageSmoothingEnabled=false;
            ctx.drawImage(src,0,-144,320,200);
            return c.toDataURL();
        }''')
    otis=panel()
    key('1')
    key('Escape', 2800)
    key('Escape')
    key('Escape')
    carla=panel()
    assert carla!=otis
    page.reload()
    page.wait_for_selector('#debug:enabled', timeout=60000)
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")
    key('F8')
    key('ArrowRight')
    key('6', 600)
    assert panel()!=otis
    heard=False
    for _ in range(230):
        canvas.click(position={'x':120,'y':180})
        page.wait_for_timeout(145)
        heard=heard or page.evaluate('playing()')
        if panel()==otis:
            break
    else:
        raise AssertionError('El embarque sin Esc no llegó a las respuestas de Otis')
    assert heard and not page.evaluate('playing()')
    print('OK mismo panel de Otis con y sin salto',flush=True)
    key('4')  # Otis
    for _ in range(60):
        canvas.click(position={'x':120,'y':180})
        page.wait_for_timeout(145)
        if panel()==carla:
            break
    else:
        raise AssertionError('Faltan las respuestas de Carla')
    print('OK mismo panel de Carla con y sin salto',flush=True)
    key('4')  # Carla
    # La cuarta respuesta evita el bloque de salto de LS 200.
    canvas.click(position={'x':120,'y':180})
    page.wait_for_timeout(500)
    key('Escape')
    assert page.evaluate('playing()') is False
    page.evaluate("""({title,models,line,blank})=>{
        const src=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        const hash=(x,y,w,h)=>{
            const bytes=ctx.getImageData(x,y,w,h).data;
            let value=2166136261;
            for(let k=0;k<bytes.length;k+=4){
                const rgb=bytes[k]*65536+bytes[k+1]*256+bytes[k+2];
                value=Math.imul(value^rgb,16777619);
            }
            return value>>>0;
        };
        window.trip={start:0,sea:0,text:0,steps:[],music:false};
        const timer=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const now=performance.now();
            if(!trip.sea && hash(0,20,320,144)===title){
                if(!trip.start)trip.start=now;
                if(document.querySelector('#audio').textContent==='Música en curso' && playing())
                    trip.music=true;
                return;
            }
            if(!trip.start)return;
            const step=models.indexOf(hash(164,62,10,6));
            const caption=hash(20,20,280,15);
            if(step>=0 && caption===blank){
                if(!trip.sea)trip.sea=now;
                if(step!==trip.steps.at(-1))trip.steps.push(step);
            }
            if(caption===line){
                trip.text=now;
                clearInterval(timer);
            }
        },25);
    }""", {'title': signature(background('0097').crop((0, 20, 320, 164))),
           'models': list(flags()), 'line': narration('sailing', 'Con el valeroso liderazgo del'),
           'blank': signature(sea.crop((20, 20, 300, 35)))})
    page.wait_for_timeout(1500)
    assert not page.evaluate('trip.start'), 'Esc omitió la cuarta respuesta de Carla'
    for _ in range(80):
        if page.evaluate('trip.start'):
            break
        canvas.click(position={'x':120,'y':180})
        page.wait_for_timeout(145)
    try:
        page.wait_for_function('trip.text > 0', timeout=30000)
    finally:
        trip = page.evaluate('trip')
        print('Travesía', trip, errors, flush=True)
    assert trip['music'] and trip['sea'] - trip['start'] >= duration - 300, trip
    assert set(trip['steps']) == set(range(5)), trip
    assert trip['text'] - trip['sea'] >= 2700, trip
    page.evaluate('''() => {
        const c = document.createElement('canvas');
        c.width=320; c.height=200;
        const ctx=c.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.capture=()=>{
            ctx.drawImage(document.querySelector('canvas'),0,0,320,200);
            return c.toDataURL();
        };
    }''')
    import base64
    import io
    def capture(name=None):
        raw=base64.b64decode(page.evaluate('capture()').split(',')[1])
        if name:
            (assets.parent/'build'/f'travesia-{name}.png').write_bytes(raw)
        return signature(Image.open(io.BytesIO(raw)).convert('RGB').crop((20,20,300,35)))
    assert capture('salida')==narration('sailing','Con el valeroso liderazgo del')
    canvas.click(position={'x':120,'y':180})
    page.wait_for_timeout(250)
    expected=narration('plan','No dejándose desanimar por la')
    assert capture('plan')==expected
    start=monotonic()
    canvas.click(position={'x':120,'y':180})
    while capture()==expected:
        assert monotonic()-start<13
        page.wait_for_timeout(150)
    assert monotonic()-start>7
    assert not errors, errors
    browser.close()
