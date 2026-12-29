"""Cárcel. Encuentro de Otis con el sheriff y persistencia de la primera visita."""
from color_vga import vga_bytes
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern

root=Path(__file__).resolve().parents[1]

assets=root/'assets'
lines=json.loads((root/'game/dialogues/carcel.json').read_bytes())
# Las opciones se numeran en la primera columna, aunque su texto ocupe
# varias filas. Comparar los glifos permite distinguir los tres menús.
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
patterns={}
with Image.open(assets/'fonts/1.png') as atlas:
    for key in ['1','2','3','4','5','askSheriff','festerWhat','smellsOtis']:
        origin=1 if key.isdigit() else 13
        pattern=set()
        for char in key if key.isdigit() else lines[key][0]:
            g=glyphs[char]
            pattern.update((origin+g['x']+x,g['y']+y)
                           for x in range(g['w']) for y in range(g['h'])
                           if atlas.getpixel((g['u']+x,g['v']+y)))
            origin+=g['w']
        patterns[key]=pattern

def menu(image):
    pixels=image.load()
    result={}
    for top in range(109,199,9):
        ink={(x,y) for x in range(12) for y in range(9)
             if pixels[x,top+y] in ((85,255,255),(255,255,85))}
        for digit in '12345':
            if ink==patterns[digit]:
                result[digit]=None
                for key in ('askSheriff','festerWhat','smellsOtis'):
                    if all(pixels[x,top+y]==(85,255,255) for x,y in patterns[key]):
                        result[digit]=key
                        break
    return result

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()



    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(300)

    def advance():
        click(230,24)
        page.wait_for_timeout(150)

    def wait_menu(expected,option,key,progress=False):
        until=monotonic()+25
        while monotonic()<until:
            shown=menu(frame())
            if ''.join(shown)==expected and shown[option]==key:return
            if progress:advance()
            else:page.wait_for_timeout(100)
        raise AssertionError((expected,key,shown,errors))

    page.wait_for_timeout(500)
    press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Versión 23. Menta comprada y entregada, Otis conocido, sin saqueo
    # y sin encuentro previo con el sheriff en el callejón.
    state[2:5]=['31','90','128']
    state[7]='1'
    state[109:113]=['1']*4
    assert state[104]=='0' and state[119]=='0' and 'ALLEY' not in state
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(1000)
    assert save()[2]=='31'
    press('t')
    click(54,91)
    page.wait_for_timeout(750)
    # LS 202, 01A0–030D. El sheriff precede a la petición de ayuda.
    # Si el preso ya nos conoce, el menú se abre directamente.
    wait_menu('12345','3','askSheriff')
    press('3')
    press('Escape')
    wait_menu('1234','1','festerWhat')
    press('1')
    # LS 202 interrumpe a Otis cuando Fester llega a (262,120).
    speech=speech_pattern(lines['enoughOtis'][0],240,40)
    palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0031.json').read_bytes())]
    until=monotonic()+15
    while monotonic()<until:
        shown=frame()
        if all(shown.getpixel(p)==palette[12 if ink==1 else 0] for p,ink in speech.items()):break
        advance()
    else:raise AssertionError(('enoughOtis',errors))
    wait_menu('1234','2','smellsOtis',progress=True)
    press('2')

    # El juego rechaza el guardado durante la secuencia. Solo aceptar
    # la partida escrita al recuperar el control.
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    until=monotonic()+30
    while monotonic()<until:
        result=save()
        if result:break
        advance()
    else:raise AssertionError((menu(frame()),errors))
    assert result[2]=='31' and result[104]=='0:1' and 'ALLEY' in result,result
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(1000)
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    restored=save()
    assert restored[2]=='31' and restored[104]=='0:1' and 'ALLEY' in restored,restored
    assert not errors,errors
    print('Encuentro conservado',restored[104])
    browser.close()
