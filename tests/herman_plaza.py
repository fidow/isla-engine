"""Sala 12, LS 208/209. Visita de Herman junto a la cabeza, salvo si sigue el mono."""
from color_vga import vga_int
import json
from io import BytesIO
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image
from tipografia import speech_pattern

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/herman.json').read_bytes())
palette=[vga_int(c) for c in json.loads((assets/'palettes/0012.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')

def letters(message,x=0,y=0):
    points=[]
    for ch in message:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return points

def greeting(key):
    # Herman queda 30 píxeles a la izquierda de Guybrush, centrado por la cámara.
    message=lines['herman'+key][0]
    return [(x,y,c) for (x,y),c in speech_pattern(message,130,53).items()]

options=[]
for i,key in enumerate(('05E8','0638','0727')):
    y=172+9*i
    options+=letters(str(i+1),1,y)+letters(lines['herman'+key][0],12,y)

def color(costume,index):
    suit=json.loads((assets/f'animations/{costume:04}.json').read_bytes())
    return palette[suit['palette'][index]]

herman,monkey=color(75,13),color(6,8)
with Image.open(assets/'backgrounds/0012.png') as art:
    assert not {herman,monkey}.intersection(palette[i] for i in set(art.tobytes()))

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
    def camera_center():
        # En F8 la partida se guarda en memoria. Localizamos el fondo visible.
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        with Image.open(assets/'backgrounds/0012.png') as art:
            pixels=[(x,y,int.from_bytes(bytes(frame.getpixel((x,y))),'big'))
                    for x in range(10,310,5) for y in range(22,76,6)]
            def score(center):
                return sum(palette[art.getpixel((center-160+x,y))]==c for x,y,c in pixels)
            best=max(range(160,801),key=score)
            assert score(best)>len(pixels)//2,best
            return best
    def start(key):
        page.keyboard.press('F8')
        page.wait_for_timeout(250)
        tap(226,32)
        page.wait_for_timeout(250)
        page.keyboard.press(key)
        page.wait_for_timeout(450)
        assert camera_center()==626
        page.evaluate("""({herman,monkey,first,second,menu,verbs,ink})=>{
            const src=document.querySelector('canvas'), sample=document.createElement('canvas');
            sample.width=320;
            sample.height=200;
            const ctx=sample.getContext('2d',{willReadFrequently:true});
            ctx.imageSmoothingEnabled=false;
            window.visit={path:[],ape:false,greeted:false};
            function scan(){
                ctx.drawImage(src,0,0,320,200);
                const bytes=ctx.getImageData(0,0,320,200).data;
                function at(x,y){
                    const k=4*(y*320+x);
                    return bytes[k]*65536+bytes[k+1]*256+bytes[k+2];
                }
                let sum=0,count=0,ape=0;
                for(let y=70;y<144;y++)for(let x=0;x<320;x++){
                    const value=at(x,y);
                    if(value===herman){sum+=x;count++;}
                    if(value===monkey)ape++;
                }
                visit.visible=count>=5;
                if(visit.visible)visit.path.push(Math.round(sum/count));
                if(ape>=5)visit.ape=true;
                function speech(points){
                    return points.every(([u,v,c])=>at(u,v)===ink[c===1?14:0]);
                }
                visit.first=speech(first);
                visit.second=speech(second);
                if(visit.first || visit.second)visit.greeted=true;
                visit.menu=menu.every(([x,y])=>[ink[11],ink[14]].includes(at(x,y)));
                visit.control=verbs.every(([x,y])=>at(x,y)===ink[2]);
            }
            scan();
            window.timer=setInterval(scan,25);
        }""",{'herman':herman,'monkey':monkey,'first':greeting('0155'),'second':greeting('0184'),
              'menu':options,'verbs':letters('Abrir',2,153),'ink':palette[:16]})
        tap(230,134)

    start('2')
    page.wait_for_function('visit.first && visit.visible',timeout=12000)
    tap(32,38)
    page.wait_for_function('visit.second',timeout=5000)
    tap(32,38)
    page.wait_for_function('visit.menu',timeout=5000)
    # La orden de marcha interrumpida por LS 209 deja a Guybrush en (690, 133).
    assert camera_center()==690
    arrival=page.evaluate('visit.path.splice(0)')
    assert min(arrival)<30 and max(arrival)>110,arrival
    tap(42,193)
    page.wait_for_timeout(300)
    page.keyboard.press('Escape')
    page.wait_for_function('!visit.visible && visit.control',timeout=9000)
    result=page.evaluate('()=>{clearInterval(timer);return visit}')
    assert not result['ape'] and result['path'][0]>110 and result['path'][-1]<30,result
    assert camera_center()>=684
    print('Herman entra, saluda y se marcha tras la tercera respuesta',flush=True)

    start('3')
    page.wait_for_timeout(5400)
    result=page.evaluate('()=>{clearInterval(timer);return visit}')
    assert camera_center()>=684
    assert result['ape'] and result['control'],result
    assert not result['path'] and not result['greeted'],result
    assert not errors,errors
    browser.close()
    print('Con el mono no aparece Herman')
