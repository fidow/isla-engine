"""Sala 29. Paletas de LS 207 y 208 y restauración al interrumpir la visión."""
from color_vga import vga_int
import json
from pathlib import Path
from time import monotonic
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=[vga_int(c) for c in json.loads((root/'assets/palettes/0029.json').read_bytes())]
# LS 209 asigna un color a todos los índices salvo el cero, que recibe otro.
def pairs(indices):
    return [sorted((palette[a],palette[b])) for a,b in indices]

blue=pairs([(1,0),(9,1),(3,9)])
green=pairs([(2,0),(10,2),(15,10)])

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    # Leer el último cuadro de SDL sin depender de la velocidad de las
    # capturas PNG. Se excluyen la insignia F8 y los verbos del inventario.
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
        const sample=document.createElement('canvas');
        sample.width=64;
        sample.height=24;
        const ctx=sample.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.colors=()=>{
            const source=document.querySelector('canvas');
            ctx.drawImage(source,0,source.height*.1,source.width,source.height*.6,0,0,64,24);
            const data=ctx.getImageData(0,0,64,24).data;
            const colors=new Set();
            for(let i=0;i<data.length;i+=4)colors.add(data[i]*65536+data[i+1]*256+data[i+2]);
            return [...colors].sort((a,b)=>a-b);
        };
        setInterval(()=>{
            if(!window.samples)return;
            const colors=window.colors();
            if(colors.length===2)window.samples.push(colors);
        },10);
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(300)

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def normal():
        colors=page.evaluate('window.colors()')
        assert len(set(colors).intersection(palette))>10,(colors,errors)

    page.wait_for_timeout(500)
    press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Partida previa a la adivinación de meathook.py, con las tres pruebas y la nota.
    state[2:5]=['29','122','106']
    state[7]=state[8]='1'
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[-103]='2'
    state[-44:-42]=['1','1']
    state[-47:-45]=['1','1']
    state[-41]='1'
    state[-10]='3'
    state[-6]='1'
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-65:-60]=['65535','65535','0','4','0']
    state[-83]=state[-80]='1'
    state[-15:-12]=['2','2','2']
    state[-104]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(1200)
    press('p')
    click(244,111)
    page.wait_for_timeout(3900)
    press('Escape')
    before=save()
    assert before[2]=='29' and before[72]=='1' and before[81].split('/')[0]=='0',before

    for interrupt in (False,True):
        if interrupt:
            page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(before)+'\n')
            page.click('#load')
            page.wait_for_timeout(1000)
        click(290,116)
        page.wait_for_timeout(2600)
        for key in ('Escape','2','Escape','2','Escape'):
            press(key)
        normal()
        page.evaluate('window.samples=[]')
        page.keyboard.press('1')
        until=monotonic()+35
        target=blue if interrupt else green
        while monotonic()<until:
            observed=page.evaluate('window.samples')
            if any(colors in target for colors in observed):break
            click(60,25)
            page.wait_for_timeout(90)
        else:raise AssertionError((interrupt,observed,errors))
        if interrupt:
            page.keyboard.press('Escape')
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.wait_for_function("""()=>{
            Module._save_slot();
            return localStorage.getItem('isla.coast.save')!==null;
        }""",polling=250,timeout=20000)
        observed=page.evaluate('()=>{const result=window.samples;window.samples=null;return result}')
        normal()
        blues=[i for i,c in enumerate(observed) if c in blue]
        greens=[i for i,c in enumerate(observed) if c in green]
        assert blues and not errors,(observed,errors)
        assert greens and max(blues)<min(greens),observed
        after=save()
        assert after[2:5]==['29','200','107'],after
        assert after[81].split('/')[0]==('1' if interrupt else '2'),after
        print('Escape' if interrupt else 'Visión completa',len(blues),len(greens),flush=True)
    browser.close()
