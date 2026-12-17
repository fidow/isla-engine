"""Fuerte en WebAssembly. Se empuja o tira del cañón antes de recoger los dos objetos."""
from io import BytesIO
from PIL import Image
from pathlib import Path
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for verb in ('s','y'):
        page=browser.new_page(viewport={'width':960,'height':750})
        errors=[]
        page.on('pageerror',lambda e: errors.append(str(e)))
        page.goto('http://127.0.0.1:8138/')
        page.wait_for_selector('#debug:enabled',timeout=60000)
        canvas=page.locator('canvas')
        def click(x,y):
            box=canvas.bounding_box()
            canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        def frame():
            canvas.hover(position={'x':40,'y':55})
            page.wait_for_timeout(170)
            return Image.open(BytesIO(canvas.screenshot())).convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        def inventory():
            image=frame()
            return tuple(image.crop((157,y,320,y+9)).tobytes() for y in (162,171))
        page.keyboard.press('F8')
        page.wait_for_timeout(300)
        click(160,32)
        page.wait_for_timeout(250)
        page.keyboard.press('1')
        page.wait_for_timeout(550)
        before=frame()
        empty=inventory()
        page.keyboard.press(verb)
        click(202,109)
        page.wait_for_timeout(1600)
        tipped=frame()
        assert tipped.crop((180,98,220,118)).tobytes()!=before.crop((180,98,220,118)).tobytes()
        canvas.screenshot(path=root/'build'/f'canon-{verb}.png')
        page.keyboard.press('p')
        click(182,123)
        page.wait_for_timeout(1200)
        powder=inventory()
        assert powder[0]!=empty[0] and len(set(powder[0]))>1
        page.keyboard.press('p')
        click(196,132)
        page.wait_for_timeout(1100)
        both=inventory()
        assert both[0]==powder[0] and both[1]!=powder[1] and len(set(both[1]))>1
        page.click('#save')
        click(85,193)
        page.wait_for_timeout(300)
        assert inventory()!=both
        page.click('#load')
        page.wait_for_timeout(500)
        assert inventory()==both and not errors,errors
        canvas.screenshot(path=root/'build'/f'polvora-{verb}.png')
        page.close()
    browser.close()
