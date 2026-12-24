"""LS 214–217. La rata huye tras cinco acercamientos y la conversación lo recuerda."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from string import ascii_lowercase
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
palette=[tuple(bytes.fromhex(c)) for c in json.loads((root/'assets/palettes/0035.json').read_bytes())]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')

lines=json.loads((root/'game/dialogues/grog.json').read_bytes())
def menu_pattern(key):
    return glyph_pattern(lines[key][0],13,0)

def centered(line,x,y):
    width=sum(glyphs[c]['w'] for c in line)
    return glyph_pattern(line,x-(width+1)//2,y)

def matches(image,line,x,y,color):
    pix=image.load()
    return all(pix[px,py]==palette[color] for px,py in centered(line,x,y))

def glyph_pattern(line,x,y):
    ink=[]
    for char in line:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    ink.append((x+g['x']+i,y+g['y']+j))
        x+=g['w']
    return ink

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def slot():
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def point(x,y):
        box=canvas.bounding_box()
        return dict(x=(x+.5)*box['width']/320,y=(y+.5)*box['height']/200)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.click('#save')
    state=slot()
    assert state[2]=='38'
    state[2:5]=['35','150','132']
    state[7]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(700)
    page.click('#save')
    state=slot()
    assert state[2:5]==['35','150','132'] and 'GANG' not in state
    before=frame()
    # X=150 está a 78 píxeles de la rata y deja la cámara en cero.
    patch=(60,125,81,136)
    with Image.open(root/'assets/backgrounds/0035.png') as bg:
        floor=bytes(c for p in bg.crop(patch).getdata() for c in palette[p])
    assert before.crop(patch).tobytes()!=floor
    for attempt in range(1,6):
        # LS 214 cuenta entradas del cursor, sin pulsar ningún botón.
        canvas.hover(position=point(64,128))
        page.wait_for_timeout(550)
        if attempt==1:
            warning=frame()
            warning.save(root/'build/piratas-aviso.png')
            assert matches(warning,lines['rat0028'][0],110,40,13),errors
        canvas.hover(position=point(140,90))
        # Dejar acabar los mensajes y en la quinta visita también la carrera.
        until=monotonic()+12
        while monotonic()<until:
            page.keyboard.press('F2')
            page.wait_for_timeout(200)
            state=slot()
            if 'GANG' not in state:continue
            i=state.index('GANG')
            count=int(state[i+3])
            assert count<=attempt,(attempt,state[i:i+4])
            if count==attempt:
                # LS 214 vuelve a consultar el cursor seis pasos después.
                page.wait_for_timeout(300)
                break
        else:
            frame().save(root/'build'/f'piratas-aviso-{attempt}.png')
            raise AssertionError((attempt,errors))
    assert state[i+1:i+4]==['0','0','5']
    # Reiniciar WebAssembly para descartar cualquier estado residual de la sala.
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.click('#load')
    page.wait_for_timeout(750)
    page.click('#save')
    restored=slot()
    assert restored[2]=='35' and 'GANG' in restored
    j=restored.index('GANG')
    assert restored[j+1:j+4]==['0','0','5']
    after=frame()
    after.save(root/'build/piratas-ausencia.png')
    assert after.crop(patch).tobytes()==floor
    canvas.click(position=point(30,110),button='right')
    canvas.hover(position=point(130,20))
    ink=menu_pattern('gang00B6')
    until=monotonic()+8
    while monotonic()<until:
        image=frame()
        pix=image.load()
        if any(sum(pix[x,y+dy]==palette[11] for x,dy in ink)>=.95*len(ink)
               for y in range(90,190)):
            image.save(root/'build/piratas-disculpa.png')
            break
    else:
        image.save(root/'build/piratas-menu-error.png')
        raise AssertionError(('Falta la opción de disculpa por la rata',errors))
    # La tercera opción del submenú cambia las actas por dos doblones.
    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(250)
    press('3')
    press('Escape')
    press('3')
    press('Escape')
    press('4')
    press('Escape')
    page.click('#save')
    paid=slot()
    i=paid.index('GANG')
    assert paid[i+1:i+4]==['32','1','5'] and int(paid[9])==int(restored[9])+2,paid
    # Reiniciar también antes de cargar las actas. Si falla la restauración
    # no debe quedar una partida residente con ese inventario.
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.click('#load')
    page.wait_for_timeout(550)
    page.click('#save')
    loaded=slot()
    assert loaded[2:5]==paid[2:5] and loaded[9]==paid[9],loaded
    k=loaded.index('GANG')
    assert loaded[k+1:k+4]==paid[i+1:i+4]
    assert [s for s in paid if ':3:' in s]==[s for s in loaded if ':3:' in s]
    canvas.click(position=point(87,193))
    canvas.click(position=point(272,156))
    message=frame()
    message.save(root/'build/piratas-actas.png')
    # La respuesta de Guybrush se centra sobre él y aprovecha dos renglones.
    top=int(loaded[4])-80
    center=max(80,int(loaded[3]))
    phrase=lines['minutes0020'][0].rsplit(' ',1)
    for n,line in enumerate(phrase):
        assert matches(message,line,center,top+8*n,15),(line,errors)
    press('Escape')
    canvas.click(position=point(30,110),button='right')
    canvas.hover(position=point(130,20))
    page.wait_for_timeout(850)
    press('1')
    press('Escape')
    press('3')
    # Solo se fija la posición y el formato. Las letras dependen del tiempo
    # que los menús hayan permanecido abiertos en esta ejecución.
    until=monotonic()+10
    cries=[(f'-- {a}{b}k --',centered(f'-- {a}{b}k --',70,70)) for a in ascii_lowercase for b in ascii_lowercase]
    while monotonic()<until:
        image=frame()
        pix=image.load()
        found=next((line for line,ink in cries if all(pix[x,y]==palette[11] for x,y in ink)),None)
        if found:
            image.save(root/'build/piratas-loro.png')
            break
    else:
        image.save(root/'build/piratas-loro-error.png')
        raise AssertionError(('Falta el graznido del loro',errors))
    assert not errors,errors
    browser.close()
    print('OK cinco acercamientos, huida de la rata, recarga de las actas y graznido',found)
