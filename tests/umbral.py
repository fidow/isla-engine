"""Cruce del umbral de la cocina con el cocinero detrás de la cortina."""
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')||''").split()

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['28','593','128']
    state[7]='1'
    state[207:211]=['0','0','0','1','@CURTAIN','@DETOUR','114','130','0']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(650)
    initial=save()
    assert initial[2:5]==state[2:5] and '@CURTAIN' in initial,initial[:6]
    # Vigilar la franja derecha de la puerta mientras el fondo sigue siendo el bar.
    page.evaluate("""()=>{
        const source=document.querySelector('canvas'), sample=document.createElement('canvas');
        sample.width=320; sample.height=200;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        function read(){
            ctx.drawImage(source,0,0,320,200);
            return new Uint32Array(ctx.getImageData(0,0,320,144).data.buffer);
        }
        const base=read();
        window.crossingFrames=[];
        window.watchDoor=setInterval(()=>{
            const data=read();
            let changed=0,wall=0;
            for(let y=70;y<126;y++)
                for(let x=277;x<320;x++)if(data[y*320+x]!==base[y*320+x])changed=Math.max(x,changed);
            for(let i=0;i<320*40;i++)wall+=data[i]!==base[i];
            if(wall<100)window.crossingFrames.push(changed);
            else clearInterval(window.watchDoor);
        },16);
    }""")
    click(284,92)
    page.wait_for_timeout(1400)
    frames=page.evaluate("clearInterval(window.watchDoor);window.crossingFrames")
    kitchen=save()
    assert kitchen[2:5]==['41','51','129'],(kitchen[:6],frames,errors)
    # La pared oculta al protagonista a la derecha del vano.
    assert max(frames,default=0)>=296 and max(frames)<=299,frames
    assert any(284<=x<296 for x in frames[:frames.index(max(frames))]),frames
    click(40,100)
    page.wait_for_timeout(1100)
    back=save()
    assert back[2]=='28' and '@CURTAIN' not in back,back[:6]
    assert not errors,errors
    print('OK umbral, cocina y vuelta al bar',max(frames))
    browser.close()
