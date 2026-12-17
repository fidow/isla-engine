"""SC 88 y SC 89. Las expresiones de Mancomb y Esteban permanecen en sus menús."""
from pathlib import Path
from time import monotonic
import io
import json

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
corner=(4,98,36,134)

def portrait(room,number):
    palette=[bytes.fromhex(c) for c in json.loads((assets/f'palettes/{room}.json').read_bytes())]
    scene=json.loads((root/f'game/rooms/{room}.json').read_bytes())
    obj=next(o for o in scene['objects'] if o['id']==number)
    x,y=obj['x'],obj['y']
    box=(x,y,x+obj['width'],y+obj['height'])
    def pixels(image):
        return b''.join(palette[i] for i in image.getdata())
    with Image.open(assets/f'backgrounds/{room}.png') as bg, Image.open(assets/f'objects/{room}-{number:04}.png') as tile:
        expected=pixels(tile)
        assert expected!=pixels(bg.crop(box))
        return pixels(bg.crop(corner)),box,expected

mancomb=portrait('0079',837)
estevan=portrait('0081',849)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':800,'height':700})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(300)
    def frame():
        return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def menu(image):
        return list(image.crop((0,144,320,200)).getdata()).count((87,255,255))>150
    def talk(person,x,y):
        page.keyboard.press('t')
        click(x,y)
        until=monotonic()+12
        while monotonic()<until:
            image=frame()
            if image.crop(corner).tobytes()==person[0] and menu(image):return
            page.wait_for_timeout(150)
        raise AssertionError(('No apareció el menú del retrato',x,y,errors))
    def answer(person,index,leaving=False):
        page.keyboard.press(str(index))
        page.wait_for_timeout(300)
        for _ in range(24):
            image=frame()
            if image.crop(corner).tobytes()!=person[0]:
                assert leaving,('Salida prematura del retrato',index)
                return
            if menu(image):
                assert not leaving,('Quedó una pregunta pendiente',index)
                return
            # Avanzar cada página, incluida la última intervención antes del menú.
            click(155,95)
        raise AssertionError(('No termina la respuesta',index,errors))
    def check_pose(person,name):
        _,region,expected=person
        initial=frame()
        initial.save(root/'build'/f'retrato-{name}.png')
        assert menu(initial) and initial.crop(region).tobytes()==expected,name
        # La antigua animación reiniciaba los ojos cada 114 pasos (3,8 segundos).
        # La región completa incluye los ojos y el resto de la expresión.
        until=monotonic()+4.4
        samples=0
        while monotonic()<until:
            page.wait_for_timeout(65)
            image=frame()
            assert menu(image) and image.crop(region).tobytes()==expected,(name,samples)
            samples+=1
        assert samples>=12,(name,samples)

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.wait_for_timeout(600)
    page.click('#save')
    state=page.evaluate("localStorage.getItem('isla.coast.save')").split()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['28','68','125']
    state[7]='1'
    page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(1700)
    talk(mancomb,97,90)
    answer(mancomb,1)  # myName
    check_pose(mancomb,'nombre')
    # La conversación de tests/taberna.cpp habilita tellStory sin alterar la memoria.
    for _ in ('likeName','whoAreYou','become','whereGovernor','whyNot'):
        answer(mancomb,1)
    answer(mancomb,2,leaving=True)  # pirateName
    talk(estevan,184,111)
    answer(estevan,2)  # tellStory
    answer(estevan,1)  # afraid
    check_pose(estevan,'fantasma')
    assert not errors,errors
    browser.close()
    print('OK retratos 837 y 849, expresiones persistentes y ojos quietos en ambos menús')
