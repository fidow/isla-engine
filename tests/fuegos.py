"""Sala 10. Figuras de SC 134 y continuación variable de SC 159 y 160."""
from color_vga import vga_int
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[vga_int(c) for c in json.loads((assets/'palettes/0010.json').read_bytes())]
costume=json.loads((assets/'animations/0113.json').read_bytes())
with Image.open(assets/'backgrounds/0010.png') as sky:
    # El horizonte identifica la sala incluso durante las pausas sin fuegos.
    horizon=[palette[sky.getpixel((x,130))] for x in range(10,320,20)]
    colors=[2,3,9,10,11,15]
    assert not {palette[i] for i in colors}.intersection(
        palette[p] for p in sky.crop((0,0,320,120)).tobytes())

def sprites():
    with Image.open(assets/'sprites/0113.png') as atlas:
        for action in (6,7,8,9):
            seq=costume['actions'][str(action*4+1)]['0']['frames']
            for n in seq:
                if not isinstance(n,int):continue
                cell=costume['frames'][n]
                pixels=[]
                for j in range(cell['h']):
                    for i in range(cell['w']):
                        color=atlas.getpixel((cell['u']+i,cell['v']+j))
                        if color:pixels.append((cell['x']+i,cell['y']+j,color))
                yield action,n,pixels

frames=list(sprites())
fixed=[(6,190,50,False),(7,190,50,False),(9,200,45,True),(8,180,60,False)]
def recognize(points):
    # La última fila visible permite recuperar el origen aunque las chispas
    # superiores queden fuera del lienzo. Comparar después toda la figura.
    end=max(points,key=lambda p:(p[1],p[0]))
    green=any(c in (2,10) for _,_,c in points)
    colors={9:2,11:10} if green else {}
    match=None
    for action,n,cell in frames:
        if len(cell)<len(points):continue
        for mirror in (False,True):
            pixels=[(-i-1 if mirror else i,j,colors.get(c,c)) for i,j,c in cell]
            i,j,c=max(pixels,key=lambda p:(p[1],p[0]))
            x,y=end[0]-i,end[1]-j
            if c!=end[2] or not (0<=x<=320 and 0<=y<=60):continue
            expected={(x+i,y+j,c) for i,j,c in pixels if 0<=x+i<320 and y+j>=0
                      and not (x+i>=270 and y+j<11)}
            if expected==points:
                # Las imágenes 9 y 10 comparten el dibujo con distinto origen.
                match=(action,x,y,green),n
                if match[0] in fixed:return match
    return match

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
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def tap(x,y):
        box=canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320,'y':y*box['height']/200})
        page.wait_for_timeout(300)

    key('F8')
    tap(27,162)
    key('6')  # Cerveza en la mano.
    key('u')
    tap(190,163)
    tap(117,91)
    # Capturar en el propio navegador. Cada imagen dura un ciclo de tres pasos.
    page.evaluate("""({horizon,colors})=>{
        const source=document.querySelector('canvas');
        const sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        const inks=new Map(colors);
        window.skyFrames=[];
        let last='';
        window.sampler=setInterval(()=>{
            ctx.drawImage(source,0,0,320,200);
            const data=ctx.getImageData(0,0,320,131).data;
            const rgb=i=>data[4*i]*65536+data[4*i+1]*256+data[4*i+2];
            if(!horizon.every((c,i)=>rgb(130*320+10+20*i)===c))return;
            window.skySeen=true;
            const points=[];
            for(let i=0;i<320*120;i++){
                if(i<11*320 && i%320>=270)continue;
                const color=inks.get(rgb(i));
                if(color)points.push(i*16+color);
            }
            const signature=points.join(',');
            if(points.length && last!==signature)window.skyFrames.push(points);
            last=signature;
        },12);
    }""",{'horizon':horizon,'colors':[[palette[i],i] for i in colors]})
    until=monotonic()+52
    while monotonic()<until:
        if page.evaluate('!!window.skySeen'):break
        key('Escape')
    else:raise AssertionError(('No apareció la sala 10',errors))
    page.wait_for_timeout(9400)
    samples=page.evaluate('()=>{clearInterval(window.sampler);return window.skyFrames}')
    observed={}
    for sample in samples:
        points={(v//16%320,v//(16*320),v%16) for v in sample}
        match=recognize(points)
        if match:
            figure,n=match
            observed.setdefault(figure,set()).add(n)
    assert list(observed)[:4]==fixed,(observed,errors)
    assert all(len(observed[f])>=2 for f in fixed),observed
    variable={(x,y) for (action,x,y,green),seen in observed.items()
              if (action,x,y,green) not in fixed and action>=7 and y<=50 and len(seen)>=2}
    assert len(variable)>=2 and not errors,(observed,errors)
    print('Fuegos fijos',fixed,'posiciones posteriores',sorted(variable))
    browser.close()
