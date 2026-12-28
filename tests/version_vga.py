"""SC 20. Ctrl+V en el mirador del paquete web servido en 8138."""
from PIL import ImageChops
from playwright.sync_api import sync_playwright
from avisos import frame, notice, restoration

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1200,'height':900})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    page.add_style_tag(content='canvas {width:960px!important;height:600px!important}')
    canvas=page.locator('canvas')
    canvas.hover()
    page.keyboard.press('Space')
    page.wait_for_timeout(240)
    before=frame(canvas)
    page.keyboard.press('v')
    assert frame(canvas).tobytes()==before.tobytes()
    for close in ('Space','left','right','-'):
        page.keyboard.press('Control+v')
        shown=notice(canvas)
        assert ImageChops.difference(before,shown).getbbox()==(0,80,320,92)
        if close=='Space':
            # 12A0 recibe FF. La versión espera una entrada, incluso pasados 2,4 s.
            page.wait_for_timeout(2700)
            notice(canvas)
        if close in ('left','right'):
            canvas.click(button=close)
        else:
            page.keyboard.press(close)
        restoration(canvas,before)
        page.wait_for_timeout(150)
        assert frame(canvas).tobytes()==before.tobytes(),close
        assert page.evaluate('Module._text_speed(0)')==6
    assert not errors,errors
    browser.close()
    print('Ctrl+V, 3.840 píxeles VGA, espera de entrada y restauración en cuatro cierres')
