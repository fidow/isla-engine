"""Salas 78 y 45. Salida del invitado, giro del novio y marcha al altar."""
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

def scene(room):
    palette=[int(c,16) for c in json.loads((assets/f'palettes/{room:04}.json').read_bytes())]
    with Image.open(assets/f'backgrounds/{room:04}.png') as art:
        wall=palette[art.getpixel((17,62))]
    # Colores exclusivos de cada traje en estas dos salas.
    return dict(room=room,wall=wall,hero=[palette[i] for i in (245,237,216,210,255)],
                groom=[palette[i] for i in (224,236,225,226,223,254,247)])

def jacket(frame):
    # El torso inferior de LeChuck queda fuera de las capas de cara y pelo.
    suit=json.loads((assets/'animations/0032.json').read_bytes())
    c=suit['frames'][frame]
    w,h=c['w']*100//255,c['h']*100//255
    points=[]
    with Image.open(assets/'sprites/0032.png') as sheet:
        for j in range(h//2,h):
            for i in range(w):
                p=sheet.getpixel((c['u']+i*c['w']//w,c['v']+j*c['h']//h))
                if p:
                    points.append([172+int(c['x']*100/255)+i,101+int(c['y']*100/255)+j,
                                   int(palette[suit['palette'][p]],16)])
    assert len(points)>20
    return points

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

    # Conservar ambos movimientos durante los diez pasos del plano lejano
    # y el corte al altar, incluso si Chromium omite un fotograma.
    page.evaluate("""({rooms,back,front})=>{
        const source=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320;
        sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.walk=[];
        function scan(){
            ctx.drawImage(source,0,0,320,200);
            const bytes=ctx.getImageData(0,0,320,144).data;
            function at(x,y){
                const k=4*(y*320+x);
                return bytes[k]*65536+bytes[k+1]*256+bytes[k+2];
            }
            const scene=rooms.find(s=>s.wall===at(17,62));
            if(!scene)return;
            const matches=points=>points.every(([x,y,c])=>at(x,y)===c);
            const facing=matches(back)?'back':matches(front)?'front':'';
            const hero=[320,144,0,0],groom=[320,144,0,0];
            for(let y=50;y<144;y++)for(let x=75;x<225;x++){
                const pixel=at(x,y);
                const b=scene.hero.includes(pixel)?hero:scene.groom.includes(pixel)?groom:null;
                if(!b)continue;
                b[0]=Math.min(b[0],x);
                b[1]=Math.min(b[1],y);
                b[2]=Math.max(b[2],x);
                b[3]=Math.max(b[3],y);
            }
            walk.push([scene.room,facing,hero,groom]);
        }
        scan();
        window.timer=setInterval(scan,12);
    }""",{'rooms':[scene(78),scene(45)],'back':jacket(16),'front':jacket(8)})
    page.keyboard.press('4')
    page.wait_for_timeout(220)
    page.keyboard.press('Escape')
    page.wait_for_timeout(1800)
    walk=page.evaluate('()=>{clearInterval(timer);return walk}')
    church=[(face,h[3]) for room,face,h,g in walk if room==78]
    altar=[(h,g) for room,face,h,g in walk if room==45]
    print('Iglesia',list(dict.fromkeys(church)),'Altar',altar[:1],altar[-1:],flush=True)
    assert church and church[0][0]=='back' and church[0][1]>=139,errors
    advance={foot for face,foot in church if face=='front'}
    assert len(advance)>=3 and min(advance)<=126,advance
    assert altar,errors
    def center(box):return (box[0]+box[2])//2
    # Al entrar, Guybrush (140,160) está recortado y el novio (184,105)
    # aún no ha descendido. En los pasos siguientes ambos quedan visibles.
    h,g=altar[0]
    assert 129<=center(h)<=145 and h[1]>=105 and h[3]>=140,(h,g)
    assert 178<=center(g)<=188 and 103<=g[3]<=113,(h,g)
    assert len({center(h) for h,g in altar})>=4 and len({g[3] for h,g in altar})>=4
    h,g=altar[-1]
    assert abs(center(h)-110)<=2 and h[3]==131,h
    assert abs(center(g)-178)<=2 and g[3]==131,g
    assert not errors,errors
    browser.close()
