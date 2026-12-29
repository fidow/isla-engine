"""Bosque, sala 218. Sigue en Chromium las dos luces del traje 114."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[vga_bytes(c) for c in json.loads((assets/'palettes/0058.json').read_bytes())]
cell=json.loads((assets/'animations/0114.json').read_bytes())['frames'][0]
with Image.open(assets/'sprites/0114.png') as sheet:
    arms=[3*(320*(y+cell['y'])+x+cell['x'])
          for y in range(cell['h']) for x in range(cell['w'])
          if sheet.getpixel((x+cell['u'],y+cell['v']))==4]
assert len(arms)==4

def lights(png):
    with Image.open(BytesIO(png)) as raw:
        pixels=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST).tobytes()
    found={}
    for center,arm in [(15,14),(14,0)]:
        at=pixels.find(palette[center])
        while at!=-1:
            y,x=divmod(at//3,320)
            if at%3==0 and 0<x<319 and 40<=y<=140 and all(
                    pixels.startswith(palette[arm],at+d) for d in arms):
                found[x,y]=center
            at=pixels.find(palette[center],at+1)
    return found

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def save(room):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(250)
            page.click('#save')
            state=page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
            if state and state[2]==str(room):return state
        raise AssertionError((room,state[:6],errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save(38)
    state[2:5]=['85','77','119']
    state[7]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    save(85)
    box=canvas.bounding_box()
    canvas.click(position={'x':70.5*box['width']/320,'y':87.5*box['height']/200})
    save(218)

    # Exigir parejas sin posiciones repetidas descarta una luz inmóvil
    # acompañada de otra animada, o una cruz fija del decorado.
    seen=set()
    colors={14:set(),15:set()}
    samples=[]
    until=monotonic()+8
    while monotonic()<until:
        png=canvas.screenshot()
        pair=lights(png)
        for pos,color in pair.items():
            colors[color].add(pos)
        if len(pair)==2:
            if seen.isdisjoint(pair):
                samples.append(pair)
                seen.update(pair)
                example=png
        if len(samples)>=4 and all(len(points)>=2 for points in colors.values()):break
    else:
        (root/'build/luciernagas-error.png').write_bytes(png)
        raise AssertionError((pair,samples,colors,errors))
    (root/'build/luciernagas.png').write_bytes(example)
    print(samples[:4],{color:len(points) for color,points in colors.items()})
    assert not errors,errors
    browser.close()
