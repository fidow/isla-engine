"""Sala 30. La sugerencia del clic derecho respeta el verbo seleccionado."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
room=json.loads((root/'game/rooms/0030.json').read_bytes())
objects={obj['id']:obj['name'] for obj in room['objects']}
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0030.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
verbs=['Abrir','Cerrar','Empujar','Tirar','Ir a','Coger','Hablar a','Dar','Usar','Mirar','Encender','Apagar']

def ink(text,x,y):
    with Image.open(assets/'fonts/1.png') as sheet:
        for ch in text:
            g=glyphs[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    if sheet.getpixel((g['u']+i,g['v']+j)):
                        yield x+g['x']+i,y+g['y']+j
            x+=g['w']

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def point(x,y):
        box=canvas.bounding_box()
        return {'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200}

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    buttons={verb:set(ink(verb,(2,48,100)[i//4],153+9*(i%4))) for i,verb in enumerate(verbs)}

    def check(name,pos,object_id=None,hint=None,selected='Ir a'):
        canvas.hover(position=point(*pos))
        text=selected+(' '+objects[object_id] if object_id else '')
        width=sum(glyphs[ch]['w'] for ch in text)
        title=set(ink(text,(320-width)//2,144))
        # Comparar todos los botones para descartar que quede activo el
        # resaltado de otro destino, incluso si el título ya es correcto.
        expected={}
        for verb,points in buttons.items():
            color=14 if verb==hint else 11 if verb==selected else 2
            expected.update(dict.fromkeys(points,palette[color]))
        until=monotonic()+5
        while monotonic()<until:
            png=canvas.screenshot()
            with Image.open(BytesIO(png)) as image:
                frame=image.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            actual={(x,y) for y in range(144,153) for x in range(320)
                    if frame.getpixel((x,y))==palette[3]}
            if actual==title and all(frame.getpixel(p)==rgb for p,rgb in expected.items()):
                (root/f'build/sugerencias-{name}.png').write_bytes(png)
                print(text,hint,flush=True)
                return
        (root/'build/sugerencias-error.png').write_bytes(png)
        wrong={verb for verb,points in buttons.items() if any(frame.getpixel(p)!=expected[p] for p in points)}
        raise AssertionError((text,hint,wrong,len(actual^title),errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['30','104','135']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    loaded=save()
    assert loaded[2]=='30' and loaded[64]=='0' and loaded[163:165]==['0','0'],loaded
    check('tendero',(290,110),408,'Hablar a')
    check('pala',(143,60),410,'Mirar')
    check('fondo',(30,50))
    check('abrir',(75,109),401,'Abrir')
    canvas.click(position=point(75,109),button='right')
    check('cerrar',(75,109),401,'Cerrar')
    # La puerta cambia antes de que termine el gesto de abrir.
    deadline=monotonic()+2
    opened=save()
    while not opened and monotonic()<deadline:
        page.wait_for_timeout(50)
        opened=save()
    assert opened and opened[2]=='30' and opened[163]=='1',opened
    check('sin-destino',(30,50))
    page.keyboard.press('t')
    check('hablar-pala',(143,60),selected='Hablar a')
    assert not errors,errors
    browser.close()
