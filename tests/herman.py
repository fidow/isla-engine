"""Cima, sala 11. Entrada de Herman (LS 206) y primera conversación de SC 92."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from tipografia import speech_pattern
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/herman.json').read_bytes())
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0011.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')

def letters(message):
    points=[]
    x=0
    for ch in message:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,g['y']+j))
        x+=g['w']
    return points

def match(frame,points,x,y,inks):
    return all(frame.getpixel((x+i,y+j)) in inks for i,j in points)

def speech(message,ink):
    # En la cima, al llegar a (185,132) Herman se para en (155,132).
    # El movimiento acaba dentro del margen de la cámara, que se queda en cero.
    points=speech_pattern(message,155 if ink==14 else 185,132-80)
    def visible(frame):
        return all(frame.getpixel(p)==palette[ink if value==1 else 0] for p,value in points.items())
    return visible

choices=[(letters(str(i+1)),letters(lines['herman'+key][0]),172+i*9)
         for i,key in enumerate(('0350','0399','0727'))]
def menu(frame):
    inks=(palette[11],palette[14])
    return all(match(frame,num,1,y,inks) and match(frame,text,12,y,inks)
               for num,text,y in choices)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800},has_touch=True)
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
    def tap(x,y):
        box=canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320,'y':y*box['height']/200})
    def wait(label,condition,timeout=8):
        until=monotonic()+timeout
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if condition(frame):
                print(label,flush=True)
                return
            page.wait_for_timeout(80)
        raise AssertionError((label,errors))

    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    tap(160,32)
    page.wait_for_timeout(250)
    page.keyboard.press('4')
    page.wait_for_timeout(450)
    # El color 13 del traje 75 permite seguir a Herman durante la marcha.
    # No lo usan el fondo de la sala ni el traje de Guybrush.
    suit=json.loads((assets/'animations/0075.json').read_bytes())
    ink=suit['palette'][13]
    with Image.open(assets/'backgrounds/0011.png') as art:
        assert palette[ink] not in {palette[p] for p in set(art.tobytes())}
    page.evaluate("""color=>{
        const src=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.pathHerman=[];
        window.timer=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const data=ctx.getImageData(65,105,101,39).data;
            let count=0,x=0;
            for(let k=0;k<data.length;k+=4){
                if(data[k]===color[0] && data[k+1]===color[1] && data[k+2]===color[2]){
                    x+=65+(k/4)%101;
                    count++;
                }
            }
            if(count>=4)pathHerman.push(Math.round(x/count));
        },20);
    }""",palette[ink])
    page.wait_for_timeout(180)
    assert not page.evaluate('pathHerman.length')
    tap(185,132)
    wait('Saludo de la cima',speech(lines['herman0050'][0],14),18)
    path=page.evaluate('()=>{clearInterval(timer);return pathHerman}')
    # Centro de la tinta del traje al entrar en X=120 y detenerse en X=155.
    assert path and 117<=path[0]<=123 and 150<=path[-1]<=158 and len(set(path))>=8,path
    for text in lines['herman0073']:
        tap(40,40)
        wait(text,speech(text,14))
    tap(40,40)
    wait('Tres respuestas de la cima',menu)
    tap(42,193)
    wait('Tercera respuesta de Guybrush',speech(lines['herman0727'][0],15))
    page.keyboard.press('Escape')
    wait('Vuelve la barra de acciones',lambda im:match(im,letters('Abrir'),2,153,(palette[2],)))
    page.keyboard.press('l')
    # La orden seleccionada se muestra centrada en la línea de comandos.
    width=sum(glyphs[ch]['w'] for ch in 'Mirar')
    wait('Se puede seleccionar Mirar',lambda im:match(im,letters('Mirar'),(320-width)//2,144,(palette[3],)))
    assert not errors,errors
    browser.close()
