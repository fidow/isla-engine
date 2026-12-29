"""Sala 42. Reconoce las olas, los peces y las algas en capturas de Chromium."""
from color_vga import vga_bytes
import re
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]

assets=root/'assets'
palette=[vga_bytes(c) for c in json.loads((assets/'palettes/0042.json').read_bytes())]
waves={}
for obj in range(587,592):
    with Image.open(assets/f'objects/0042-{obj:04}.png') as tile:
        waves[b''.join(palette[i] for i in tile.tobytes())]=obj

def patterns(costume):
    info=json.loads((assets/f'animations/{costume:04}.json').read_bytes())
    colors=[palette[i] for i in info['palette']]
    with Image.open(assets/f'sprites/{costume:04}.png') as atlas:
        # En los peces basta la capa principal de la acción de nado.
        for n,c in enumerate(info['frames'][:5 if costume==64 else 3]):
            u,v,w,h=(c[key] for key in ('u','v','w','h'))
            sprite=atlas.crop((u,v,u+w,v+h))
            for flip in ([False] if costume==64 else [False,True]):
                dx=-c['x']-w if flip else c['x']
                rows=[]
                for y in range(h):
                    line=sprite.crop((0,y,w,y+1)).tobytes()
                    if flip:line=line[::-1]
                    for run in re.finditer(rb'[^\x00]+',line):
                        offset=3*((y+c['y'])*320+dx+run.start())
                        rows.append((offset,b''.join(colors[i] for i in run.group())))
                yield n,sorted(rows,key=lambda pair:len(pair[1]),reverse=True)

def locate(frame,rows):
    # Buscar el tramo opaco más largo y confirmar todos los demás píxeles.
    offset,sample=rows[0]
    at=frame.find(sample)
    while at>=0:
        origin=at-offset
        y,x=divmod(origin//3,320)
        if at%3==0 and 65<=y<=120 and all(frame.startswith(rgb,origin+d) for d,rgb in rows):
            yield x
        at=frame.find(sample,at+1)

fish={i:list(patterns(i)) for i in (61,62)}
algae=list(patterns(64))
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

    seen=set()
    poses={61:set(),62:set(),64:set()}
    positions={61:set(),62:set()}
    def moving(i):
        xs=positions[i]
        return len(poses[i])>=2 and len(xs)>=4 and max(xs)-min(xs)>=40

    until=monotonic()+18
    while monotonic()<until:
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST).tobytes()
        wave=waves.get(frame[40*960:48*960])
        if wave:seen.add(wave)
        for i,variants in fish.items():
            for n,rows in variants:
                for x in locate(frame,rows):
                    poses[i].add(n)
                    positions[i].add(x)
        # Los peces pueden tapar parte de las algas ancladas en (220,120).
        origin=3*(120*320+220)
        for n,rows in algae:
            matched=sum(len(rgb) for d,rgb in rows if frame.startswith(rgb,origin+d))
            if matched>.9*sum(len(rgb) for _,rgb in rows):poses[64].add(n)
        if len(seen)==5 and len(poses[64])>=3 and all(moving(i) for i in fish):break
        page.wait_for_timeout(37)
    print('Olas',sorted(seen),'fotogramas',poses,'posiciones',positions)
    assert not errors,errors
    assert seen==set(range(587,592)),seen
    assert len(poses[64])>=3,poses[64]
    for i in fish:assert moving(i),(i,poses[i],positions[i])
    browser.close()
