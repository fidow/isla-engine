"""Capturas del juego a resolución lógica, sin redondeos por el tamaño CSS."""
from base64 import b64decode
from io import BytesIO

from PIL import Image


def preserve_canvas(page):
    page.add_init_script("""
        const get=HTMLCanvasElement.prototype.getContext;
        HTMLCanvasElement.prototype.getContext=function(type,options){
            if(type.includes('webgl'))options={...options,preserveDrawingBuffer:true};
            return get.call(this,type,options);
        };
    """)


def snapshot(canvas):
    data=canvas.evaluate("""src=>{
        const c=document.createElement('canvas');
        c.width=320;c.height=200;
        const ctx=c.getContext('2d');
        ctx.imageSmoothingEnabled=false;
        ctx.drawImage(src,0,0,320,200);
        return c.toDataURL().split(',')[1];
    }""")
    with Image.open(BytesIO(b64decode(data))) as image:
        return image.convert('RGB')
