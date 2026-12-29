"""Salas 35 y 29. Entrada, cierre de 381, apertura manual y regreso por 452."""
from color_vga import vga_int
from pathlib import Path
import json

from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'

def palette(room):
    return [vga_int(rgb) for rgb in json.loads((assets/f'palettes/{room:04}.json').read_bytes())]

def door(room,number,x,y,w,h,camera):
    colors=palette(room)
    with Image.open(assets/f'objects/{room:04}-{number:04}.png') as tile:
        opened=[colors[p] for p in tile.crop((0,0,w,h)).getdata()]
    with Image.open(assets/f'backgrounds/{room:04}.png') as scene:
        closed=[colors[p] for p in scene.crop((x,y,x+w,y+h)).getdata()]
    assert opened!=closed
    return [x-camera,y,w,h,opened,closed]

# Comparar la parte izquierda, fuera de la silueta que se apoya en la puerta.
street=door(35,452,216,64,13,32,0)
shop=door(29,381,88,48,8,56,0)

def arrival():
    # Traje 1 mirando a la derecha, de pie en (122,106), a escala completa.
    suit=json.loads((assets/'animations/0001.json').read_bytes())
    colors=palette(29)
    pixels=[]
    with Image.open(assets/'sprites/0001.png') as sheet:
        for layer in suit['actions']['5'].values():
            c=suit['frames'][layer['frames'][0]]
            for j in range(c['h']):
                for i in range(c['w']):
                    p=sheet.getpixel((c['u']+i,c['v']+j))
                    if p:
                        pixels.append((122+c['x']+i,106+c['y']+j,colors[suit['palette'][p]]))
    assert len(pixels)==469
    return pixels

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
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
            if(destination===this.context.destination&&!window.meter){
                window.meter=this.context.createAnalyser();
                connect.call(this,window.meter);
            }
            return connect.call(this,destination,...args);
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    key('F8')
    key('4')  # Mêlée, calles del pueblo.
    # La espera de cámara y los pocos pasos del umbral duran menos que
    # varias capturas PNG. Observar cada presentación directamente en SDL.
    canvas.evaluate("""(src,[street,shop,hero])=>{
        const sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        const wave=new Float32Array(2048);
        const s=window.observed={events:[],peak:0,arrived:false};
        window.timer=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const data=ctx.getImageData(0,0,320,144).data;
            const pixel=(x,y)=>{
                const i=4*(320*y+x);
                return data[i]*65536+data[i+1]*256+data[i+2];
            };
            const state=([x,y,w,h,open,closed],name)=>{
                const match=(rgb,i)=>pixel(x+i%w,y+Math.floor(i/w))===rgb;
                if(open.every(match))return name+'+';
                if(closed.every(match))return name+'-';
            };
            let current=state(shop,'381');
            for(let camera=0;!current&&camera<=160;camera+=8){
                current=state([street[0]-camera,...street.slice(1)],'452');
                if(current)s.camera=camera;
            }
            if(current&&current!==s.events.at(-1))s.events.push(current);
            if(current==='381-'&&!s.closedAt){
                s.arrived=hero.every(([x,y,rgb])=>pixel(x,y)===rgb);
                s.closedAt=performance.now();
            }
            // LS 200 espera un segundo tras el cierre antes de la música.
            if(window.meter&&s.arrived&&performance.now()-s.closedAt<600){
                meter.getFloatTimeDomainData(wave);
                for(const v of wave)s.peak=Math.max(s.peak,Math.abs(v));
            }
        },12);
    }""",[street,shop,arrival()])

    def wait(condition):
        try:
            page.wait_for_function('()=>'+condition,timeout=9000)
        except Exception as exc:
            raise AssertionError((condition,page.evaluate('observed'),errors)) from exc

    key('o')
    click(227,78)
    wait("observed.events.at(-1)==='452+'")
    page.wait_for_timeout(650)  # Dejar terminar el sonido de la apertura exterior.
    click(225-page.evaluate('observed.camera'),77)
    wait('observed.closedAt')
    assert page.evaluate('observed.arrived'),page.evaluate('observed')
    assert page.evaluate('observed.events.slice(-3)')==['452+','381+','381-']
    wait('observed.peak>0.001')
    key('o')
    click(102,66)
    wait("observed.events.at(-1)==='381+'")
    page.wait_for_timeout(200)
    click(102,66)
    wait("observed.events.at(-1)==='452-'")
    assert page.evaluate('observed.events.slice(-3)')==['381+','452+','452-']
    page.evaluate('clearInterval(window.timer)')
    assert not errors,errors
    browser.close()
    print('OK 452 y 381, cierre al llegar a (122,106), sonido y salida a la calle')
