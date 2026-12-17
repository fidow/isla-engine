"""Sala 8. La entrada normal deja el control y la prueba de F8 activa cuatro páginas."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[bytes.fromhex(c) for c in json.loads((assets/'palettes/0008.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
lines=json.loads((root/'game/dialogues/camarote.json').read_bytes())['holdSmell']
assert len(lines)==len(set(lines))==4

def tile(n):
    with Image.open(assets/f'objects/0008-{n:04}.png') as im:
        return b''.join(palette[i] for i in im.getdata())

pairs={(tile(99+i),tile(102+i)):i for i in range(3)}
assert len(pairs)==3

def letters(text,x,y):
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    yield x+g['x']+i,y+g['y']+j
        x+=g['w']

def speech(text):
    def width(row):
        return sum(glyphs[ch]['w'] for ch in row)
    rows=[]
    while text:
        end=len(text)
        while width(text[:end])>290:
            end=text.rindex(' ',0,end)
        rows.append(text[:end])
        text=text[end:].lstrip()
    # F8 sitúa al protagonista en (160,127). El bocadillo termina 50 píxeles arriba.
    return [p for i,row in enumerate(rows)
            for p in letters(row,160-width(row)//2,77-10*(len(rows)-i))]

def visible(frame,points,color):
    ink=tuple(palette[color])
    return all(frame.getpixel(p)==ink for p in points)

messages=[speech(text) for text in lines]
verbs=list(letters('Abrir',2,153))
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)

    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def sample():
        im=frame()
        pair=tuple(im.crop((x,y,x+16,y+16)).tobytes() for x,y in ((248,88),(64,112)))
        assert pair in pairs,('LS 200 desincronizado',errors)
        return im,pairs[pair]

    def idle():
        seen=set()
        deadline=monotonic()+6
        while monotonic()<deadline:
            im,phase=sample()
            assert visible(im,verbs,2) and not any(visible(im,m,15) for m in messages)
            seen.add(phase)
            if len(seen)==3:return
        raise AssertionError(('Bodega sin diálogo',seen,errors))

    key('F8')
    click(100,32)
    page.wait_for_timeout(250)
    key('3')
    idle()
    key('i')
    panel=frame()
    assert visible(panel,letters('Olor de la bodega',36,157),15)
    assert visible(panel,letters('Probar',242,157),14)
    key('7')
    assert visible(frame(),letters('Espera',242,157),11)
    key('F8')
    seen=set()
    for n,points in enumerate(messages):
        deadline=monotonic()+4
        while monotonic()<deadline:
            im,phase=sample()
            if visible(im,points,15):
                seen.add(phase)
                if len(seen)==3 or n<len(messages)-1:break
        else:raise AssertionError((lines[n],seen,errors))
        click(36,38)
    page.wait_for_timeout(200)
    idle()
    assert not errors,errors
    browser.close()
    print('OK bodega sin comentario, cuatro páginas opcionales y tres parejas de LS 200')
