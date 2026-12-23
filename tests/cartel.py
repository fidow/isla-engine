"""Lee el cartel de la cubierta fantasma y el póster del muelle después de la carta."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')
white=bytes.fromhex(json.loads((root/'assets/palettes/0077.json').read_bytes())[15])

def pattern(text,center=281):
    """Compara la forma de cada letra con el atlas, sin depender de la altura del actor."""
    x=0
    ink=[]
    for char in text:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((x+g['x']+i,g['y']+j))
        x+=g['w']
    left=min(center-x//2,317-x)
    return [(left+i,j) for i,j in ink]

first=pattern('Pone: "HERRAMIENTAS Y MAZMORRAS"')
second=pattern('"PROHIBIDO EL PASO"')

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
    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def visible(image,letters,color=white,rows=range(40,90)):
        pixels=image.load()
        # El escalado CSS puede desplazar un trazo al volver a los 320 × 200 píxeles.
        return any(sum(pixels[x,y+j]==tuple(color) for x,j in letters)>=.95*len(letters)
                   for y in rows)
    def expect(name,letters,color=white,rows=range(40,90)):
        until=monotonic()+10
        while monotonic()<until:
            image=frame()
            if visible(image,letters,color,rows):
                image.save(root/'build'/f'cartel-{name}.png')
                return image
        image.save(root/'build'/f'cartel-{name}-error.png')
        raise AssertionError(name)
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    click(258,162)
    page.wait_for_timeout(250)
    page.keyboard.press('1')
    page.wait_for_timeout(350)
    # Desplazar la cámara al extremo derecho para alcanzar la zona de x=456.
    click(300,133)
    page.wait_for_timeout(2600)
    click(304,88,'right')
    expect('herramientas',first)
    click(30,40)
    expect('prohibido',second)
    click(30,40)
    page.wait_for_timeout(300)
    end=frame()
    assert not visible(end,first) and not visible(end,second)
    print('OK cartel 995, clic derecho, dos páginas y cierre')

    def wait_room(room):
        colors=[bytes.fromhex(c) for c in json.loads((root/f'assets/palettes/{room}.json').read_bytes())]
        strip=(0,14,100,24)
        with Image.open(root/f'assets/backgrounds/{room}.png') as bg:
            expected=b''.join(colors[p] for p in bg.crop(strip).getdata())
        until=monotonic()+12
        while monotonic()<until:
            image=frame()
            if image.crop(strip).tobytes()==expected:return colors
        image.save(root/'build'/f'cartel-{room}-error.png')
        raise AssertionError((room,errors))

    # El salto a Carla da la carta sin comprar el barco. Así no se activa el embarque.
    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    click(60,32)
    page.wait_for_timeout(200)
    page.keyboard.press('2')
    wait_room('0061')
    click(11,110)
    colors=wait_room('0085')
    # LS 203 descarta el clic hasta terminar el camino de salida de Carla.
    # Que el rótulo aparezca bajo el cursor demuestra que ya hay control.
    box=canvas.bounding_box()
    canvas.hover(position={'x':76.5*box['width']/320,'y':115.5*box['height']/200})
    expect('vigia',pattern('puesto de vigía',76),colors[15],(105,))
    click(76,115)
    wait_room('0038')
    click(242,125)
    dock=wait_room('0033')
    # La cámara sigue en el extremo izquierdo antes de iniciar el paseo por el muelle.
    click(268,117,'right')
    text=json.loads((root/'game/dialogues/muelle.json').read_bytes())['posterRescue'][0]
    # OC 438 lleva los pies a (268,132). La cámara avanza en bandas de
    # ocho píxeles y la línea se ancla 80 píxeles sobre el personaje.
    camera=104
    answer=pattern(text,268-camera)
    image=expect('elaine',answer,dock[15],(132-80,))
    assert all(image.getpixel((x,52+y))==tuple(dock[15]) for x,y in answer)
    with Image.open(root/'assets/backgrounds/0033.png') as bg:
        strip=bg.crop((camera,14,camera+286,24))
        assert image.crop((0,14,286,24)).tobytes()==b''.join(dock[i] for i in strip.getdata())
    click(30,40)
    page.wait_for_timeout(300)
    assert not visible(frame(),answer,dock[15])
    assert not errors,errors
    browser.close()
    print('OK póster 438, regreso desde Carla con carta y promesa a Elaine')
