"""Sala 78, LS 203. El actor 7 cruza el pasillo al terminar la lectura."""
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
costume=json.loads((assets/'animations/0105.json').read_bytes())
palette=json.loads((assets/'palettes/0078.json').read_bytes())
colors=[int(palette[i],16) for i in costume['palette']]
with Image.open(assets/'masks/0078-1.png') as mask:
    hidden=list(mask.crop((0,125,320,144)).convert('L').tobytes())

def models():
    # Pose 8 hacia la izquierda, capa 0. El borde inferior de la escena
    # recorta los pies a partir de y=144.
    with Image.open(assets/'sprites/0105.png') as sheet:
        for n in costume['actions']['32']['0']['frames']:
            c=costume['frames'][n]
            scale=255+int((143-144)*(100-255)/(101-144))
            width=c['w']*scale//255
            height=c['h']*scale//255
            left=int((-c['x']-c['w'])*scale/255)
            top=143+int(c['y']*scale/255)
            pixels=[]
            for j in range(height):
                if top+j>=144:break
                v=c['v']+j*c['h']//height
                for i in range(width):
                    u=c['u']+(width-i-1)*c['w']//width
                    p=sheet.getpixel((u,v))
                    if p:pixels.append((left+i,top+j,colors[p]))
            assert len(pixels)>100
            yield n,pixels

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
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    box=canvas.bounding_box()
    canvas.tap(position={'x':85*box['width']/320,'y':160*box['height']/200})
    page.wait_for_timeout(250)
    page.keyboard.press('6')
    page.wait_for_timeout(500)

    # Muestrear en el navegador para no perder la carrera entre capturas.
    page.evaluate("""({models,hidden})=>{
        const source=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.crossing=[];
        function scan(){
            ctx.drawImage(source,0,0,320,200);
            const data=ctx.getImageData(0,125,320,19).data;
            function match(x,points){
                let visible=0;
                for(const [dx,y,color] of points){
                    const u=x+dx;
                    if(u<0 || u>=320 || hidden[(y-125)*320+u])continue;
                    const k=4*((y-125)*320+u);
                    if(data[k]*65536+data[k+1]*256+data[k+2]!==color)return false;
                    visible++;
                }
                return visible>=60;
            }
            for(const [cell,points] of models){
                for(let x=0;x<320;x++){
                    if(match(x,points))return [x,cell];
                }
            }
            return null;
        }
        window.sampleActor=()=>crossing.push(scan());
        window.timer=setInterval(sampleActor,12);
    }""",{'models':list(models()),'hidden':hidden})
    page.wait_for_timeout(160)
    before=page.evaluate('crossing.splice(0)')
    assert before and not any(before),before
    page.keyboard.press('Escape')
    page.wait_for_timeout(2100)
    frames=page.evaluate('()=>{clearInterval(timer);return crossing}')
    steps=[p for p in frames if p]
    print('LS 203, posiciones y fotogramas',list(dict.fromkeys(map(tuple,steps))),flush=True)
    assert steps and steps[0][0]>220 and steps[-1][0]<100,(steps,errors)
    assert all(a[0]>=b[0] for a,b in zip(steps,steps[1:])),steps
    assert len({x for x,_ in steps})>=4 and len({n for _,n in steps})>=2,steps
    assert not any(frames[-5:]),frames[-5:]
    assert not errors,errors
    browser.close()
