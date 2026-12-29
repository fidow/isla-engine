"""Sala 59 antes de Stan. Banderines de LS 205 y saldo al usar la máquina 671."""
from color_vga import vga_bytes
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]

assets=root/'assets'
palette=[vga_bytes(c) for c in json.loads((assets/'palettes/0059.json').read_bytes())]

objects=json.loads((root/'game/rooms/0059.json').read_bytes())['objects']
flags={}
for obj in objects:
    i=obj['id']
    if 693<=i<=710:
        with Image.open(assets/f'objects/0059-{i:04}.png') as tile:
            flags[i]=(obj['x'],obj['y'],tile.width,tile.height,b''.join(palette[p] for p in tile.tobytes()))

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

    def prepare(x,y):
        state[2:5]=map(str,(59,x,y))
        state[7]='1'
        state[9]='2'
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(1200)
        assert save()[2:5]==state[2:5],errors

    def pennants(camera,first,last):
        pending=set(range(first,last+1))
        until=monotonic()+7
        while pending and monotonic()<until:
            shot=frame()
            for i in list(pending):
                x,y,w,h,expected=flags[i]
                if shot.crop((x-camera,y,x-camera+w,y+h)).tobytes()==expected:
                    pending.remove(i)
            page.wait_for_timeout(41)
        assert not pending,(camera,pending,errors)
        print('Banderines',first,last,flush=True)

    def ink_count(box,index):
        counts=frame().crop(box).getcolors(320*200)
        return sum(n for n,rgb in counts if rgb==tuple(palette[index]))

    def balance(amount):
        # Si aún habla el personaje, el juego no permite guardar. Evitar leer
        # el valor anterior, sobre todo al empujar con el mismo saldo.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+8
        while monotonic()<until:
            page.wait_for_timeout(300)
            fields=save()
            if fields:break
        else:raise AssertionError((amount,errors))
        assert fields[2]=='59' and fields[9]==str(amount),(fields[:10],amount,errors)
        ink=ink_count((157,153,242,162),11)
        assert (ink>25 if amount else ink==0),(amount,ink)
        print('Saldo',amount,flush=True)

    def interact(pay,remaining):
        if pay:
            # Un clic en los doblones debe seleccionar Usar sin pulsar la tecla U.
            click(170,156)
            page.wait_for_timeout(180)
            # La orden aparece en la franja del título, en el color 3.
            # «Usar 2 doblones en» y «Usar 1 doblón en» tienen distinta anchura.
            ink=ink_count((0,144,320,152),3)
            assert ink==(189 if remaining else 162),(remaining,ink,errors)
        else:
            page.keyboard.press('s')
            page.wait_for_timeout(180)
            ink=ink_count((0,144,320,152),3)
            assert ink==92,(ink,errors)  # «Empujar» frente a los 30 de «Ir a».
        click(160,68)
        page.wait_for_timeout(1300)
        page.keyboard.press('Escape')
        balance(remaining)

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    prepare(92,115)
    pennants(0,693,698)
    prepare(520,115)
    pennants(320,702,710)
    # La cámara comienza en 108. Desde la posición de uso (268,97)
    # la máquina queda en x=148..179 y no cambia el encuadre.
    prepare(268,97)
    pennants(108,699,701)
    balance(2)
    interact(True,1)
    interact(False,1)
    interact(True,0)
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(1200)
    balance(0)
    assert not errors,errors
    browser.close()
