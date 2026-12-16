"""Sala 30 a 34. Seguir al tendero y reconocer su paso por el arco 442."""
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=json.loads((assets/'palettes/0034.json').read_bytes())
keeper=json.loads((assets/'animations/0028.json').read_bytes())
colors=[int(palette[index],16) for index in keeper['palette']]

def first_step():
    # Acción de caminar hacia la derecha del traje 28. Componer las capas
    # antes de quitar los píxeles ocultos por la fachada y el arco.
    # La caja de navegación junto al arco tiene escala fija 75. Los tres
    # pasos de este tramo no llegan al cambio de fotograma del quinto tick.
    scale=75
    pixels={}
    with Image.open(assets/'sprites/0028.png') as atlas:
        for layer in keeper['actions']['9'].values():
            if not layer or not isinstance(layer['frames'][0],int):continue
            cell=keeper['frames'][layer['frames'][0]]
            w,h=[max(1,cell[k]*scale//255) for k in ('w','h')]
            dx,dy=[int(cell[k]*scale/255) for k in ('x','y')]
            for j in range(h):
                for i in range(w):
                    u=cell['u']+i*cell['w']//w
                    v=cell['v']+j*cell['h']//h
                    color=atlas.getpixel((u,v))
                    if color:pixels[dx+i,dy+j]=colors[color]
    with Image.open(assets/'masks/0034-1.png') as mask:
        # Cámara 480. El segundo paso queda casi oculto detrás del arco.
        x,y=752,127
        points=[[4*((y+j-72)*80+x+i-720),color] for (i,j),color in pixels.items()
                if not mask.getpixel((x+i,y+j))]
        assert len(points)>40
        return points

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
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
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def wait(room,condition):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(120)
            data=save()
            if data and data[2]==str(room) and condition(data):return data
        raise AssertionError((room,data,errors))

    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(280)

    page.wait_for_timeout(500)
    press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Ya conoce la primera prueba y puede preguntar por la maestra.
    state[2:5]=['30','232','135']
    state[7]=state[196]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    wait(30,lambda s:s[64]=='0')
    press('t')
    click(290,110)
    page.wait_for_timeout(550)
    press('Escape')
    press('1')
    press('Escape')
    away=wait(30,lambda s:s[64]=='1')
    assert away[163]=='0',away
    press('o')
    click(75,109)
    ready=wait(30,lambda s:s[163]=='1')
    assert '@TRAIL' in ready and ready[ready.index('@TRAIL')+1]=='34',ready

    # El tendero puede cruzar antes de que el jugador termine de entrar.
    # Muestrear desde antes del clic, independientemente de los guardados.
    page.evaluate("""points=>{
        const source=document.querySelector('canvas');
        const sample=document.createElement('canvas');
        sample.width=80;
        sample.height=64;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.matches=0;
        window.sampler=setInterval(()=>{
            const w=source.width/320,h=source.height/200;
            ctx.drawImage(source,240*w,72*h,80*w,64*h,0,0,80,64);
            const rgb=ctx.getImageData(0,0,80,64).data;
            let count=0;
            for(const [i,color] of points)
                if(rgb[i]*65536+rgb[i+1]*256+rgb[i+2]===color)count++;
            window.matches=Math.max(window.matches,count);
        },6);
    }""",first_step())
    def trail(s):
        i=s.index('@TRAIL')
        return list(map(int,s[i+1:i+4]))
    # Si Chromium omitió el único cuadro visible, repetir la salida desde
    # el guardado real de la puerta, sin alterar los tiempos de la simulación.
    for attempt in range(3):
        if attempt:
            page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(ready)+'\n')
            page.click('#load')
            page.wait_for_timeout(650)
        click(75,109)
        street=wait(34,lambda s:'@TRAIL' in s and trail(s)[0]==35)
        matches=page.evaluate('window.matches')
        if matches>=46:break
    page.evaluate('clearInterval(window.sampler)')
    print('Píxeles del tendero',matches,'seguimiento',trail(street),flush=True)
    assert matches>=46 and trail(street)[2]==0,(matches,street,errors)
    click(290,100)
    low=wait(35,lambda s:'@TRAIL' in s and trail(s)[0]==33)
    assert '@THEME' in low and trail(low)[2]==0,low
    print('Seguimiento tras el arco',trail(low))
    assert not errors,errors
    browser.close()
