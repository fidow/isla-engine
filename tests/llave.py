"""Prueba la entrega a Herman y la entrada al pasillo en el navegador."""
from color_vga import vga_bytes
from pathlib import Path
from time import monotonic
from PIL import Image
import json
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern
from lienzo_320 import preserve_canvas, snapshot
from reloj_vga import instalar_reloj

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1000, 'height': 800}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    preserve_canvas(page)
    instalar_reloj(page)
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
        frame=snapshot(canvas)
        frame.save(path)
        assert (frame.getpixel((4,42))==(8,16,32))==menu, name
        assert (frame.getpixel((271,3))==(16,24,48))==debug, name
        return frame
    def jump(n):
        key('F8')
        tap(258,32)
        snap('llave-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    key('v')
    lookout=snap('llave-mirador')
    page.click('#save')
    original=page.evaluate("localStorage.getItem('isla.coast.save')")
    assert original and original.split()[2]=='38'
    jump(2)
    waiting=snap('llave-herman',debug=True)
    tap(233,115)
    page.wait_for_timeout(600)
    choices=snap('llave-hablar',debug=True)
    assert len(set(choices.crop((14,180,270,198)).getdata()))>1
    key('1')
    page.wait_for_timeout(500)
    key('Escape')
    page.wait_for_timeout(1700)
    received=snap('llave-entrega',debug=True)
    assert len(set(received.crop((157,180,270,189)).getdata()))>1
    assert len(set(received.crop((157,162,270,171)).getdata()))==1
    # El objeto aplicado debe llegar intacto después de caminar hasta el objetivo.
    def dialogue(frame,message,x):
        # Los pies quedan a y=98 en las dos aproximaciones. En sala 69
        # la cámara recorta 88 píxeles y A309 limita el centro a 80–240.
        ink=speech_pattern(message,min(240,x-88),18)
        return all(frame.getpixel(p)==((255,255,255) if c==1 else (0,0,0))
                   for p,c in ink.items())

    def hasta_responder(name,message,x):
        # Esperar al texto completo, una vez terminada la aproximación.
        hasta=monotonic()+9
        while monotonic()<hasta:
            frame=snapshot(canvas)
            if dialogue(frame,message,x):
                frame.save(root/'build'/f'debug-{name}.png')
                return
        frame.save(root/'build'/f'debug-{name}-error.png')
        raise AssertionError((message,errors))

    jump(4)
    tap(104,165)
    idle=snapshot(canvas).crop((0,144,320,152))
    assert sum(count for count,rgb in idle.getcolors() if rgb!=(0,0,0))==56
    look=idle.tobytes()
    key('u')
    tap(165,156)  # Calavera
    tap(278,58)   # Oreja
    page.wait_for_timeout(600)
    hasta_responder('llave-calavera','Eso no parece funcionar.',367)
    # SC 3 termina antes que la voz. SC 4 acepta otro verbo con la misma
    # línea de orden que en reposo y mantiene el mensaje del rechazo.
    tap(104,165)
    after=snapshot(canvas)
    assert dialogue(after,'Eso no parece funcionar.',367)
    assert crop(after,(0,144,320,152))==look
    after.save(root/'build/debug-llave-mirar.png')
    key('Escape')
    key('u')
    tap(165,182)  # Llave
    tap(185,32)   # Cabeza
    page.wait_for_timeout(600)
    hasta_responder('llave-cabeza','No puedo ponerlo en ningún sitio.',257)
    key('Escape')
    key('u')
    tap(165,182)
    before=snap('llave-elegida',debug=True)
    tap(278,58)
    page.wait_for_timeout(1150)
    ear=snap('llave-oreja',debug=True)
    assert crop(ear,(252,55,291,103))!=crop(before,(252,55,291,103))
    # SC 91 dura 261 pasos a 30 Hz desde la pose 6.
    palette=json.loads((root/'assets/palettes/0012.json').read_bytes())
    with Image.open(root/'assets/objects/0012-0156.png') as tile:
        tile.putpalette(vga_bytes(''.join(palette)))
        end=tile.convert('RGB').tobytes()
        for _ in range(45):
            opened=snap('llave-abierta',debug=True)
            if crop(opened,(152,64,200,104))==end and len(set(opened.crop((0,153,148,190)).getdata()))>1:break
        else:raise AssertionError('La boca no se abrió o no retornó el control')
    page.click('#save')
    key('r')
    page.click('#load')
    restored=snap('llave-carga',debug=True)
    assert crop(opened,(152,64,200,104))==crop(restored,(152,64,200,104))
    tap(170,51)
    def verb_colors(image):
        return set(image.crop((0,153,147,189)).getdata())
    for _ in range(24):
        hall=snap('llave-pasillo',debug=True)
        if (170,0,0) in verb_colors(hall) and (0,170,0) not in verb_colors(hall):break
    else:raise AssertionError('No se pudo acceder al pasillo')
    assert crop(hall,(0,0,120,110))!=crop(opened,(0,0,120,110))
    # La marcha hasta las setas incluye la frase. Antes de apuntar
    # a la escalera hay que recuperar el borde izquierdo de LF 65.
    page.evaluate('holdClock()')
    tap(308,119)
    page.evaluate('gameCycles(100)')
    moved=snap('llave-setas',debug=True)
    assert (170,0,0) in verb_colors(moved) and crop(moved,(0,20,52,80))!=crop(hall,(0,20,52,80))
    tap(1,100)
    page.evaluate('gameCycles(60)')
    west=snap('llave-escalera',debug=True)
    assert crop(west,(0,20,52,80))==crop(hall,(0,20,52,80))
    tap(64,20)
    page.evaluate('gameCycles(65)')
    back=snap('llave-regreso',debug=True)
    page.evaluate('releaseClock()')
    # El mono que permanece en LF 12 puede estar en otra fase. Comparar
    # la misma vista de la explanada fuera de él y de las dos llegadas.
    for rect in ((56,12,270,54),(56,54,130,128)):
        assert crop(opened,rect)==crop(back,rect),rect
    assert (0,170,0) in verb_colors(back) and (170,0,0) not in verb_colors(back)

    jump(5)  # Llave → Boca abierta.
    mouth=(152,64,200,104)
    assert crop(snap('boca-inicio',debug=True),mouth)==crop(opened,mouth)
    # Las imágenes 150..152 empiezan ocho píxeles arriba y a la izquierda.
    # Comparar el rectángulo común antes de que el escalado CSS altere los píxeles.
    models=[]
    for number in range(150,157):
        with Image.open(root/f'assets/objects/0012-{number:04}.png') as tile:
            tile.putpalette(vga_bytes(''.join(palette)))
            region=tile.crop((8,8,56,48)) if number<153 else tile
            models.append(list(region.convert('RGB').tobytes()))
    for command in ('F8','i','7'):key(command)
    page.evaluate("""models=>{
        const src=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.mouthFrames=[];
        window.mouthTimer=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const rgba=ctx.getImageData(152,64,48,40).data;
            const match=models.findIndex(rgb=>rgb.every((v,i)=>v===rgba[i+Math.floor(i/3)]));
            if(match>=0 && mouthFrames.at(-1)?.id!==150+match)
                mouthFrames.push({id:150+match,t:performance.now()});
        },15);
    }""",models)
    key('F8')
    try:
        page.wait_for_function('mouthFrames.length>1 && mouthFrames.at(-1).id===156',timeout=5000)
    finally:
        frames=page.evaluate('()=>{clearInterval(mouthTimer);return mouthFrames}')
        print('LS 201 y LS 200',frames)
    # Tres pasos a 30 Hz por imagen. Desde la primera hasta la última hay once intervalos.
    assert [f['id'] for f in frames]==[155,154,153,152,151,150,151,152,153,154,155,156],frames
    assert 900<=frames[-1]['t']-frames[0]['t']<=1500,frames
    assert crop(snap('boca-final',debug=True),mouth)==crop(opened,mouth)
    key('F9')
    resumed=snap('llave-f9')
    assert crop(resumed,(0,14,100,24))==crop(lookout,(0,14,100,24))
    assert page.evaluate("localStorage.getItem('isla.coast.save')")==original
    assert not errors,errors
    browser.close()
    print('OK Herman, llave, oreja, apertura, carga, descenso, cierre y reapertura de la boca, F9')
