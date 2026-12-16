"""Parte III. Vuelo sobre el mar, título musical y llegada a la playa."""
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
costume=json.loads((assets/'animations/0083.json').read_bytes())
altitudes=[95,95,95,94,93,91,89,86,83,79,75,70,65,59,53,46,39,31,23,14]
scales=[4,8,13,19,26,34,43,53,64,76,89,103,118,134,151,169,188,208,229,251]

def colors(room):
    return [int(c,16) for c in json.loads((assets/f'palettes/{room:04}.json').read_bytes())]

def signature(pixels):
    value=2166136261
    for rgb in pixels:value=((value^rgb)*16777619)&0xffffffff
    return value

def background(room,box):
    palette=colors(room)
    with Image.open(assets/f'backgrounds/{room:04}.png') as art:
        return [palette[p] for p in art.crop(box).tobytes()]

def flight():
    # La franja central incluye el traje entero salvo el recorte superior al ascender.
    sea=background(87,(100,0,228,144))
    palette=colors(87)
    frames=costume['actions']['26']['0']['frames']
    with Image.open(assets/'sprites/0083.png') as sheet:
        for step,(y,scale) in enumerate(zip(altitudes,scales)):
            canvas=sea.copy()
            c=costume['frames'][frames[(step//5)%len(frames)]]
            w,h=c['w']*scale//255,c['h']*scale//255
            left=164+int(c['x']*scale/255)-100
            top=y+int(c['y']*scale/255)
            for j in range(h):
                if top+j<0:continue
                v=c['v']+j*c['h']//h
                for i in range(w):
                    u=c['u']+i*c['w']//w
                    p=sheet.getpixel((u,v))
                    if p:canvas[(top+j)*128+left+i]=palette[costume['palette'][p]]
            yield signature(canvas)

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
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    box=canvas.bounding_box()
    canvas.tap(position={'x':130*box['width']/320,'y':32*box['height']/200})
    page.wait_for_timeout(250)
    page.evaluate("""({models,title,beach})=>{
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
        window.steps=[];
        window.atTitle=window.atBeach=false;
        window.timer=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            if(!atTitle){
                const step=models.indexOf(hash(100,0,128,144));
                if(step>=0 && step!==steps.at(-1))steps.push(step);
                if(step<0 && hash(0,20,320,144)===title)window.atTitle=true;
            }else if(hash(247,65,54,48)===beach)window.atBeach=true;
        },12);
    }""",{'models':list(flight()),'title':signature(background(98,(0,20,320,164))),
          # En la playa, Guybrush está en x=344 y la cámara en x=184.
          'beach':signature(background(20,(431,65,485,113)))})
    page.keyboard.press('1')
    page.wait_for_function('window.atTitle',timeout=8000)
    steps=page.evaluate('window.steps')
    print('Fotogramas del vuelo',steps,flush=True)
    assert len(steps)>=5 and steps==sorted(set(steps)),(steps,errors)
    assert steps[0]<6 and steps[-1]>=15,steps
    assert {step//5%2 for step in steps}=={0,1},steps
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso' && playing()",
                           timeout=6000)
    page.keyboard.press('Escape')
    page.wait_for_function("""atBeach && document.querySelector('#audio').textContent===
                              'Sin música en esta escena' && !playing()""",timeout=6000)
    page.evaluate('clearInterval(timer)')
    assert not errors,errors
    browser.close()
    print('OK vuelo, título con música y salto a la playa')
