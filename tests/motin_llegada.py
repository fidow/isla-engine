"""LS 204. Comprueba los dos paneos de la llegada en el lienzo WebAssembly."""
from color_vga import vga_int
import json
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
palette=[vga_int(color) for color in json.loads((assets/'palettes/0019.json').read_bytes())]
with Image.open(assets/'backgrounds/0019.png') as background:
    # La ventana de la franja superior no toca actor, diálogo ni insignia F8.
    marks=[[palette[p] for p in background.crop((x+38,15,x+88,16)).getdata()]
           for x in range(193)]
assert len({tuple(mark) for mark in marks})==193

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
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
    page.wait_for_timeout(500)
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    page.keyboard.press('ArrowRight')
    page.keyboard.press('ArrowRight')
    page.wait_for_timeout(250)
    page.keyboard.press('6')
    page.wait_for_timeout(500)
    canvas.evaluate("""(src,marks)=>{
        const c=document.createElement('canvas');
        c.width=320;c.height=200;
        const ctx=c.getContext('2d',{willReadFrequently:true});
        ctx.imageSmoothingEnabled=false;
        window.trace=[];
        setInterval(()=>{
            ctx.drawImage(src,0,0,320,200);
            const rgb=ctx.getImageData(38,15,50,1).data;
            const x=marks.findIndex(row=>row.every((value,i)=>
                value===((rgb[4*i]<<16)|(rgb[4*i+1]<<8)|rgb[4*i+2])));
            if(x<0||x===trace.at(-1))return;
            trace.push(x);
        },16);
    }""",marks)
    page.wait_for_timeout(300)
    assert page.evaluate("trace.at(-1)") == 192
    box=canvas.bounding_box()
    def click(x,y):
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    page.keyboard.press('t')
    click(26,118)
    page.wait_for_function('trace.indexOf(0)>=0 && trace.at(-1)===104',timeout=12000)
    page.wait_for_function('trace.at(-1)===0',timeout=25000)
    trace=page.evaluate('trace')
    pan=trace[trace.index(0):]
    expected=list(range(0,105,8))+list(range(96,-1,-8))
    # El navegador puede omitir un cuadro al presentar la salida, pero cada
    # borde observado debe corresponder al siguiente tramo del barrido.
    it=iter(expected)
    assert len(pan)>=20 and all(x in it for x in pan),pan
    print('LS 204 · bordes de cámara en la cubierta',pan)
    browser.close()
