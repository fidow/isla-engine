"""Usa el jarrón en el barril de la cocina antes del robo y recarga la partida."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels

root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/grog.json').read_bytes())['shattered']
white=tuple(vga_bytes(json.loads((root/'assets/palettes/0041.json').read_bytes())[15]))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def store(data):
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(data)+'\n')
    def expect(index):
        # El punto de OC 380 (50,142) se proyecta en (50,137).
        ink=speech_pixels(lines[index],80,57)
        until=monotonic()+6
        while monotonic()<until:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                scene=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            pixels=scene.load()
            if all(pixels[p]==white for p in ink):
                scene.save(root/'build'/f'jarron-{index}.png')
                click(4,135)
                return
        scene.save(root/'build'/f'jarron-{index}-error.png')
        raise AssertionError((lines[index],errors))

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    # El temporizador de la olla puede añadir campos después del bloque
    # de la mansión. Localizar el bloque desde la excusa inicial.
    assert state.count('-1')==1
    yard=state.index('-1')+11
    vase=slice(yard,yard+5)
    state[2:5]=['41','51','129']  # Entrada de cocina, dentro de la zona transitable.
    state[7]=state[-1]='1'
    state[vase]=['0','0','1','1','1']  # Sin robo, perros dormidos, puerta abierta y jarrón.
    store(state)
    page.click('#load')
    page.wait_for_timeout(500)
    initial=save()
    assert initial[2:5]==state[2:5] and initial[vase]==state[vase],initial
    page.keyboard.press('u')
    click(20,193)
    click(20,128)
    expect(0)
    expect(1)
    page.wait_for_timeout(350)
    broken=save()
    if "@BUBBLE" in broken:
        assert 1<=int(broken[broken.index("@BUBBLE")+1])<=15,broken
    assert broken[2]=='41' and broken[vase]==['0','1','1','1','0'],broken
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(500)
    # Obligar al guardado a escribir el estado cargado para descartar una lectura obsoleta.
    store(initial)
    restored=save()
    assert restored[2:5]==broken[2:5] and restored[vase]==broken[vase],restored
    assert not errors,errors
    browser.close()
    print('OK jarrón pulverizado antes del robo, mensajes y persistencia')
