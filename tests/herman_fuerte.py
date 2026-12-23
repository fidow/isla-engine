"""Sala 80. Visita de Herman con el catalejo en el inventario de Guybrush."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
fort=json.loads((root/'game/dialogues/playa.json').read_bytes())
talk=json.loads((root/'game/dialogues/herman.json').read_bytes())
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0080.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(assets/'fonts/1.png')

def letters(text,x,y):
    points=[]
    for char in text:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return points

def speech(text,x,y):
    def width(s):return sum(glyphs[c]['w'] for c in s)
    rows=[]
    while text:
        end=len(text)
        while width(text[:end])>290:end=text.rindex(' ',0,end)
        rows.append(text[:end])
        text=text[end:].lstrip()
    points=[]
    for i,row in enumerate(rows):
        w=width(row)
        points+=letters(row,max(3,min(x-w//2,317-w)),y-10*(len(rows)-i))
    return points

def match(frame,points,*inks):
    return all(frame.getpixel(p) in inks for p in points)

def feet():
    # El color 13 del traje 75 identifica la capa inferior aun cuando habla.
    suit=json.loads((assets/'animations/0075.json').read_bytes())
    with Image.open(assets/'sprites/0075.png') as sheet:
        for face in range(4):
            n=suit['actions'][str(4+face)]['0']['frames'][0]
            cell=suit['frames'][n]
            points=[]
            for j in range(cell['h']):
                for i in range(cell['w']):
                    if sheet.getpixel((cell['u']+i,cell['v']+j))==13:
                        x=cell['x']+i
                        points.append((-x if face==0 else x,cell['y']+j))
            assert len(points)>50
            yield points

models=list(feet())
def standing(frame,x,y):
    return any(all(frame.getpixel((x+i,y+j))==palette[254] for i,j in model)
               for model in models)

menu=[]
for i,key in enumerate(('0486','04EF','0727')):
    menu+=letters(str(i+1),1,172+9*i)
    menu+=letters(talk['herman'+key][0],12,172+9*i)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    # Escala entera para que la captura no interpole las columnas de la fuente.
    canvas=page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def wait(label,test,timeout=8):
        until=monotonic()+timeout
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if test(frame):
                print(label,flush=True)
                return
            page.wait_for_timeout(65)
        frame.save(root/"build"/"herman-fuerte-error.png")
        raise AssertionError((label,errors))
    def grant(n,label):
        y=49+18*(n-1)
        title=letters(label,36,y)
        wait(label,lambda im:match(im,title,palette[15]))
        key(str(n))
        owned=letters('Ya tienes',242,y)
        wait('Activado '+label,lambda im:match(im,owned,palette[11]))

    key('F8')
    click(160,32)
    page.wait_for_timeout(250)
    key('1')
    key('i')
    grant(6,'Catalejo')
    grant(7,'Visita de Herman')
    start=monotonic()
    key('F8')
    for code,x,y in [('009F',179,129),('00CE',179,129),('0122',174,128),('0176',174,128)]:
        for text in fort['hermanFort'+code]:
            points=speech(text,x,y-52)
            wait(text,lambda im:match(im,points,palette[14]) and standing(im,x,y))
            assert monotonic()-start>=.85
            click(42,35)
    wait('Tres respuestas del fuerte',lambda im:match(im,menu,palette[11],palette[14]))
    click(42,193)
    reply=speech(talk['herman0727'][0],225,127-54)
    wait('Respuesta de Guybrush',lambda im:match(im,reply,palette[15]))
    click(42,35)
    goodbye=speech(talk['herman0806'][0],174,128-52)
    wait('Despedida de Herman',lambda im:match(im,goodbye,palette[14]))
    click(42,35)
    opening=letters('Abrir',2,153)
    # La rueda del cañón también contiene el índice 254 dentro de (193,97)–(217,117).
    def cleared(im):
        if not match(im,opening,palette[2]):return False
        return all(im.getpixel((x,y))!=palette[254]
                   for x in range(320) for y in range(60,144) if not (193<=x<=217 and 97<=y<=117))
    wait('Vuelve el control sin Herman',cleared)
    # La lente sigue siendo el objeto 843. En el centro el encuentro debe esperar.
    key('F8')
    key('1')
    key('i')
    grant(6,'Catalejo')
    key('F8')
    key('o')
    click(170,156)
    for line in fort['opticOpen']:
        ink=speech(line,225,127-54)
        wait(line,lambda im:match(im,ink,palette[15]))
        click(42,35)
    click(185,136)
    page.wait_for_timeout(800)
    key('i')
    grant(7,'Visita de Herman')
    key('F8')
    page.wait_for_timeout(2100)
    wait('Espera en el centro',lambda im:match(im,opening,palette[2]),1)
    click(169,136)
    for line in fort['hermanFort00CE']:
        ink=speech(line,211,127-52)
        wait(line,lambda im:match(im,ink,palette[14]) and standing(im,211,127))
        click(42,35)
    ink=speech(fort['hermanFort0122'][0],201,127-52)
    wait('Segunda posición desde la izquierda',lambda im:match(im,ink,palette[14]) and standing(im,201,127))
    assert not errors,errors
    browser.close()
