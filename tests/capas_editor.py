"""Compara el lienzo, la selección y el arrastre con las capas del traje 0036."""
from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading

from PIL import Image
from playwright.sync_api import expect, sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server


def compose(model,sheet,step):
    image=Image.new('RGBA',(320,200))
    x,y=160,120
    for layer in ('4','5','6'):
        seq=model['actions']['6'][layer]['frames']
        cell=model['frames'][seq[step%len(seq)]]
        u,v,w,h=(cell[k] for k in ('u','v','w','h'))
        left,top=x+cell['x'],y+cell['y']
        image.alpha_composite(sheet.crop((u,v,u+w,v+h)),(left,top))
        x+=cell['dx']
        y-=cell['dy']
    return image,(left,top,w,h)


def exercise(page,model,sheet):
    page.wait_for_selector('#animationEditor:not([inert])')
    page.select_option('#costume','0036')
    expect(page.locator('#path')).to_contain_text('0036.json')
    page.select_option('#action','6')
    page.select_option('#layer','6')
    timeline=page.locator('#timeline button')
    stage=page.locator('#stage')

    def compare(step):
        image,rect=compose(model,sheet,step)
        raw=stage.evaluate("c=>c.toDataURL().split(',')[1]")
        with Image.open(BytesIO(b64decode(raw))) as actual:
            assert actual.convert('RGBA').tobytes()==image.tobytes(),('Composición de capas',step,rect)
        # La selección en la sala debe coincidir con la silueta, incluidos los huecos.
        mismatch=stage.evaluate('''(canvas,step)=>{
            const pixels=canvas.getContext('2d').getImageData(0,0,320,200).data
            const scene={room:{width:320},step,images:new Map([[id,{data,sheet}]]),
                actors:[{costume:id,action:'6',x:160,y:120}]}
            for(let y=0;y<200;y++)for(let x=0;x<320;x++){
                const visible=pixels[(y*320+x)*4+3]!==0
                if((cast.actorAt.call(scene,x,y)===0)!==visible)return [x,y]
            }
            return null
        }''',step)
        assert mismatch is None,('Selección de actor',step,mismatch)
        box=stage.bounding_box()
        marker=page.locator('#selection').bounding_box()
        assert marker
        sx,sy=box['width']/320,box['height']/200
        bounds=((marker['x']-box['x'])/sx,(marker['y']-box['y'])/sy,
                marker['width']/sx,marker['height']/sy)
        assert all(abs(a-b)<.1 for a,b in zip(bounds,rect)),(bounds,rect)
        return rect

    for step in (0,2,6,4):
        timeline.nth(step).click()
        rect=compare(step)
    # El cuadro 7 se eleva dos píxeles por el dy del 2. Arrastrar desde
    # su primera fila visible, fuera del rectángulo sin desplazamiento.
    cell=model['frames'][7]
    assert rect[1]<120+cell['y']
    assert sheet.getpixel((cell['u']+3,cell['v']))[3]==255
    stage.scroll_into_view_if_needed()
    box=stage.bounding_box()
    def point(dx,dy):
        return (box['x']+(rect[0]+3.5+dx)*box['width']/320,
                box['y']+(rect[1]+.5+dy)*box['height']/200)
    page.mouse.move(*point(0,0))
    page.mouse.down()
    page.mouse.move(*point(9,-5),steps=5)
    page.mouse.up()
    cell['x']+=9
    cell['y']-=5
    expect(page.locator('#offsetX')).to_have_value(str(cell['x']))
    expect(page.locator('#offsetY')).to_have_value(str(cell['y']))
    expect(page.locator('#save')).to_be_enabled()
    compare(4)
    page.click('#undo')
    expect(page.locator('#save')).to_be_disabled()
    cell['x']-=9
    cell['y']+=5
    timeline.nth(4).click()
    compare(4)


with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    (temp/'game/dialogues').mkdir(parents=True)
    for folder,suffix in [('animations','json'),('sprites','png')]:
        target=temp/'assets'/folder
        target.mkdir(parents=True)
        for key in ('0001','0036'):
            shutil.copyfile(root/'assets'/folder/f'{key}.{suffix}',target/f'{key}.{suffix}')
    path=temp/'assets/animations/0036.json'
    original=path.read_bytes()
    with Image.open(temp/'assets/sprites/0036.png') as image:
        sheet=image.convert('RGBA')
    with server(0,temp/'game/dialogues',temp/'copies') as http:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        browser=pw.chromium.launch()
        try:
            errors=[]
            for horizontal in (False,True):
                model=json.loads(original)
                # El original solo desplaza en vertical. En la copia probamos
                # además dos desplazamientos horizontales de signos opuestos.
                if horizontal:
                    model['frames'][2]['dx']=8
                    model['frames'][4]['dx']=-3
                    path.write_text(json.dumps(model),encoding='utf8')
                before=path.read_bytes()
                page=browser.new_page(viewport={'width':1280,'height':900})
                page.set_default_timeout(6000)
                page.on('pageerror',lambda e:errors.append(str(e)))
                page.on('request',lambda r:errors.append(r.url) if r.method=='POST' else None)
                page.goto(http.origin+'/animaciones')
                exercise(page,model,sheet)
                page.close()
                assert path.read_bytes()==before and not errors,errors
            print('OK capas 0036, desplazamientos, selección y arrastre sin guardar')
        finally:
            browser.close()
            http.shutdown()
            thread.join()
