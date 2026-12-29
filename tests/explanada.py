"""Comprueba la imitación, la puerta y la recogida del mini-ídolo en WebAssembly."""
from color_vga import vga_bytes, vga_int
from pathlib import Path
from PIL import Image
import json
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]

def pickup_pose():
    # Objeto 738 en (220,120). La cámara se mantiene en 24 y la escala es 255.
    costume=json.loads((root/'assets/animations/0001.json').read_bytes())
    assert costume['actions']['47']['0']['frames']==[42,42,42]  # 11, de espaldas
    c=costume['frames'][42]
    palette=json.loads((root/'assets/palettes/0069.json').read_bytes())
    colors=[vga_int(palette[index]) for index in costume['palette']]
    with Image.open(root/'assets/sprites/0001.png') as sheet:
        x,y,w,h=(c[k] for k in ('u','v','w','h'))
        pixels=sheet.crop((x,y,x+w,y+h)).getdata()
        opaque=[[4*i,colors[p]] for i,p in enumerate(pixels) if p]
    assert len(opaque)==418
    return [220-24+c['x'],120+c['y'],w,h,opaque]

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1000, 'height': 800}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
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
    def control(name):
        for _ in range(32):
            frame=snap(name,debug=True)
            if len(set(frame.crop((0,153,148,190)).getdata()))>1:return frame
        raise AssertionError('No se recuperó el control en '+name)
    def jump(n):
        key('F8')
        tap(226,32)
        snap('explanada-menu',menu=True)
        key(str(n))
    def crop(im,rect):return im.crop(rect).tobytes()
    def camera(frame):
        # El guardado de depuración es temporal. Medir el desplazamiento en el lienzo.
        palette=json.loads((root/'assets/palettes/0012.json').read_bytes())
        colors=[tuple(vga_bytes(c)) for c in palette]
        with Image.open(root/'assets/backgrounds/0012.png') as bg:
            def hits(left):
                return sum(frame.getpixel((x,y))==colors[bg.getpixel((x+left,y))]
                           for y in (24,35,46,57) for x in range(10,311,7))
            best,second=sorted(((hits(x),x) for x in range(0,bg.width-319,8)),reverse=True)[:2]
        assert best[0]>130 and best[0]>second[0]+30,(best,second)
        return best[1]
    # La capa de la verja 147 ocupa x=752..783 en la sala.
    gate=(752-464,72,784-464,136)
    jump(2)
    snap('explanada-solo',debug=True)
    key('y')
    tap(660-464,55)
    page.wait_for_timeout(2300)
    opened=snap('explanada-tirar',debug=True)
    assert camera(opened)==464
    page.click('#save')
    key('r')
    page.click('#load')
    saved=snap('explanada-sujeta',debug=True)
    assert crop(opened,gate)==crop(saved,gate)
    tap(204,132)
    closed=snap('explanada-cierre',debug=True)
    assert crop(opened,gate)!=crop(closed,gate)
    jump(3)
    key('y')
    tap(660-464,55)
    page.wait_for_timeout(2300)
    tap(204,132)
    page.wait_for_timeout(1500)
    held=control('explanada-mono')
    assert camera(held)==464
    page.click('#save')
    key('r')
    page.click('#load')
    restored=snap('explanada-carga',debug=True)
    assert camera(restored)==464
    assert crop(held,gate)==crop(restored,gate)
    assert crop(opened,gate)==crop(restored,gate)
    tap(315,129)
    page.wait_for_timeout(2400)
    left=camera(snap('explanada-verja',debug=True))
    assert left==608,left
    tap(810-left,52)
    page.wait_for_timeout(3800)
    idols=control('explanada-idolos')
    key('p')
    # La pose dura doce pasos. Comprobar cada cuadro
    # en Chromium y dejar transparentes los huecos por donde se ve el fondo.
    canvas.evaluate("""(src,[x,y,w,h,opaque])=>{
        const sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.pickupMatches=0;
        const check=()=>{
            ctx.drawImage(src,0,0,320,200);
            const rgb=ctx.getImageData(x,y,w,h).data;
            let count=0;
            for(const [i,color] of opaque){
                if(rgb[i]*65536+rgb[i+1]*256+rgb[i+2]===color)count++;
            }
            window.pickupMatches=Math.max(window.pickupMatches,count);
            if(count===opaque.length)clearInterval(timer);
        };
        const timer=setInterval(check,12);
    }""",pickup_pose())
    tap(190,112)
    for _ in range(50):
        matches=page.evaluate('window.pickupMatches')
        if matches==418:break
        page.wait_for_timeout(100)
    assert matches==418, f'Pose 11 del mini-ídolo: {matches}/418 píxeles'
    page.wait_for_timeout(550)
    key('Escape')
    taken=control('explanada-recogida')
    assert len(set(taken.crop((157,171,270,180)).getdata()))>1
    assert crop(idols,(157,171,270,180))!=crop(taken,(157,171,270,180))
    assert not errors,errors
    browser.close()
    print('OK cierre sin mono, imitación, guardado y mini-ídolo')
