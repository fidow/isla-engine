from color_vga import vga_bytes
from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
from time import monotonic
from PIL import Image
import io
import json
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    failures=[]
    requests=[]
    page.on('pageerror',lambda e: failures.append(str(e)))
    page.on('request',lambda r:requests.append(urlsplit(r.url).path))
    page.on('console',lambda msg:print(msg.text[:240]) if msg.type=='error' else None)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("document.querySelector('#estado').innerText.includes('Intro')",timeout=12000)
    canvas=page.locator('canvas')
    def snap(name):
        data=canvas.screenshot(path=root/'build'/f'{name}.png')
        im=Image.open(io.BytesIO(data)).convert('RGB')
        assert len(set(im.getdata()))>40
        return im
    page.wait_for_timeout(650)
    snap('start')
    page.wait_for_timeout(5500)
    page.keyboard.press('Space')
    snap('dialogue')
    page.keyboard.press('Space')
    page.keyboard.press('v')
    def click(x,y):
        bounds=canvas.bounding_box()
        canvas.click(position={'x':(x+0.5)*bounds['width']/320,'y':(y+0.5)*bounds['height']/200})
    click(62,175)
    click(105,88)
    page.wait_for_timeout(3400)
    choices=snap('vigia')
    def countPanel(im):
        w,h=im.size
        return sum(1 for r,g,b in im.crop((0,int(.76*h),w,h)).getdata() if b>110 and g>110)
    assert countPanel(choices)>1000
    page.keyboard.press('1')
    page.wait_for_timeout(240)
    assert countPanel(snap('choice'))<100
    page.keyboard.press('r')
    page.wait_for_timeout(150)
    page.keyboard.press('v')
    click(242,125)
    def background(room):
        palette=json.loads((root/f'assets/palettes/{room:04d}.json').read_bytes())
        with Image.open(root/f'assets/backgrounds/{room:04d}.png') as source:
            source.putpalette(vga_bytes(''.join(palette)))
            return source.convert('RGB')
    def visible(name,rect,expected,timeout):
        deadline=monotonic()+timeout
        while monotonic()<deadline:
            with Image.open(io.BytesIO(canvas.screenshot())) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if frame.crop(rect).tobytes()==expected.tobytes():return
        frame.save(root/'build'/f'{name}-error.png')
        raise AssertionError((name,failures))
    # La cartela conserva AD 104 tras Intro y ambos botones. Escape la omite.
    card=background(96)
    visible('chapter',(0,0,320,200),card,15)
    page.keyboard.press('Enter')
    for button in ('left','right'):
        for delay in (86,342):  # Seis y veinticuatro cuadros de la copia.
            canvas.click(button=button,delay=delay)
    page.wait_for_timeout(200)
    visible('chapter-input',(0,0,320,200),card,2)
    def audio(expected):
        page.wait_for_function("s=>document.querySelector('#audio').textContent===s",arg=expected,timeout=5000)
    audio('Música en curso')
    page.keyboard.press('Escape')
    audio('Sin música en esta escena')
    # LS 202 cambia la velocidad en la bajada de 86 ciclos (258 pasos).
    # La franja del paisaje identifica la cámara 184. El control solo se
    # da por recuperado cuando Guardar produce un registro en (346,133).
    page.click('#save')
    assert page.evaluate("localStorage.getItem('isla.coast.save')") is None
    strip=(0,52,320,72)
    reference=background(33).crop((184,52,504,72))
    visible('dock',strip,reference,25)
    def save_dock():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        deadline=monotonic()+8
        while monotonic()<deadline:
            page.click('#save')
            saved=page.evaluate("localStorage.getItem('isla.coast.save')")
            if saved:
                assert saved.startswith('ISLA 23 33 346 133 '),saved
                return
            page.wait_for_timeout(150)
        raise AssertionError(('El muelle no devuelve el control',failures))
    save_dock()
    dock=snap('dock')
    assert dock.getpixel((int(dock.width*.7),int(dock.height*.35))) != choices.getpixel((int(dock.width*.7),int(dock.height*.35)))
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    visible('restored',strip,reference,10)
    save_dock()
    restored=snap('restored')
    assert restored.crop((0,80,960,420)).tobytes()==dock.crop((0,80,960,420)).tobytes()
    print(requests,failures)
    assert not failures
    assert set(requests)=={'/','/isla.js','/isla.wasm'}
    browser.close()
