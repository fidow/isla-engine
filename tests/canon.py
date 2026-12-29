"""Desde el avistamiento de tierra hasta el lanzamiento. Solo entradas de la interfaz."""
from color_vga import vga_image, vga_int
from pathlib import Path
from io import BytesIO
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[vga_int(c) for c in json.loads((assets/'palettes/0019.json').read_bytes())]

def points(costume,cell,x,y):
    suit=json.loads((assets/f'animations/{costume:04}.json').read_bytes())
    c=suit['frames'][cell]
    with Image.open(assets/f'sprites/{costume:04}.png') as sheet:
        return [(x+c['x']+i,y+c['y']+j,palette[suit['palette'][p]])
                for j in range(c['h']) for i in range(c['w'])
                if (p:=sheet.getpixel((c['u']+i,c['v']+j)))]

def check_fuse(page,canvas,key,click,wait):
    # Guardado temporal de F8. Recargarlo al final para la prueba de lanzamiento.
    page.click('#save')
    # Al usar 260 el personaje se sitúa en x=228 (cámara 68). Al volver
    # por la escotilla la cámara queda en 4. El traje continúa aunque
    # la cuenta y el efecto 30 ya se hayan detenido.
    lit=[points(81,n,252-68,82) for n in range(1,5)]
    smoke=[points(82,n,313-68,60) for n in range(2)]
    mounted=[points(81,n,252-4,82) for n in range(1,24)]
    with Image.open(assets/'backgrounds/0009.png') as art:
        rgb=vga_image(art.convert('RGB'))
        passage=[(x,y,int.from_bytes(bytes(rgb.getpixel((x,y))),'big'))
                 for x in range(8,80,8) for y in range(40,100,6)]
    canvas.evaluate("""(src,[lit,smoke,mounted,passage])=>{
        const sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        const wave=new Float32Array(2048);
        window.fuse={};
        window.fuseTimer=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const data=ctx.getImageData(0,0,320,144).data;
            const match=points=>points.every(([x,y,rgb])=>{
                const i=4*(y*320+x);
                return data[i]*65536+data[i+1]*256+data[i+2]===rgb;
            });
            const now=performance.now();
            if(!fuse.start&&lit.some(match))fuse.start=now;
            if(!fuse.shot&&smoke.some(match))fuse.shot=now;
            if(!fuse.below&&match(passage))fuse.below=now;
            if(fuse.below&&mounted.some(match))fuse.mounted=true;
            if(!window.meter)return;
            meter.getFloatTimeDomainData(wave);
            const level=Math.max(...wave.map(Math.abs));
            if(fuse.start&&!fuse.below&&level>.001)fuse.audible=true;
            if(fuse.below&&now-fuse.below>350&&match(passage)){
                fuse.peak=Math.max(fuse.peak||0,level);
            }
        },15);
    }""",[lit,smoke,mounted,passage])
    def until(condition):
        try:
            page.wait_for_function('()=>'+condition,timeout=9000)
        except Exception as exc:
            raise AssertionError((condition,page.evaluate('fuse'))) from exc
    # OC 951 con OC 260. El cuerpo 264 por sí solo espera complemento.
    click(85,193);key('u');click(165,165);click(242-141,76)
    until('fuse.start && fuse.audible')
    key('w');click(164-68,71)
    until('fuse.below')
    wait(900)
    state=page.evaluate('fuse')
    assert state['peak']<.001 and 'shot' not in state,state
    key('w');click(271,55)
    until('fuse.mounted')
    # Sin volver a poner cuerda ni pólvora, un nuevo encendido debe disparar.
    page.evaluate('window.fuse={}')
    key('u');click(242-4,76);click(165,165)
    until('fuse.shot')
    state=page.evaluate('fuse')
    # LS 251: 24 cuadros de tres pasos más delay(120). El navegador puede
    # presentar la primera chispa con retraso. La prueba nativa mide cada paso.
    elapsed=state['shot']-state['start']
    assert state['audible'] and elapsed>=(135-5)*1000/30,state
    print(f'OK traje de mecha conservado al salir y tiro en vacío tras {elapsed/1000:.2f} s')
    page.evaluate('clearInterval(window.fuseTimer)')
    page.click('#load')
    wait(500)
    for _ in range(4):click(85,193)

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width':1000,'height':800})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
        const connect=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination&&!window.meter){
                window.meter=this.context.createAnalyser();
                connect.call(this,window.meter);
            }
            return connect.call(this,destination,...args);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas = page.locator('canvas')
    key = page.keyboard.press
    wait = page.wait_for_timeout

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        wait(100)

    def walk(x,y):
        key('w');click(x,y);wait(2300)

    key('F8');wait(300);click(100,32);wait(200);key('6');wait(600)
    # La cámara comienza en 192 y sigue al personaje hacia el centro.
    walk(12,120);walk(12,120);walk(158,71);walk(235,78)
    # La pluma admite complemento. Usar el papel 91 abre la receta.
    click(85,193)
    key('u');click(165,156);click(192,116);wait(4800)
    canvas.screenshot(path=root/'build/canon-fuego.png')
    walk(25,92);wait(2700);walk(205,124)
    key('p');click(216,129);wait(2800)
    key('p');click(102,105);wait(2300);key('Escape');wait(400)
    walk(201,56);walk(271,55)
    # Posiciones de aproximación en cubierta 164, 226 y 301.
    key('u');click(165,193);click(272-4,85);wait(2000)
    key('u');click(165,183);click(303-66,63);wait(2000)
    canvas.screenshot(path=root/'build/canon-preparado.png')
    check_fuse(page,canvas,key,click,wait)
    key('u');click(165,156)
    wait(1100)
    canvas.screenshot(path=root/'build/canon-casco.png')
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso'",timeout=12000)
    wait(300);key('Escape');wait(1000)
    with Image.open(root/'assets/backgrounds/0020.png') as art:
        expected=vga_image(art.convert('RGB')).crop((431,65,485,113)).tobytes()
    for _ in range(16):
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        if frame.crop((247,65,301,113)).tobytes()==expected:break
        wait(250)
    else:raise AssertionError('No aparece la playa tras el título')
    assert not errors,errors
    browser.close()
    print('OK fuego, pólvora, mecha, cacerola y llegada a la playa')
