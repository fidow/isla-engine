"""Sala 89. Colores del traje 113, respuestas de Elaine y corte al muelle."""
from color_vga import vga_bytes, vga_int
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels

assets=Path(__file__).resolve().parents[1]/'assets'

palette=[vga_int(c) for c in json.loads((assets/'palettes/0089.json').read_bytes())]
costume=json.loads((assets/'animations/0113.json').read_bytes())
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
lines=json.loads((assets.parent/'game/dialogues/desenlace.json').read_bytes())
atlas=Image.open(assets/'fonts/1.png')

def label(key,x,y):
    message=lines[key][0]
    if x is None:return speech_pixels(message,220,y)
    pixels=[]
    for c in message:
        g=glyphs[c]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    pixels.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return pixels

def panel(room):
    colors=json.loads((assets/f'palettes/{room:04}.json').read_bytes())
    with Image.open(assets/f'backgrounds/{room:04}.png') as art:
        return b''.join(vga_bytes(colors[p]) for p in art.crop(box).tobytes())

box=(5,104,75,136)
portrait,pier=panel(89),panel(83)
choices=label('end021F',0,171)+label('end0263',0,181)
comment=label('end030A',None,8)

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
    tap(170,157)
    tap(117,91)

    def shot():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def menu(frame):
        return all(frame.getpixel(p) in ((0,170,0),(255,255,85)) for p in choices)

    # Bajo carga, el paso por el mapa, el cielo y el reencuentro puede
    # superar 50 s de reloj de pared antes de llegar al menú.
    until=monotonic()+90
    while monotonic()<until:
        frame=shot()
        if frame.crop(box).tobytes()==portrait and menu(frame):break
        key('Escape')
    else:raise AssertionError(('No apareció el menú de Elaine',errors))

    # El fondo no usa 3, 10 ni 11. El traje sí, con el 11 convertido en 10
    # en los fuegos verdes. Identificar cada figura por sus píxeles de índice 9
    # antes de comprobar los otros colores de la misma imagen.
    shapes=[]
    for action,_,pixels in sprites():
        if action==6 or not any(c in (3,11) for _,_,c in pixels):continue
        for sign in (1,-1):
            shape=sorted(((i if sign==1 else -i-1,j,c) for i,j,c in pixels),
                         key=lambda p:(p[2]==9,p[1],p[0]),reverse=True)
            shapes.append(shape)
    page.evaluate('''({palette,shapes})=>{
        const src=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        const index=new Map(palette.slice(0,16).map((rgb,i)=>[rgb,i]));
        window.observed={dark:false,light:false,white:false,rest:[]};
        window.sampler=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const bytes=ctx.getImageData(0,0,320,100).data;
            const at=(x,y)=>{
                const i=4*(y*320+x);
                return index.get(bytes[i]*65536+bytes[i+1]*256+bytes[i+2]);
            };
            for(let k=32000-1;k>=0;k--){
                const x=k%320, y=Math.floor(k/320), base=at(x,y);
                if(base!==9 && base!==2)continue;
                for(const shape of shapes){
                    const left=x-shape[0][0], top=y-shape[0][1];
                    if(top<0 || top>50 || left<0 || left>320)continue;
                    const mapped=new Map();
                    let match=true;
                    for(const [i,j,raw] of shape){
                        const u=i+left, v=j+top;
                        if(u<0 || u>=320 || v<0 || v>=100 || (v<11 && u>=270))continue;
                        const actual=at(u,v);
                        if(raw===9){
                            if(actual!==base){match=false;break;}
                        }else if(raw===3 || raw===11){
                            const key=raw===11 && base===2 ? 10 : raw;
                            if(mapped.has(key) && mapped.get(key)!==actual){match=false;break;}
                            mapped.set(key,actual);
                        }
                    }
                    if(!match || mapped.size===0)continue;
                    const values=new Set(mapped.values());
                    const result=window.observed;
                    if(values.size===1){
                        const value=values.values().next().value;
                        if(value===2 || value===3)result.dark=true;
                        if(value===10 || value===11)result.light=true;
                        if(value===15)result.white=true;
                    }
                    for(const [key,value] of mapped)
                        if(value===({10:6,3:12,11:7})[key] && !result.rest.includes(key))
                            result.rest.push(key);
                    return;
                }
                return;
            }
        },12);
    }''',{'palette':palette,'shapes':shapes})
    until=monotonic()+45
    while monotonic()<until:
        page.wait_for_timeout(300)
        phases=page.evaluate('window.observed')
        if phases['dark'] and phases['light'] and len(phases['rest'])==3:break
    else:raise AssertionError((phases,errors))
    page.evaluate('clearInterval(window.sampler)')
    print('Paleta del retrato',phases,flush=True)
    tap(100,185)
    until=monotonic()+12
    while monotonic()<until:
        frame=shot()
        if all(frame.getpixel(p)==(255,255,255) for p in comment):break
        page.wait_for_timeout(150)
    else:raise AssertionError(('No apareció la segunda respuesta',errors))
    assert frame.crop(box).tobytes()==portrait
    until=monotonic()+10
    while monotonic()<until:
        key('Escape')
        if shot().crop(box).tobytes()==pier:break
    else:raise AssertionError(('No apareció el muelle',errors))
    assert not errors,errors
    browser.close()
