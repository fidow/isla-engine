"""Sala 28. Animaciones de las mesas de LS 208, 209 y 210 en Chromium."""
from color_vga import vga_int
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=[vga_int(c) for c in json.loads((root/'assets/palettes/0028.json').read_bytes())]
objects=json.loads((root/'game/rooms/0028.json').read_bytes())['objects']
tables=range(341,368,3)
alternating={344,350,356,365}  # Clase 134, LS 209.

def samples(base):
    obj=next(o for o in objects if o['id']==base)
    frames=[]
    for i in range(base,base+3):
        with Image.open(root/f'assets/objects/0028-{i:04}.png') as art:
            frames.append([palette[p] for p in art.tobytes()])
    # Medir solo los píxeles que varían entre las tres imágenes del personaje.
    points=[]
    for index,colors in enumerate(zip(*frames)):
        if len(set(colors))==1:continue
        y,x=divmod(index,obj['width'])
        offset=4*((obj['y']+y)*320+obj['x']+x)
        points.append([offset,*colors])
    return points

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    # Conservar el lienzo de SDL entre cuadros para poder leer los gestos cortos.
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.wait_for_timeout(300)
    page.click('#save')
    state=page.evaluate("localStorage.getItem('isla.coast.save')").split()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['28','68','125']
    state[7]='1'
    state[33]='1383'  # Las nueve mesas reciben dos turnos en las primeras veinte rondas.
    state[207]='1500'  # Mantener al cocinero tras la cortina.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.evaluate("""patterns=>{
        const source=document.querySelector('canvas');
        const sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.historyByTable=patterns.map(()=>[]);
        window.sampler=setInterval(()=>{
            ctx.drawImage(source,0,0,320,200);
            const data=ctx.getImageData(0,0,320,144).data;
            const now=performance.now();
            patterns.forEach((points,i)=>{
                const scores=[0,0,0];
                for(const [p,a,b,c] of points){
                    const rgb=data[p]*65536+data[p+1]*256+data[p+2];
                    scores[0]+=rgb===a;
                    scores[1]+=rgb===b;
                    scores[2]+=rgb===c;
                }
                const best=Math.max(...scores);
                if(best<points.length*.95)return;
                const pose=scores.indexOf(best);
                const log=window.historyByTable[i];
                const last=log[log.length-1];
                if(last && last[0]===pose)last[2]=now;
                else log.push([pose,now,now]);
            });
        },12);
    }""",[samples(i) for i in tables])

    def animated(base,log):
        # LS 208 vuelve al reposo en el mismo turno. LS 209 mantiene la
        # tercera imagen hasta otro turno, al menos 12 ticks después.
        if {pose for pose,_,_ in log}!={0,1,2}:return False
        for i,(pose,start,end) in enumerate(log):
            if pose!=2 or not any(p==0 for p,_,_ in log[i+1:]):continue
            if base in alternating and end-start>=260:return True
            if base not in alternating and end-start<240:return True
        return False

    until=monotonic()+35
    while monotonic()<until:
        page.wait_for_timeout(400)
        logs=page.evaluate('window.historyByTable')
        missing={i:log for i,log in zip(tables,logs) if not animated(i,log)}
        if not missing:break
    page.evaluate('clearInterval(window.sampler)')
    assert not missing and not errors,(missing,errors)
    for base,log in zip(tables,logs):
        print(base,[pose for pose,_,_ in log])
    browser.close()
