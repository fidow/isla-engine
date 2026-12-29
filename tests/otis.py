"""LS 202 de la cárcel. Agotar los temas, recargar y volver a hablar."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels


root=Path(__file__).resolve().parents[1]
lines=json.loads((root/'game/dialogues/carcel.json').read_bytes())
yellow=tuple(vga_bytes(json.loads((root/'assets/palettes/0031.json').read_bytes())[14]))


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

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def expect(key):
        page.keyboard.press('t')
        click(54,91)
        for text in lines[key]:
            # Una vez en la mirilla, Otis habla desde (54,125).
            ink=speech_pixels(text,80,45)
            until=monotonic()+9
            while monotonic()<until:
                with Image.open(BytesIO(canvas.screenshot())) as raw:
                    image=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
                px=image.load()
                if all(px[p]==yellow for p in ink):
                    break
            else:
                raise AssertionError((key,text,errors))
            click(230,24)
        page.wait_for_timeout(300)
        state=save()
        assert state[2]=='31' and state[119:122]==['@OTIS','1','1:1'],state
        print(key,len(lines[key]),'páginas, guardado',state[119:122],flush=True)

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.wait_for_timeout(300)
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Todos los temas vistos y sin peticiones abiertas. Aún no se ha
    # pronunciado la despedida larga de 16C8.
    state[2:5]=['31','90','128']
    state[7]='1'
    state[104]='0:2'
    state[109:116]=['1']*7
    state[119:119]=['@OTIS','1','1']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(750)
    assert save()[119:122]==['@OTIS','1','1']
    expect('noMore')
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(750)
    expect('alreadyTold')
    assert not errors,errors
    browser.close()
