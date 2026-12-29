from color_vga import vga_bytes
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
    # Los dos barridos, el menú del sheriff y la fauna comparten generador.
    # Un clic real que se adelante un paso puede cambiar el siguiente pez.
    # Controlar el tiempo de SDL permite cotejar la misma ruta paso a paso.
    page.add_init_script("""
        const realNow=performance.now.bind(performance);
        const origin=Date.now()-realNow();
        let held=null;
        performance.now=()=>held??realNow();
        Date.now=()=>Math.floor(origin+performance.now());
        const frame=()=>new Promise(resolve=>requestAnimationFrame(resolve));
        window.holdPier=async()=>{
            held=Math.ceil(performance.now())+0.125;
            await frame();
            await frame();
        };
        window.pierCycles=async count=>{
            // Dejar que SDL procese la entrada sin avanzar la simulación.
            await frame();
            await frame();
            // Un ciclo de tres pasos por cuadro. Incluso si el navegador
            // agrupa dos cuadros no se alcanza el límite de SDL de 250 ms.
            while(count-->0){
                held+=100;
                await frame();
            }
            await frame();
        };
    """)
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
        cycles(24)
        save(room)
    def cycles(count):
        page.evaluate('n=>window.pierCycles(n)',count)
    def press(key):
        page.keyboard.press(key)
        cycles(4)
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[-103]='2'
    # Empezar con los registros de arranque y fase 0. El tiempo que se
    # tarde en preparar la página no forma parte del recorrido.
    state[150]='0'
    page.evaluate('window.holdPier()')
    load(53,114,108)
    press('o')
    click(87,66)
    cycles(54)
    snap('pier-door')
    press('1')
    cycles(4)
    snap('pier-reply')
    press('Escape')
    snap('pier-silence')
    cycles(22)
    snap('pier-threat')
    press('Escape')
    press('Escape')
    cycles(6)
    snap('pier-sea')
    click(295,83)
    # Nueve ciclos de marcha y el retorno de WaitForActor.
    cycles(13)
    snap('pier-tied')
    def frame(name):
        return Image.open(root/'build'/f'pier-{name}.png').convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def caption(image):
        return sum(min(image.getpixel((x,y)))>220 for x in range(320) for y in range(16,87))
    sheriff=tuple(vga_bytes(json.loads((root/'assets/palettes/0083.json').read_bytes())[12]))
    def sheriff_text(name):
        return list(frame(name).crop((0,43,320,74)).getdata()).count(sheriff)
    assert sheriff_text('threat')>sheriff_text('silence')+80
    assert caption(frame('tied'))>caption(frame('sea'))+60
    press('Escape')
    press('p')
    click(126,120)
    cycles(65)
    # La salida recorre la escalera y el ascenso antes del reencuentro.
    # Escape durante la subida no salta la conversación posterior.
    pink=tuple(vga_bytes(json.loads((root/'assets/palettes/0083.json').read_bytes())[13]))
    until=monotonic()+25
    while monotonic()<until:
        cycles(3)
        image=Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if list(image.crop((0,43,320,84)).getdata()).count(pink)>80:break
    else:
        snap('pier-ascent-error')
        raise AssertionError(('No apareció la bienvenida de la gobernadora',errors))
    snap('pier-return')
    press('Escape')
    # Franja única del paisaje del muelle. Evita la puerta, el personaje
    # y los avisos de guardado y distingue el encuadre fijo del centrado.
    palette=[vga_bytes(c) for c in json.loads((root/'assets/palettes/0033.json').read_bytes())]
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
    cycles(16)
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
    # La traza nativa de pueblo.cpp mide 4 sorteos de SC 141 y 15 del
    # menú. Los peces consumen 29 al entrar y 62 en los 306 pasos de agua.
    # Se suman los dos barridos de 90 sorteos, al caer y al volver al muelle.
    assert '0:3:1991330159:3819574638' in result,('Azar del recorrido',result)
    previous=result[:-2]
    assert previous[-14]=='2' and previous[-93]=='1',result
    def check_camera(name):
        snap('pier-'+name)
        assert frame(name).crop((0,52,320,72)).tobytes()==reference,(name,errors)
    check_camera('derecha')
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.evaluate('window.holdPier()')
    page.click('#load')
    cycles(0)
    assert dock_save()==result and not errors
    check_camera('derecha-carga')
    click(98,132)  # Avanzar dentro del intervalo sin cruzar x=726.
    cycles(17)
    moved=dock_save()
    assert moved[3]=='650' and moved[-2:]==['DOCK','566'],moved
    check_camera('derecha-paseo')
    assert not errors,errors
    browser.close()
