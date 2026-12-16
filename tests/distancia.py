"""Prueba las interacciones a distancia en el navegador sin modificar la partida del jugador."""
from playwright.sync_api import sync_playwright
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(240)
    def tap(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':x*box['width']/320,'y':y*box['height']/200})
        page.wait_for_timeout(250)
    from PIL import Image
    from io import BytesIO
    def ink(y):
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            frame=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        return sum(min(pixel)>240 for pixel in frame.crop((53,y,318,y+8)).getdata())
    for room,tab,slot,target in [(72,(192,162),'2',(120,58)),(15,(160,32),'2',(270,18))]:
        key('F8')
        tap(*tab)
        key(slot)
        page.wait_for_timeout(600)
        y=59 if room==72 else 73
        assert ink(y)<50
        key('l')
        tap(*target)
        assert ink(y)>300,room
        tap(*target)
        assert ink(y)<50
    # La entrada normal en el río comenta el calor hasta examinar el sol.
    def frame():
        return Image.open(BytesIO(canvas.screenshot())).convert('RGB').resize((320,200), Image.Resampling.NEAREST)
    key('F8')
    tap(160,32)
    key('2')
    page.wait_for_timeout(600)
    river=frame()
    def back():
        tap(162,139)
        page.wait_for_timeout(1600)
        tap(116,131)
        for i in range(90):
            f=frame()
            if f.crop((0,0,90,35)).tobytes()==river.crop((0,0,90,35)).tobytes():
                page.wait_for_timeout(220)
                f=frame()
                return sum(min(c)>240 for c in f.crop((30,62,278,86)).getdata())
            page.wait_for_timeout(100)
        raise AssertionError('No se llegó al cauce')
    assert back()>200
    page.wait_for_timeout(4000)
    key('l')
    tap(270,18)
    tap(270,18)
    page.wait_for_timeout(450)
    assert back()<50
    assert not errors,errors
    browser.close()
    print('OK respuestas del cuadro y el sol en Chromium')