"""Usar en bodega, combinar en la cocina y leer mapa y receta desde la lista."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
cyan,yellow,white=(85,255,255),(255,255,85),(255,255,255)
# SC 4 deja la frase en color 3 antes de enviar la orden.
title_ink=(0,170,170)

def lines(file,key):
    return json.loads((root/f'game/dialogues/{file}.json').read_bytes())[key]

def width(text):
    return sum(glyphs[ch]['w'] for ch in text)

def label(text,x,y,color=cyan):
    points=[]
    for ch in text:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    assert points,text
    return lambda im:all(im.getpixel(p)==color for p in points)

def spoken(text):
    # La bodega de F8 coloca al actor en (160,127).
    expected={p:white if n==1 else (0,0,0) for p,n in speech_pattern(text,160,47).items()}
    return lambda im:all(im.getpixel(p)==rgb for p,rgb in expected.items())

items=[
    (1,4,'mapa',None),
    (2,1,'camiseta',lines('carla','care')),
    (3,4,'pastillas de menta',lines('tienda','refreshing')),
    (5,2,'camiseta del tesoro',lines('tesoro','tooSmall')),
]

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

    def point(x,y):
        box=canvas.bounding_box()
        return {'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200}

    def click(x,y):
        canvas.click(position=point(x,y))
        page.wait_for_timeout(130)

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def expect(description,*checks):
        deadline=monotonic()+5
        while monotonic()<deadline:
            im=frame()
            if all(check(im) for check in checks):
                return im
        raise AssertionError((description,[check(im) for check in checks],errors))

    def read_document(title,item,checks):
        # Desplazar al menos una fila para que Q tenga efecto si se filtra al inventario.
        canvas.hover(position=point(40,32))
        for _ in range(24):
            key('a')
            before=frame()
            row=next((i for i in range(6) if label(item,176,152+8*i,(170,0,170))(before)),None)
            if row is not None:break
        else:raise AssertionError(('Falta en la lista',item,errors))
        key('l')
        key(str(row+1))
        expect(title,*checks)
        key('q')
        expect((title,'sigue abierto con Q'),*checks)
        # El clic sobre la primera fila solo cierra la lectura.
        click(185,155)
        if title=='Mapa':
            page.wait_for_timeout(530)
        canvas.hover(position=point(40,32))
        box=(176,152,320,200)
        inventory=before.crop(box).tobytes()
        old=label('Páginas',2,189,yellow)
        expect(('Volver de',title),lambda im:not old(im),
               lambda im:im.crop(box).tobytes()==inventory)

    for room in ('3','2'):
        key('F8')
        click(100,32)
        key(room)
        current=0
        for number,row,name,pages in items:
            while current<number:
                click(85,193)
                current+=1
            y=153+9*row
            expect((room,number,name),label(name,157,y))
            key('u')
            click(165,y+3)
            if room=='3':
                if pages is None:
                    expect('Mapa',label(lines('vendedor','dance0')[0],53,35,(170,85,0)))
                    click(30,40)
                    page.wait_for_timeout(530)
                else:
                    for text in pages:
                        expect(text,spoken(text))
                        click(30,40)
                expect(('Conservado',name),label(name,157,y))
                continue
            selected=label(name,157,y,yellow)
            cmd=f'Usar {name} con'
            expect(cmd,selected,label(cmd,(320-width(cmd))//2,144,title_ink))
            x,targetY,target=(193,105,'cacerola') if number==3 else (192,116,'fuego al rojo vivo')
            canvas.hover(position=point(x,targetY))
            cmd+=' '+target
            expect(cmd,selected,label(cmd,(320-width(cmd))//2,144,title_ink))
        # La última selección es la camiseta del tesoro. La de Carla se conserva.
        if room=='2':
            click(192,116)
            flame=lines('camarote','burningMassName')[0]
            expect(flame,label(flame,157,162),lambda im:cyan not in im.crop((157,171,250,180)).getdata())
            for _ in range(3):click(85,193)
            expect('Camiseta de Carla',label('camiseta',157,162))
    key('F8')
    click(100,32)
    key('5')
    key('q')
    heights=(35,51,59,67,83,91,99,115,123,131)
    read_document('Mapa','mapa',[
        label(lines('vendedor',f'dance{i}')[0],53,h,(170,85,0))
        for i,h in enumerate(heights)])
    read_document('Receta','trozo de papel',[
        label(text,74 if 4<=i<=16 else (320-width(text))//2,25+8*i,(0,0,0))
        for i,text in enumerate(lines('camarote','recipe')) if text.strip()])
    assert not errors,errors
    browser.close()
    print('OK bodega, camisetas, pastillas, quema, Q conserva mapa y receta, clic cierra sin mover la lista')
