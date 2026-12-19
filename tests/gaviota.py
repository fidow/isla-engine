"""Comprueba la llegada, los cinco vuelos, la captura y el tablón en Chromium."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
white=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0041.json').read_bytes())[15]))

def plank_text():
    glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
    ink=[]
    x=0
    with Image.open(root/'assets/fonts/1.png') as atlas:
        for char in 'El tablón está enganchado.':
            g=glyphs[char]
            for j in range(g['h']):
                for i in range(g['w']):
                    if atlas.getpixel((g['u']+i,g['v']+j)):
                        ink.append((x+g['x']+i,g['y']+j))
            x+=g['w']
    return [(317-x+i,j) for i,j in ink]

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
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
    def fields(data):
        return data[:next((i for i,v in enumerate(data) if v in ('GULL','@MELEEORDER')),len(data))]
    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def load(data):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(data)+'\n')
        page.click('#load')
        page.wait_for_timeout(350)
        assert save()[2:5]==data[2:5]
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    state[2:5]=['41','51','129']
    state[7]=state[-1]='1'
    load(state)
    assert 'GULL' not in save()
    # La puerta queda fuera del recorte. Al acercarse Guybrush aparece la gaviota.
    area=(230,96,274,127)
    empty=frame().crop(area)
    page.keyboard.press('o')
    click(211,90)
    limit=monotonic()+8
    while monotonic()<limit:
        page.wait_for_timeout(200)
        first=save()
        if 'GULL' in first and fields(first)[-6]=='1':break
    assert 'GULL' in first and fields(first)[-6:-4]==['1','0'],first
    page.wait_for_timeout(950)
    perched=frame()
    perched.save(root/'build'/'gaviota-llegada.png')
    before=list(empty.getdata())
    def bird_pixels(scene):
        return sum(a!=b for a,b in zip(before,scene.crop(area).getdata()))
    assert bird_pixels(perched)>20
    load(first)
    assert 'GULL' in save() and bird_pixels(frame())>20,'La gaviota repitió la llegada al cargar'
    click(294,131)
    limit=monotonic()+7
    while monotonic()<limit:
        page.wait_for_timeout(200)
        if save()[3:5]==['294','131']:break
    else:raise AssertionError(('sin llegar al tablón',errors))
    for i,expected in enumerate([1,2,3,4,2]):
        click(301,134)
        page.wait_for_timeout(330)
        canvas.screenshot(path=root/'build'/f'gaviota-{i}.png')
        limit=monotonic()+14
        while monotonic()<limit:
            data=save()
            if fields(data)[-5]==str(expected):break
            page.wait_for_timeout(160)
        assert 'GULL' not in data and fields(data)[-5]==str(expected),(expected,data[-12:],errors)
        page.wait_for_timeout(700)
        if expected in (3,4):load(data)
    click(301,134)
    page.wait_for_timeout(220)
    page.keyboard.press('p')
    click(239,131)
    page.wait_for_timeout(10000)
    canvas.screenshot(path=root/'build'/'gaviota-salida.png')
    result=save()
    assert result[-3:]==['@MELEEORDER','1','378'],result
    assert fields(result)[-10]=='1' and fields(result)[-5]=='2',(result[-12:],errors)
    letters=plank_text()
    click(301,134)
    limit=monotonic()+7
    while monotonic()<limit:
        scene=frame()
        pixels=scene.load()
        if any(sum(pixels[x,y+j]==white for x,j in letters)>=.95*len(letters) for y in range(66,78)):
            scene.save(root/'build'/'gaviota-tablon.png')
            break
    else:
        scene.save(root/'build'/'gaviota-tablon-error.png')
        raise AssertionError(('sin aviso de tablón enganchado',errors))
    page.keyboard.press('Escape')
    page.wait_for_timeout(300)
    stuck=save()
    assert stuck[2:5]==['41','294','131'] and fields(stuck)[-10]=='1' and fields(stuck)[-5]=='2',stuck
    assert not errors,errors
    browser.close()
    print('OK llegada, recarga, vuelos 0,1,2,3,4,2, pescado y tablón enganchado')
