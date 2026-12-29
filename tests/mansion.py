"""Caniches de la mansión. Ladridos, carne, aviso y sueño al volver del vestíbulo."""
from color_vga import vga_bytes
from pathlib import Path
from PIL import Image
import io
import json
from time import monotonic
from playwright.sync_api import sync_playwright
from reloj_vga import comprobar_recarga, instalar_reloj
from tipografia import speech_pixels
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0036.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
font=Image.open(assets/'fonts/1.png')
lines=json.loads((root/'game/dialogues/mansion.json').read_bytes())

def letters(key):
    points=[]
    x=0
    for ch in lines[key][0]:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if font.getpixel((g['u']+i,g['v']+j)):
                    points.append((x+g['x']+i,g['y']+j))
        x+=g['w']
    return x,points

def notice():
    settings=json.loads((root/'game/rooms/caniches.json').read_bytes())['notice']
    with Image.open(assets/'objects/0036-0476.png') as tile:
        image=Image.new('RGB',tile.size)
        image.putdata([palette[i] for i in tile.getdata()])
    keys='notice dogs alive sleepingWord period animals production game'.split()
    for key,row in zip(keys,settings,strict=True):
        width,points=letters(key)
        x=row['x']-(width//2 if row['x']==154 else 0)
        for i,j in points:
            image.putpixel((x+i-56,row['y']+j-8),palette[row['ink']])
    return image.tobytes()

def pose(cells):
    suit=json.loads((assets/'animations/0019.json').read_bytes())
    pixels={}
    with Image.open(assets/'sprites/0019.png') as sheet:
        for cell in cells:
            c=suit['frames'][cell]
            for j in range(c['h']):
                for i in range(c['w']):
                    color=sheet.getpixel((c['u']+i,c['v']+j))
                    if color:
                        p=(68+c['x']+i,142+c['y']+j)
                        pixels[p]=palette[suit['palette'][color]]
    return lambda im:all(im.getpixel(p)==rgb for p,rgb in pixels.items())

card=notice()
sleeping=pose(range(1,6))
eating=pose(range(30,36))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    instalar_reloj(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        print(record)
        return record
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    def frame():
        with Image.open(io.BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    # La recogida del jarrón añade @MELEEORDER al final de la partida.
    # Usar el bloque de la mansión y los índices de la partida inicial.
    assert state[:3]==['ISLA','23','38'] and state.count('-1')==1
    yard=state.index('-1')+11
    meat,petal=len(state)-12,len(state)-68
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(2400)
        save(room)
    # La prueba nativa llega desde la cocina y el bosque.
    state[meat]=state[petal]='1'
    load(34,82,47)
    def press(key,delay=330):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    def wait(room,condition=lambda data:True):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        for i in range(50):
            page.wait_for_timeout(300)
            page.click('#save')
            data=page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
            if data and data[2]==str(room) and condition(data):
                print(room,data[3:5],data[9],flush=True)
                return data
        raise AssertionError((data,errors))
    click(55,40)
    arrival=wait(36)
    assert '/D:' in arrival[yard+8],arrival[yard+8]
    def barks():
        press('t')
        click(70,128)
        # El acceso protegido a 475 termina en (191,132).
        points=speech_pixels(lines['bark'][0],191,52)
        deadline=monotonic()+6
        while monotonic()<deadline:
            im=frame()
            if all(im.getpixel(p)==palette[15] for p in points):break
        else:raise AssertionError(('Sin saludo',errors))
        points=sorted(speech_pixels(lines['answer'][0],160,8))
        answers=set()
        deadline=monotonic()+5
        while monotonic()<deadline:
            pixels=frame().load()
            for x in range(54,115):
                for y in range(97,112):
                    left,top=x-160,y-8
                    color=pixels[left+points[0][0],top+points[0][1]]
                    if color in (palette[7],palette[15]) and all(pixels[left+i,top+j]==color for i,j in points):
                        answers.add((x,y,color))
            if len(answers)>=3:break
        assert len(answers)>=3,('Ladridos',answers,errors)
        wait(36)
    def dogs():
        im=frame()
        assert sleeping(im),'Faltan capas del traje 19 en reposo'
        return im.crop((22,110,104,142)).tobytes()
    snap('estate-guard')
    barks()
    click(110,90)
    wait(36,lambda d:int(d[3])<=200)
    click(267,165)
    click(166,165)
    wait(36,lambda d:d[yard+7]=='1' and d[petal]=='0')
    snap('estate-inventory')
    click(166,165)
    click(70,128)
    page.wait_for_timeout(480)
    snap('estate-feed')
    moving=set()
    saw_meal=False
    deadline=monotonic()+22
    while monotonic()<deadline:
        image=frame()
        if image.crop((56,8,248,96)).tobytes()==card:break
        if not saw_meal and eating(image):saw_meal=True
        moving.add(image.crop((22,110,104,142)).tobytes())
    else:raise AssertionError(('sin aviso',errors))
    assert saw_meal and len(moving)>=4,('Secuencia de los caniches',saw_meal,len(moving))
    snap('estate-notice')
    press('Escape')
    result=wait(36,lambda d:d[yard+2]=='1' and d[meat]=='0')
    assert '/D:' not in result[yard+8],result[yard+8]
    snap('estate-asleep')
    asleep=dogs()
    page.wait_for_timeout(900)
    assert dogs()==asleep, 'Se reactivaron los perros dormidos'
    press('o');click(110,90)
    wait(36,lambda d:d[yard+3]=='1')
    click(110,90)
    entrada=wait(53)
    assert entrada[3:6]==['91','97','2'],entrada[3:6]
    snap('estate-foyer')
    press('p');click(215,75)
    data=wait(53,lambda d:d[yard+4]=='1')
    comprobar_recarga(page,data)
    snap('estate-vase')
    click(91-int(data[3])+160 if int(data[3])>160 else 91,75)
    vuelta=wait(36,lambda d:d[yard+2]=='1')
    assert vuelta[3:6]==['108','104','0'],vuelta[3:6]
    assert dogs()==asleep,'Cambió la postura al volver del vestíbulo'
    page.wait_for_timeout(1000)
    assert dogs()==asleep,'Los caniches volvieron a moverse'
    click(305,100)
    wait(34)
    assert not errors,errors
    browser.close()
    print('OK ladridos, carne condimentada, aviso y caniches dormidos tras volver del vestíbulo')
