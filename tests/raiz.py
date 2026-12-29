"""Regreso al poblado, entrega, guardado y conversación en el acantilado."""
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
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
    def choices(im, count):
        for row in range(count):
            y=145+8*row
            colors=set(im.crop((0,y,320,y+8)).getdata())
            assert colors.intersection({(0,170,0),(255,255,85)}), row
    key('F8')
    tap(132,162)
    snap('raiz-menu',menu=True)
    key('2')
    cliff=snap('raiz-barco',debug=True)
    tap(8,94)
    page.wait_for_timeout(650)
    snap('raiz-cartel',debug=True)
    key('Escape')
    page.wait_for_timeout(3550)
    snap('raiz-entrega',debug=True)
    for i in range(13):tap(32,34)
    page.wait_for_timeout(5050)
    monkey=snap('raiz-mono',debug=True)
    choices(monkey,4)
    key('2')
    tap(60,40)
    page.wait_for_timeout(4000)
    snap('raiz-botella',debug=True)
    for i in range(7):tap(192,140)
    page.wait_for_timeout(2150)
    village=snap('raiz-aldea',debug=True)
    assert len(set(village.crop((157,162,299,171)).getdata()))>1
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('raiz-carga',debug=True)
    assert crop(loaded,(157,162,299,171))==crop(village,(157,162,299,171))
    tap(229,90)
    page.wait_for_timeout(4400)
    snap("raiz-vuelta",debug=True)
    key('Escape')
    key('Escape')
    ghost=snap('raiz-fantasma',debug=True)
    assert crop(ghost,(5,26,75,80))==crop(cliff,(5,26,75,80))
    assert crop(ghost,(160,30,254,127))!=crop(cliff,(160,30,254,127))
    choices(ghost,3)
    # Preguntar directamente dónde se celebra la boda y pulsar en la escena.
    for k in '32':
        key(k)
        key('Escape')
    tap(70,90)
    key('Escape')
    # LS 206 espera a Meathook hasta el paso 114 antes del saludo.
    page.wait_for_timeout(4100)
    key("Escape")
    crew=snap('raiz-tripulacion',debug=True)
    # LS 206. Las tres metas están en la misma línea del acantilado.
    for left,right in ((48,65),(65,80),(80,96)):
        feet=(left,96,right,98)
        ground=(left,98,right,105)
        assert crop(crew,feet)!=crop(ghost,feet)
        assert crop(crew,ground)==crop(ghost,ground)
    choices(crew,3)
    key('3')
    key('Escape')
    key('1')
    key('Escape')
    title=snap('raiz-cuatro',debug=True)
    assert title.getpixel((11,139))==(0,0,0)
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso' && window.peak()>0.001",timeout=7000)
    key('Escape')
    snap('raiz-llegada',debug=True)
    key('Escape')
    page.wait_for_function("document.querySelector('#audio').textContent==='Sin música en esta escena' && window.peak()===0",timeout=5000)
    final=snap('raiz-boda',debug=True)
    assert crop(final,(157,162,299,171))==crop(loaded,(157,162,299,171))
    assert crop(final,(5,26,75,80))!=crop(cliff,(5,26,75,80))
    tap(175,115)
    page.wait_for_timeout(1200)
    walked=snap("raiz-muelle",debug=True)
    assert crop(walked,(60,58,100,124))!=crop(final,(60,58,100,124))
    page.click("#save")
    key("r")
    page.click("#load")
    restored=snap("raiz-restaurada",debug=True)
    assert crop(walked,(60,60,205,127))==crop(restored,(60,60,205,127))
    key('F8')
    tap(132,162)
    key('6')
    key('i')
    key('6')
    key('F8')
    key('Escape')
    for k in '3111':
        key(k)
        key('Escape')
    page.wait_for_timeout(2450)
    key('Escape')
    call=snap('rescate-llamada',debug=True)
    choices(call,1)
    key('1')
    key('Escape')
    rescue=snap('rescate-herman',debug=True)
    choices(rescue,2)
    assert crop(call,(0,145,320,161))!=crop(rescue,(0,145,320,161))
    # Al preguntar por la cabeza la primera oferta ya se consumió.
    for k in '311':
        key(k)
        key('Escape')
    chapter=snap('rescate-capitulo',debug=True)
    assert crop(chapter,(0,20,320,140))==crop(title,(0,20,320,140))
    key('Escape')
    key('Escape')
    port=snap('rescate-puerto',debug=True)
    assert crop(port,(5,26,75,80))==crop(final,(5,26,75,80))
    assert not errors,errors
    browser.close()
    print('OK regreso, mono, botella, guardado, boda, tripulación, parte cuatro y muelle')
