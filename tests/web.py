from pathlib import Path
from playwright.sync_api import sync_playwright
from urllib.parse import urlsplit
from PIL import Image
import io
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
    page.keyboard.press('Escape')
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
    page.keyboard.press('Escape')
    click(242,125)
    page.wait_for_timeout(4500)
    page.keyboard.press('Enter')
    page.wait_for_timeout(6200)
    dock=snap('dock')
    assert dock.getpixel((int(dock.width*.7),int(dock.height*.35))) != choices.getpixel((int(dock.width*.7),int(dock.height*.35)))
    page.click('#save')
    saved=page.evaluate("localStorage.getItem('isla.coast.save')")
    assert saved and saved.startswith('ISLA 23 33 346 133 '),saved
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(400)
    restored=snap('restored')
    assert restored.crop((0,80,960,420)).tobytes()==dock.crop((0,80,960,420)).tobytes()
    print(requests,failures)
    assert not failures
    assert set(requests)=={'/','/isla.js','/isla.wasm'}
    browser.close()
