"""Reintentos del final. Vencimiento mientras se mira al rival y segunda caída por clic."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright
from PIL import Image

assets=Path(__file__).resolve().parents[1]/'assets'
costume=json.loads((assets/'animations/0102.json').read_bytes())

def message(key,center,y):
    line=json.loads((assets.parent/'game/dialogues/desenlace.json').read_bytes())[key][0]
    glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
    width=sum(glyphs[c]['w'] for c in line)
    x=min(center-width//2,317-width)
    points=[]
    with Image.open(assets/'fonts/1.png') as sheet:
        for c in line:
            g=glyphs[c]
            for j in range(g['h']):
                for i in range(g['w']):
                    if sheet.getpixel((g['u']+i,g['v']+j)):
                        points.append((x+g['x']+i,y-10+g['y']+j))
            x+=g['w']
    return points

def scene(room,x,y,camera=0):
    palette=[int(c,16) for c in json.loads((assets/f'palettes/{room:04}.json').read_bytes())]
    with Image.open(assets/f'backgrounds/{room:04}.png') as art:
        sky=[[u,v,palette[art.getpixel((u+camera,v))]] for u,v in
             [(15,26),(45,24),(254,23),(302,61)]]
    return dict(room=room,x=x-camera,y=y,sky=sky,
                colors=[palette[i] for i in costume['palette']],ink=palette[2])

def frames():
    with Image.open(assets/'sprites/0102.png') as sheet:
        for cell in costume['frames']:
            points=[]
            for j in range(cell['h']):
                for i in range(cell['w']):
                    color=sheet.getpixel((cell['u']+i,cell['v']+j))
                    dx=cell['x']+i
                    # El adversario puede tapar el extremo izquierdo.
                    if color and dx>=-25:points.append((dx,cell['y']+j,color))
            assert len(points)>150
            yield points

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
        bounds=canvas.bounding_box()
        canvas.tap(position={'x':x*bounds['width']/320,'y':y*bounds['height']/200})
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    tap(27,162)
    page.wait_for_timeout(250)
    page.keyboard.press('5')
    page.wait_for_timeout(400)

    # Los fotogramas de la caída pueden durar un solo paso del juego.
    page.evaluate("""({rooms,frames,text})=>{
        const source=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.sequence=[];
        window.speech={};
        function scan(){
            ctx.drawImage(source,0,0,320,200);
            const data=ctx.getImageData(0,0,320,200).data;
            function at(x,y){
                const k=4*(y*320+x);
                return data[k]*65536+data[k+1]*256+data[k+2];
            }
            const scene=rooms.find(s=>s.sky.every(([x,y,c])=>at(x,y)===c));
            if(!scene)return;
            if(!speech.end){
                if(scene.room===59 && text.every(([x,y])=>at(x,y)===0xffffff)){
                    if(!speech.start)speech.start=performance.now();
                }else if(speech.start)speech.end=performance.now();
            }
            if(scene.room===85){sequence.push([85,false]);return;}
            let ink=0;
            for(let y=153;y<189;y++)for(let x=2;x<45;x++)
                if(at(x,y)===scene.ink)ink++;
            const ready=ink>50;
            function matches(points,height){
                let count=0;
                for(const [dx,dy,index] of points){
                    const y=scene.y+dy-height;
                    if(y<0 || y>=144)continue;
                    if(at(scene.x+dx,y)!==scene.colors[index])return false;
                    count++;
                }
                return count>50;
            }
            for(let height=0;height<scene.y;height+=20){
                const frame=frames.findIndex(f=>matches(f,height));
                if(frame>=0){sequence.push([scene.room,ready,frame,height]);return;}
            }
            sequence.push([scene.room,ready]);
        }
        scan();
        window.timer=setInterval(scan,12);
    }""",{'rooms':[scene(59,297,106,120),scene(43,186,133),scene(85,0,0)],
          'frames':list(frames()),'text':message('rival0033',177,45)})

    def check(room):
        page.wait_for_function("""room=>sequence.some(s=>s[0]===85)
            && sequence.at(-1)[0]===room && sequence.at(-1)[1]""",arg=room,timeout=24000)
        shots=page.evaluate('sequence.splice(0)')
        after=max(i for i,s in enumerate(shots) if s[0]==85)+1
        poses=[(s[2],s[3]) for s in shots[after:] if s[0]==room and len(s)==4]
        print('Sala',room,'traje 102, fotograma y altura',list(dict.fromkeys(poses)),flush=True)
        falling=[h for n,h in poses if n==0 and h>0]
        assert len(set(falling))>=2 and falling==sorted(falling,reverse=True),falling
        ground=[n for n,h in poses if h==0]
        assert 3 in ground and 6 in ground and 9 in ground,(room,ground,errors)
        assert ground.index(3)<ground.index(6)<ground.index(9),ground
        assert shots[-1][:2]==[room,True]

    assert page.evaluate('sequence[0].slice(0,2)')==[59,True]
    # F8 usa una ranura temporal. Medir sin escribir la partida ni parar el juego.
    # La prueba nativa contrasta los pasos 218 a 272, aquí observamos la pantalla.
    page.wait_for_timeout(6900)
    page.keyboard.press('l')
    page.wait_for_timeout(120)
    tap(106,89)
    page.wait_for_function('!!speech.start',timeout=2000)
    page.wait_for_function('!!speech.end',timeout=5500)
    duration=page.evaluate('speech.end-speech.start')
    print('Mirar al rival, duración de la frase en ms',duration,flush=True)
    assert 150<duration<3000,duration
    # El golpe debe seguir al corte de la frase sin otra orden del jugador.
    page.wait_for_function('sequence.some(s=>s[0]===85)',timeout=1900)
    check(59)
    tap(70,124)
    check(43)
    page.evaluate('clearInterval(timer)')
    # Comprobar el orden del vuelo inicial al abrir el tercer acceso de Final.
    page.keyboard.press('F9')
    page.wait_for_timeout(300)
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    tap(27,162)
    page.wait_for_timeout(250)
    page.keyboard.press('3')
    palette=json.loads((assets/'palettes/0085.json').read_bytes())
    for key,x,y,ink in [('yard0072',179,16,10),('yard00BD',260,70,14)]:
        page.wait_for_function("""([points,color])=>{
            const s=document.createElement('canvas');
            s.width=320;s.height=200;
            const ctx=s.getContext('2d');
            ctx.imageSmoothingEnabled=false;
            ctx.drawImage(document.querySelector('canvas'),0,0,320,200);
            const rgb=ctx.getImageData(0,0,320,200).data;
            return points.every(([x,y])=>{
                const i=4*(y*320+x);
                return rgb[i]*65536+rgb[i+1]*256+rgb[i+2]===color;
            });
        }""",arg=[message(key,x,y),int(palette[ink],16)],timeout=10000)
        print('Rótulo de la persecución',key,flush=True)
    assert not errors,errors
    browser.close()
