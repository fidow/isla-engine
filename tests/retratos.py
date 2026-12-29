"""SC 88 y SC 89. Las expresiones de Mancomb y Esteban permanecen en sus menús."""
from color_vga import vga_bytes
from pathlib import Path
from time import monotonic
import json

from PIL import Image
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas, snapshot

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
corner=(4,98,36,134)

def portrait(room,number):
    palette=[vga_bytes(c) for c in json.loads((assets/f'palettes/{room}.json').read_bytes())]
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
resting=portrait('0079',841)
estevan=portrait('0081',849)
layer897=portrait('0081',897)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':800,'height':700})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(300)
    def frame():
        return snapshot(canvas)
    def menu(image):
        # La primera opción de SC 14 precede a la fila de verbos de la sala.
        top=list(image.crop((0,145,320,153)).getdata())
        return top.count((0,170,0))+top.count((255,255,85))>50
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
        # Comprobar tanto la duración del gesto como las doce muestras
        # aunque la captura del navegador tarde más de lo habitual.
        while monotonic()<until or samples<12:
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
    assert frame().crop(resting[1]).tobytes()==resting[2]
    answer(mancomb,1)  # myName
    check_pose(mancomb,'nombre')
    # La conversación de tests/taberna.cpp habilita tellStory sin alterar la memoria.
    for branch in ('likeName','whoAreYou','become','whereGovernor','whyNot'):
        answer(mancomb,1)
        if branch=='likeName':
            assert frame().crop(resting[1]).tobytes()==resting[2]
    answer(mancomb,2,leaving=True)  # pirateName
    talk(estevan,184,111)
    answer(estevan,2)  # tellStory
    answer(estevan,1)  # afraid
    check_pose(estevan,'fantasma')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def toggle_layer():
        for command in ('F8','i','7','F8'):key(command)
        image=frame()
        assert menu(image) and image.crop(corner).tobytes()==estevan[0]
        return image.crop(layer897[1]).tobytes()

    key('F8')
    key('3')  # Bar, sesión de prueba.
    # Preguntar por la Gobernadora habilita unwelcome en el menú de Esteban.
    talk(mancomb,97,90)
    answer(mancomb,3)  # inCharge
    answer(mancomb,2)  # locateGovernor
    answer(mancomb,3,leaving=True)  # visit
    talk(estevan,184,111)
    normal=frame().crop(layer897[1]).tobytes()
    assert normal!=layer897[2]
    assert toggle_layer()==layer897[2]
    assert toggle_layer()==normal
    assert toggle_layer()==layer897[2]

    key('2')  # unwelcome
    click(155,95)  # becauseChuck tras la pausa de tres pasos
    assert frame().crop(layer897[1]).tobytes()==layer897[2]
    click(155,95)  # once
    assert frame().crop(layer897[1]).tobytes()==layer897[2]
    click(155,95)  # El parpadeo posterior a once retira 897.
    page.wait_for_timeout(350)
    love=frame()
    assert love.crop(corner).tobytes()==estevan[0] and not menu(love)
    assert love.crop(layer897[1]).tobytes()==normal
    key('F9')
    restored=frame()
    assert menu(restored) and restored.crop(estevan[1]).tobytes()==estevan[2]
    assert not errors,errors
    browser.close()
    print('OK retratos 837 y 849, expresiones persistentes, capa 897 y retirada al parpadear')
