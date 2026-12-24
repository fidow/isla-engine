"""Comprueba el diálogo de la tripulación desde la cocina del barco en Chromium."""
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/camarote.json').read_bytes())
palette=json.loads((root/'assets/palettes/0019.json').read_bytes())
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')

def pattern(key):
    x=0
    ink=[]
    for char in lines[key][0]:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((x+g['x']+i,g['y']+j))
        x+=g['w']
    return ink

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    # Leer a 320 × 200. La escala CSS de la página puede duplicar la fila
    # 195, justo en la última opción de la conversación.
    def snapshot():
        return Image.frombytes('RGBA',(320,200),bytes(canvas.evaluate("""src=>{
            const c=document.createElement('canvas');
            c.width=320;c.height=200;
            const ctx=c.getContext('2d');
            ctx.imageSmoothingEnabled=false;
            ctx.drawImage(src,0,0,320,200);
            return Array.from(ctx.getImageData(0,0,320,200).data);
        }"""))).convert('RGB')
    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200},button=button)
    def wait_room(room):
        colors=[bytes.fromhex(c) for c in json.loads((root/f'assets/palettes/{room}.json').read_bytes())]
        with Image.open(root/f'assets/backgrounds/{room}.png') as bg:
            # La cámara de cubierta puede desplazarse 32 píxeles antes del avistamiento.
            strips={b''.join(colors[p] for p in bg.crop((x,14,x+110,24)).getdata())
                    for x in range(min(32,bg.width-320)+1)}
        until=monotonic()+12
        while monotonic()<until:
            frame=snapshot()
            if frame.crop((0,14,110,24)).tobytes() in strips:return
        frame.save(root/'build'/f'motin-{room}-error.png')
        raise AssertionError((room,errors))
    def expect(key,color,menu=False):
        ink=pattern(key)
        rgb=tuple(bytes.fromhex(palette[color]))
        xs=[13] if menu else range(3,320-max(i for i,j in ink))
        ys=range(90,191) if menu else range(30,100)
        until=monotonic()+6
        while monotonic()<until:
            frame=snapshot()
            pixels=frame.load()
            for y in ys:
                for x in xs:
                    if all(pixels[x+i,y+j]==rgb for i,j in ink):
                        frame.save(root/'build'/f'motin-{key}.png')
                        return y
        frame.save(root/'build'/f'motin-{key}-error.png')
        raise AssertionError((key,errors))

    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    click(100,32)
    page.wait_for_timeout(250)
    page.keyboard.press('5')
    wait_room('0014')
    click(25,92)
    wait_room('0009')
    click(271,55)
    wait_room('0019')
    click(201,118,'right')
    first=expect('crewGuys',11,True)
    click(45,first+3)
    expect('crewGuys',15)
    click(90,38)
    expect('crewEnough',14)
    click(90,38)
    page.keyboard.press('t')
    click(201,118)
    expect('crewHelp',11,True)
    back=expect('crewBack',11,True)
    click(44,back+3)
    expect('crewBack',15)
    click(90,38)
    click(201,118,'right')
    expect('crewHelp',11,True)
    assert not errors,errors
    browser.close()
    print('OK cocina, pasillo, cubierta, diálogo de la tripulación y segunda visita')
