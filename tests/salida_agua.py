"""Salida de la sala 42 con espada. Coger el ídolo, subir y volver al muelle."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0042.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
lines=json.loads((root/'game/dialogues/muelle.json').read_bytes())

def cover(number,x,y):
    with Image.open(assets/'backgrounds/0042.png') as bg, Image.open(assets/f'objects/0042-{number:04}.png') as tile:
        return [((x+i,y+j),palette[a],palette[b]) for j in range(tile.height) for i in range(tile.width)
                if (a:=bg.getpixel((x+i,y+j)))!=(b:=tile.getpixel((i,j)))]

idol=cover(586,120,112)
sword=cover(950,256,96)

def poses(number,room,action,layer,x,y,left=False):
    colors=[tuple(bytes.fromhex(c)) for c in json.loads((assets/f'palettes/{room:04}.json').read_bytes())]
    suit=json.loads((assets/f'animations/{number:04}.json').read_bytes())
    sprites=[]
    with Image.open(assets/f'sprites/{number:04}.png') as sheet:
        for frame in suit['actions'][str(action)][str(layer)]['frames']:
            if not isinstance(frame,int):continue
            c=suit['frames'][frame]
            sprites.append([((x-1-dx if left else x+dx,y+c['y']+j),colors[suit['palette'][p]])
                            for j in range(c['h']) for i in range(c['w'])
                            if (p:=sheet.getpixel((c['u']+i,c['v']+j))) and y+c['y']+j<144
                            for dx in [c['x']+i]])
    return sprites

# La escalada conserva el ancla. Los desplazamientos están en las celdas del traje.
ladder=poses(35,42,27,3,297,128)
emerge=poses(66,83,24,0,242,152,True)
assert len(ladder)==8 and len(emerge)==4 and all(ladder+emerge)

def matches(sprites):
    return lambda im:any(all(im.getpixel(p)==rgb for p,rgb in points) for points in sprites)

def visible(im,points,removed=False):
    return sum(im.getpixel(p)==(after if removed else before) for p,before,after in points)/len(points)

def label(text,x,y,color=15):
    points=[]
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return lambda im:all(im.getpixel(p)==palette[color] for p in points)

def speech(text,x):
    w=sum(glyphs[ch]['w'] for ch in text)
    return label(text,min(x-w//2,317-w),70)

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

    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(300)

    def saved():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()

    def expect(description,test,seconds=6):
        deadline=monotonic()+seconds
        while monotonic()<deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                im=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if test(im):return im
        raise AssertionError((description,visible(im,idol),visible(im,sword),errors))

    press('v')
    state=saved()
    assert state[:3]==['ISLA','23','38'] and state.count('-1')==1
    # Vestíbulo después del robo y de hablar con la gobernadora. Espada pagada.
    cell=state.index('-1')+1
    state[2:5]=['53','114','108']
    state[7]=state[cell+10]=state[cell+12]='1'
    state[cell-1]='2'
    state[cell:cell+10]='1111010101'
    # El guardado inicial termina en cocina (12), taberna (28), tesoro y espada (3).
    blade=len(state)-12-28-1-3
    state[blade:blade+2]=['1','1']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    assert saved()[2]=='53'
    press('o')
    click(87,66)
    page.wait_for_timeout(5400)
    press('1')
    for _ in range(3):press('Escape')
    expect('Atado',lambda im:visible(im,idol)>.65 and visible(im,sword)>.9 and label('Coger',48,162,2)(im))
    press('p')
    click(126,120)
    page.mouse.move(2,2)
    expect('Ídolo retirado',lambda im:visible(im,idol,True)>.9 and visible(im,sword)>.9)
    for text in lines['replace']:
        expect(text,speech(text,252))
        click(26,34)
    expect('Espada retirada',lambda im:visible(im,idol,True)>.9 and visible(im,sword,True)>.9)
    expect('Inicio de escalera',matches(ladder[:4]))
    expect('Subida por la escalera',matches(ladder[4:]))
    expect('Salida al muelle',matches(emerge))
    easy=lines['easy'][0]
    w=sum(glyphs[ch]['w'] for ch in easy)
    reunion=[label(easy,min(x-w//2,317-w),63) for x in range(160,246)]
    expect('Reencuentro',lambda im:any(test(im) for test in reunion))
    press('Escape')
    expect('Muelle',label('Ir a muelle',122,150,11))
    click(8,110)
    page.wait_for_timeout(2800)
    end=saved()
    assert end[2]=='33' and end[blade:blade+2]==['1','1'] and end[blade+30]=='2',end
    assert not errors,errors
    browser.close()
    print('OK ídolo recuperado, espada reemplazada y regreso al muelle')
