"""Compara los siete ángulos de la escultura con el traje 58 en Chromium."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0016.json').read_bytes())]
costume=json.loads((assets/'animations/0058.json').read_bytes())
sprites=Image.open(assets/'sprites/0058.png')
background=Image.open(assets/'backgrounds/0016.png')

# Omitir el centro donde Guybrush se superpone a las rocas y la franja del diálogo.
points=[(x,y) for x in range(180,305) if not 240<=x<280 for y in range(72,110)]
def model(angle,mode4=False):
    inks=costume['palette'].copy()
    room=list(range(256))
    if mode4:
        inks[6]=12
        room[6],room[14],room[2]=14,0,5
    cell=costume['actions'][str(4*angle+2)]['0']['frames'][0]
    f=costume['frames'][cell]
    colors=[]
    for x,y in points:
        u,v=x-256-f['x'],y-110-f['y']
        pixel=0
        if 0<=u<f['w'] and 0<=v<f['h']:
            pixel=sprites.getpixel((u+f['u'],v+f['v']))
        colors.append(palette[inks[pixel] if pixel else room[background.getpixel((x,y))]])
    return tuple(colors)

reference={angle:model(angle) for angle in range(1,8)}
assert len(set(reference.values()))==7
letters=Image.open(assets/'fonts/1.png')
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
def limit_text(im):
    text='No va más allá.'
    width=sum(glyphs[c]['w'] for c in text)
    left=min(262-width//2,317-width)
    ink=[]
    for char in text:
        g=glyphs[char]
        for y in range(g['h']):
            for x in range(g['w']):
                if letters.getpixel((x+g['u'],y+g['v'])):
                    ink.append((left+x+g['x'],y+g['y']))
        left+=g['w']
    pixels=im.load()
    return any(sum(pixels[x+dx,y+dy]==palette[15] for x,y in ink)>=.95*len(ink)
               for dx in (0,-1,1) for dy in range(34,62))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200},button=button)
    def expect(angle,limit=False):
        deadline=monotonic()+6
        while monotonic()<deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                im=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            pixels=im.load()
            sample=tuple(pixels[xy] for xy in points)
            if sample==reference[angle] and limit_text(im)==limit:return
        im.save(root/'build'/f'terraza-error-{angle}.png')
        diff={n:sum(x!=y for x,y in zip(sample,r)) for n,r in reference.items()}
        raise AssertionError((angle,limit,diff,errors))
    def turn(x,key,angle,limit=False):
        if key:page.keyboard.press(key)
        click(x,92,'left' if key else 'right')
        expect(angle,limit)
        if limit:
            click(50,40)
            expect(angle)
        page.wait_for_timeout(170)
    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    click(160,32)
    page.wait_for_timeout(250)
    page.keyboard.press('3')
    expect(2)
    # OC 248 y 249 invierten Empujar y Tirar. El clic secundario conserva el sentido.
    left,right=232,276
    turn(left,'y',1)
    turn(right,None,1,True)
    turn(left,'s',2)
    turn(right,None,3)
    turn(right,'y',4)
    turn(left,None,5)
    turn(left,'s',6)
    turn(right,'y',7)
    turn(left,None,7,True)
    turn(right,'s',6)
    turn(left,None,5)
    def toggle():
        for key in ('F8','c','F8'):
            page.keyboard.press(key)
            page.wait_for_timeout(180)

    # El fondo y el traje 58 dan usos distintos al índice 6.
    vga=reference
    toggle()
    reference={angle:model(angle,True) for angle in range(1,8)}
    expect(5)
    for angle in range(4,0,-1):
        turn(left,'y',angle)
    for angle in range(2,8):
        turn(left,'s',angle)
    toggle()
    reference=vga
    expect(7)
    assert not errors,errors
    browser.close()
    print('OK siete ángulos en VGA y modo 4, dos topes y clic secundario en ambas mitades de la escultura')
