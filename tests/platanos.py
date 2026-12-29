"""Playa. Desglose de los cinco plátanos, inspección y vuelta al inventario."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from tipografia import speech_pattern
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0020.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')
description=json.loads((root/'game/dialogues/playa.json').read_bytes())['beach273'][0]

def letters(text,x,y):
    points=set()
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    points.add((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return points

def inventory(frame,rows):
    # Comparar toda la tinta de cada fila para distinguir procedencia y cantidad.
    pixels=frame.load()
    actual={(x,y) for y in range(153,153+9*len(rows)) for x in range(157,320)
            if pixels[x,y]==palette[11]}
    return actual==set().union(*rows)

total=[letters('5 plátanos',157,153)]
detail=[letters('plátano (playa)' if i<3 else 'plátano (aldea)',157,153+9*i) for i in range(5)]
message=speech_pattern(description,160,105-80)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)
    def click(x,y,button='left'):
        bounds=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*bounds['width']/320,'y':(y+.5)*bounds['height']/200},
                     button=button)
    def wait(label,condition):
        until=monotonic()+6
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if condition(frame):
                print(label,flush=True)
                return
            page.wait_for_timeout(60)
        frame.save(root/"build"/"platanos-error.png")
        raise AssertionError((label,errors))

    key('F8')
    click(130,32)
    page.wait_for_timeout(250)
    key('3')
    key('i')
    key('2')
    key('3')
    key('F8')
    wait('Cinco plátanos en el inventario',lambda im:inventory(im,total))
    click(166,156)
    wait('Tres de la playa y dos de la aldea',lambda im:inventory(im,detail))
    click(166,192,'right')
    wait(description,lambda im:all(im.getpixel(p)==palette[15 if c==1 else 0] for p,c in message.items()))
    click(36,38)
    wait('Se conserva el desglose',lambda im:inventory(im,detail))
    click(85,193)
    wait('Vuelta al inventario con los cinco plátanos',lambda im:inventory(im,total))
    assert not errors,errors
    browser.close()
