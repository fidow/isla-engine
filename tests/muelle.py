from pathlib import Path
import io
import json
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    # Lienzo de 960 × 600, tres píxeles de navegador por píxel lógico.
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        print(record)
        return record
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(2400)
        save(room)
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[-103]='2'
    load(53,114,108)
    press('o')
    click(87,66)
    page.wait_for_timeout(5400)
    snap('pier-door')
    press('1')
    page.wait_for_timeout(400)
    snap('pier-reply')
    press('Escape')
    snap('pier-silence')
    page.wait_for_timeout(2250)
    snap('pier-threat')
    press('Escape')
    press('Escape')
    page.wait_for_timeout(600)
    snap('pier-sea')
    click(295,83)
    # Nueve ciclos de marcha y el retorno de WaitForActor.
    page.wait_for_timeout(1300)
    snap('pier-tied')
    def frame(name):
        return Image.open(root/'build'/f'pier-{name}.png').convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def caption(image):
        return sum(min(image.getpixel((x,y)))>220 for x in range(320) for y in range(16,87))
    sheriff=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0083.json').read_bytes())[12]))
    def sheriff_text(name):
        return list(frame(name).crop((0,43,320,74)).getdata()).count(sheriff)
    assert sheriff_text('threat')>sheriff_text('silence')+80
    assert caption(frame('tied'))>caption(frame('sea'))+60
    press('Escape')
    press('p')
    click(126,120)
    # La salida recorre la escalera y el ascenso antes del reencuentro.
    # Escape durante la subida no salta la conversación posterior.
    pink=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0083.json').read_bytes())[13]))
    until=monotonic()+25
    while monotonic()<until:
        image=Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if list(image.crop((0,43,320,84)).getdata()).count(pink)>80:break
    else:
        snap('pier-ascent-error')
        raise AssertionError(('No apareció la bienvenida de la gobernadora',errors))
    snap('pier-return')
    press('Escape')
    # Franja única del paisaje del muelle. Evita la puerta, el personaje
    # y los avisos de guardado y distingue el encuadre fijo del centrado.
    palette=[bytes.fromhex(c) for c in json.loads((root/'assets/palettes/0033.json').read_bytes())]
    with Image.open(root/'assets/backgrounds/0033.png') as bg:
        strip=bg.crop((552,52,872,72))
        reference=b''.join(palette[i] for i in strip.getdata())
    # Muestrear en el navegador para no perder la disolución de diez pasos
    # entre capturas. Cada uno de los 200 bloques debe estar entero o tapado.
    canvas.evaluate("""(src,ref)=>{
        const sample=document.createElement('canvas');
        sample.width=320; sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        const counts=window.dockBlocks=[];
        window.dockTimer=setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const rgba=ctx.getImageData(0,52,320,20).data;
            const shown=new Set(),covered=new Set();
            let count=0;
            for(let x=0;x<320;x+=8)for(let y=0;y<20;y+=4){
                const start=4*(320*y+x);
                let match=true,solid=true;
                for(let dy=0;dy<4;dy++)for(let dx=0;dx<8;dx++){
                    const p=320*(y+dy)+x+dx;
                    for(let c=0;c<3;c++){
                        if(rgba[4*p+c]!==ref[3*p+c])match=false;
                        if(rgba[4*p+c]!==rgba[start+c])solid=false;
                    }
                }
                if(match){shown.add(x);count++}
                else if(solid)covered.add(x);
                else return;
            }
            if(count===200 || (shown.size>=6 && covered.size>=6)){
                if(count!==counts.at(-1))counts.push(count);
                if(count===200)clearInterval(window.dockTimer);
            }
        },12);
    }""",list(reference))
    click(315,120)
    page.wait_for_function('window.dockBlocks.at(-1)===200',timeout=12000)
    blocks=page.evaluate("()=>{clearInterval(window.dockTimer);return window.dockBlocks}")
    assert len(blocks)>=3 and blocks==sorted(set(blocks)) and blocks[-1]==200,(blocks,errors)
    def dock_save():
        fields=save(33).split()
        at=fields.index('@FOLLOW')
        assert fields[at+1:at+3]==['552','1'] and int(fields[at+3]) in range(3),fields[at:]
        # El ídolo recogido bajo el agua reemplaza al del vestíbulo
        # y se guarda como primer objeto del inventario de Mêlée.
        assert fields[at+4:]==['@MELEEORDER','1','586'],fields[at:]
        return fields[:at]
    result=dock_save()
    assert result[3]=='566' and result[-2:]==['DOCK','566'],result
    # Los cuatro de SC 141 y los 90 del barrido son fijos. El número de
    # ciclos de la lista depende del tiempo que tarde Chromium en responder.
    # El ensayo nativo mide la apertura y la cadencia paso por paso.
    def advance(word,steps):
        for _ in range(steps):
            word=((word<<1)|(((word>>29)^(word>>30))&1))&0xffffffff
        return word
    a,b=1603571207,3127629559  # Estado tras 94 llamadas sin espera.
    for cycles in range(1,81):
        a,b=advance(a,8),advance(b,13)
        if f'0:3:{a}:{b}' in result:break
    else:raise AssertionError(('Espera del sheriff',result))
    print('Ciclos de espera del sheriff',cycles)
    previous=result[:-2]
    assert previous[-14]=='2' and previous[-93]=='1',result
    def check_camera(name):
        snap('pier-'+name)
        assert frame(name).crop((0,52,320,72)).tobytes()==reference,(name,errors)
    check_camera('derecha')
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(700)
    assert dock_save()==result and not errors
    check_camera('derecha-carga')
    click(98,132)  # Avanzar dentro del intervalo sin cruzar x=726.
    page.wait_for_timeout(1700)
    moved=dock_save()
    assert moved[3]=='650' and moved[-2:]==['DOCK','566'],moved
    check_camera('derecha-paseo')
    assert not errors,errors
    browser.close()
