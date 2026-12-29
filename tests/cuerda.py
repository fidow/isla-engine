"""Sala 42. Verifica los extremos del recorrido y las poses de la cuerda en reposo."""
from color_vga import vga_bytes
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
import sys
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]

assets=root/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0042.json').read_bytes())]

def sprite(costume,index,x,y,left):
    info=json.loads((assets/f'animations/{costume:04}.json').read_bytes())
    cell=info['frames'][index]
    pixels={}
    with Image.open(assets/f'sprites/{costume:04}.png') as atlas:
        for i in range(cell['w']):
            dx=cell['x']+i
            for j in range(cell['h']):
                color=atlas.getpixel((cell['u']+i,cell['v']+j))
                if color:
                    # DE7B–E028. El reflejo parte del pie menos el desplazamiento.
                    p=(x-dx if left else x+dx,y+cell['y']+j)
                    pixels[p]=palette[info['palette'][color]]
    return pixels

def score(frame,pattern):
    return sum(frame.getpixel(p)==rgb for p,rgb in pattern.items())/len(pattern)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def capture():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def room(number):
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(250)
            saved=save()
            if saved[2]==str(number):return saved
        raise AssertionError((number,saved[:6],errors))
    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(350)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Vestíbulo con el ídolo, después de la conversación con la gobernadora.
    state[2:5]=['53','114','108']
    state[7]=state[119]=state[121]='1'
    state[108]='2'
    state[109:119]='1111010101'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    room(53)
    press('o')
    click(87,66)
    page.wait_for_timeout(5400)
    press('1')
    for _ in range(3):press('Escape')
    page.wait_for_timeout(600)


    def check(target,x,pose,facing_left):
        # La altura 60 queda libre de objetos interactivos en estos destinos.
        click(target,60)
        # El torso y los pies del traje 38 permanecen fijos al pararse.
        body=sprite(38,0,x,128,facing_left)
        rope=sprite(39,pose-1,128,129,x<128)
        # B83E–B8B4 ordena los pies del actor 11 en Y=144, por delante del
        # traje 38 en Y=128. La clase 149 asignada por EN 42 respeta
        # el plano 1. Comprobar el nudo detrás del ídolo y el tramo visible.
        with Image.open(assets/'masks/0042-1.png') as mask, Image.open(assets/'backgrounds/0042.png') as bg:
            knot={p:palette[bg.getpixel(p)] for p in rope if mask.getpixel(p)}
        visible_rope={p:rgb for p,rgb in rope.items() if p not in knot}
        exposed=len(visible_rope.keys()-body.keys())
        assert exposed>30,(pose,exposed)
        visible_body={p:rgb for p,rgb in body.items() if p not in visible_rope}
        foreground={p:rgb for p,rgb in knot.items() if p not in body}
        assert foreground,pose
        # Desde (150,130) hasta (74,128) hay 19 ciclos solo de marcha.
        # Esperar al destino y comprobar que la pose se mantiene 250 ms.
        until=monotonic()+10
        while monotonic()<until:
            frame=capture()
            scores=score(frame,visible_body),score(frame,visible_rope),score(frame,foreground)
            if min(scores)>.98:break
            page.wait_for_timeout(100)
        else:raise AssertionError((target,x,pose,scores,errors))
        for sample in range(2):
            if sample:
                page.wait_for_timeout(250)
                frame=capture()
                scores=score(frame,visible_body),score(frame,visible_rope),score(frame,foreground)
            print('Objetivo',target,'posición',x,'pose',pose,'coincidencias',scores,flush=True)
            assert min(scores)>.98,(target,x,pose,scores,errors)

    check(18,74,8,True)
    check(103,103,4,False)
    check(161,161,5,False)
    check(269,184,8,False)
    if '--aire' in sys.argv:
        # Acelerar solo el reloj de esta pestaña. SDL sigue limitando cada
        # actualización a 250 ms y el motor ejecuta los pasos intermedios.
        page.evaluate("""() => {
            const real = performance.now.bind(performance);
            let bias = 0;
            const wall = Date.now.bind(Date);
            Date.now = () => wall() + bias;
            performance.now = () => real() + bias;
            function advance(){if(!window.normalTime){bias+=175;requestAnimationFrame(advance)}}
            requestAnimationFrame(advance);
        }""")
        def body_colors(frame):
            return {rgb:n for n,rgb in frame.crop((174,78,194,128)).getcolors(1000)}
        limit=monotonic()+145
        trace=monotonic()+10
        for color in (11,3,9,10):
            while monotonic()<limit:
                frame=capture()
                if monotonic()>trace:
                    print("ms",page.evaluate("performance.now()"),"colors",[body_colors(frame).get(palette[i],0) for i in (11,3,9,10)],flush=True)
                    frame.save(root/'build/aire-trace.png')
                    trace+=10
                if body_colors(frame).get(palette[color],0)>=18:break
                page.wait_for_timeout(160)
            else:raise AssertionError(('sin transición de color',color,errors))
            print('Color del traje',color,flush=True)
        page.evaluate("window.normalTime=true")
        page.wait_for_timeout(350)
        frame=capture()
        frame.save(root/'build/aire-panel.png')
        def count(frame,box,color):
            return sum(1 for rgb in frame.crop(box).getdata() if rgb==palette[color])
        assert count(frame,(68,171,180,180),2)>80
        click(73,174)
        frame=capture()
        frame.save(root/'build/aire-aviso.png')
        assert count(frame,(0,70,320,80),15)>120
        page.wait_for_timeout(1400)
        assert count(capture(),(0,70,320,80),15)<100
    assert not errors,errors
    browser.close()
