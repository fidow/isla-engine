"""OC 721, 729, 409 y 449. Usar en bodega y combinar en la cocina."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
cyan,yellow,white=(87,255,255),(255,255,87),(255,255,255)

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

    def expect(description,*checks):
        deadline=monotonic()+5
        while monotonic()<deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                im=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if all(check(im) for check in checks):
                return im
        raise AssertionError((description,[check(im) for check in checks],errors))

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
                    expect('Mapa',label(lines('vendedor','dance0')[0],53,35,(171,87,0)))
                    click(30,40)
                else:
                    for text in pages:
                        expect(text,label(text,160-width(text)//2,67,white))
                        click(30,40)
                expect(('Conservado',name),label(name,157,y))
                continue
            selected=label(name,157,y,yellow)
            cmd=f'Usar {name} con'
            expect(cmd,selected,label(cmd,(320-width(cmd))//2,144))
            x,targetY,target=(193,105,'cacerola') if number==3 else (192,116,'fuego al rojo vivo')
            canvas.hover(position=point(x,targetY))
            cmd+=' '+target
            expect(cmd,selected,label(cmd,(320-width(cmd))//2,144))
        # La última selección es la camiseta del tesoro. La de Carla se conserva.
        if room=='2':
            click(192,116)
            flame=lines('camarote','burningMassName')[0]
            expect(flame,label(flame,157,162),lambda im:cyan not in im.crop((157,171,250,180)).getdata())
            for _ in range(3):click(85,193)
            expect('Camiseta de Carla',label('camiseta',157,162))
    assert not errors,errors
    browser.close()
    print('OK bodega, mapa, dos camisetas, pastillas, órdenes con destino y quema de la camiseta del tesoro')
