"""Comprueba la receta con y sin reducción de destellos en la compilación web."""
from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
from io import BytesIO
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for preference in ('no-preference','reduce'):
        page=browser.new_page(viewport={'width':960,'height':750},reduced_motion=preference)
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        # Conservar el último fotograma en el navegador de prueba entre actualizaciones de SDL.
        page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
        const sample=document.createElement('canvas');
        sample.width=32;sample.height=14;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        setInterval(()=>{
            if(!window.samples)return;
            const source=document.querySelector('canvas');
            // Dejar fuera la insignia F8 y la zona de inventario.
            ctx.drawImage(source,0,source.height*.1,source.width,source.height*.6,0,0,32,14);
            const rgb=ctx.getImageData(0,0,32,14).data;
            const colors=new Set();
            for(let i=0;i<rgb.length;i+=4)colors.add(rgb[i]*65536+rgb[i+1]*256+rgb[i+2]);
            samples.push([...colors].sort((a,b)=>a-b));
        },12);
        """)
        page.goto('http://127.0.0.1:8138/')
        page.wait_for_selector('#debug:enabled',timeout=60000)
        canvas=page.locator('canvas')
        def click(x,y):
            box=canvas.bounding_box()
            canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.keyboard.press('F8')
        page.wait_for_timeout(300)
        click(100,32)
        page.wait_for_timeout(250)
        page.keyboard.press('5')
        page.wait_for_timeout(500)
        inventory=0
        if preference=='reduce':
            # OC 176 con 892. Guardar la pérdida sin avanzar la receta y
            # completar después los ocho ingredientes desde la partida cargada.
            def tool_row():
                page.wait_for_timeout(250)
                with Image.open(BytesIO(canvas.screenshot())) as raw:
                    image=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
                    return image.crop((157,171,310,180))
            page.keyboard.press('u')
            click(196,94)
            for _ in range(2):click(85,193)
            assert len(set(tool_row().getdata()))>1
            click(172,174)
            page.wait_for_timeout(1300)
            assert tool_row().getbbox() is None
            page.click('#save')
            page.wait_for_timeout(200)
            page.keyboard.press('F8')
            page.wait_for_timeout(220)
            page.keyboard.press('5')
            page.wait_for_timeout(350)
            for _ in range(2):click(85,193)
            assert len(set(tool_row().getdata()))>1
            page.click('#load')
            page.wait_for_timeout(350)
            for _ in range(2):click(85,193)
            assert tool_row().getbbox() is None
            inventory=2
        for slot,row in [(1,1),(4,3),(4,1),(3,0),(4,2),(3,4),(2,0),(3,3)]:
            while inventory!=slot:
                click(85,193)
                inventory=(inventory+1)%6
            page.keyboard.press('u')
            click(176,156+9*row)
            if (slot,row)==(3,3):
                page.evaluate('window.samples=[]')
                click(196,94)
                break
            click(196,94)
            page.wait_for_timeout(1400 if slot==1 else 600)
            page.keyboard.press('Escape')
            page.wait_for_timeout(120)
        page.wait_for_timeout(2400)
        frames=page.evaluate('window.samples')
        flashes=[p for p in frames if p in ([0,0xab00],[0xab00,0x57ff57],[0x57ff57,0xffffff])]
        def capture(name):
            data=canvas.screenshot(path=root/'build'/f'{name}-{preference}.png')
            with Image.open(BytesIO(data)) as im:
                return im.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        vapour=capture('vapor')
        # La secuencia debe haber comenzado también con los destellos desactivados.
        assert vapour.crop((0,150,320,200)).getbbox() is None
        assert frames and not errors,errors
        assert bool(flashes)==(preference=='no-preference'),(preference,flashes,[p for p in frames if len(p)<5][:10])
        assert len(frames[-1])>10
        page.keyboard.press('Escape')
        page.wait_for_timeout(500)
        asleep=capture('receta')
        floor=(153,128,220,142)
        assert asleep.crop(floor).tobytes()!=vapour.crop(floor).tobytes()
        if preference=='no-preference':sleeping_pose=asleep.crop(floor).tobytes()
        else:assert asleep.crop(floor).tobytes()==sleeping_pose
        page.close()
        print('OK',preference,len(flashes),'fotogramas de destello observados')
    browser.close()
