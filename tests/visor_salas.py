"""Comprueba el visor F7 en una compilación de prueba con dos salas nuevas."""
from pathlib import Path
import functools,io,sys,threading
from http.server import SimpleHTTPRequestHandler,ThreadingHTTPServer
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
folder=Path(sys.argv[1]) if len(sys.argv)>1 else root/'build/prueba-salas'
handler=functools.partial(SimpleHTTPRequestHandler,directory=str(folder))
with ThreadingHTTPServer(('127.0.0.1',0),handler) as server,sync_playwright() as pw:
    threading.Thread(target=server.serve_forever,daemon=True).start()
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto(f'http://127.0.0.1:{server.server_port}/')
    page.wait_for_selector('#rooms:visible',timeout=60000)
    canvas=page.locator('canvas')
    def snap():
        page.wait_for_timeout(350)
        return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def tap(x,y):
        box=canvas.bounding_box()
        canvas.tap(position=dict(x=(x+.5)*box['width']/320,y=(y+.5)*box['height']/200))
    def slot():return page.evaluate("localStorage.getItem('isla.coast.save')")
    page.keyboard.press('Escape')
    page.wait_for_timeout(650)
    page.click('#save')
    prior=slot()
    assert prior
    page.click('#rooms')
    first=snap()
    canvas.screenshot(path=root/'build/sala-f7.png')
    tap(241,107)
    page.wait_for_timeout(1600)
    moved=snap()
    assert first.crop((130,45,280,130)).tobytes()!=moved.crop((130,45,280,130)).tobytes()
    tap(245,122)
    page.wait_for_timeout(1200)
    linked=snap()
    assert first.crop((0,144,320,160)).tobytes()!=linked.crop((0,144,320,160)).tobytes()
    tap(245,122)
    page.wait_for_timeout(1800)
    assert snap().tobytes()==first.tobytes()
    tap(95,75)
    assert snap().crop((0,144,320,160)).tobytes()==linked.crop((0,144,320,160)).tobytes()
    tap(35,188)
    assert snap().tobytes()==first.tobytes()
    tap(265,188)
    second=snap()
    assert first.crop((0,144,320,160)).tobytes()!=second.crop((0,144,320,160)).tobytes()
    page.click('#save')
    assert slot()==prior
    page.keyboard.press('Escape')
    assert snap().crop((0,144,320,200)).tobytes()!=second.crop((0,144,320,200)).tobytes()
    page.keyboard.press('F7')
    assert snap().tobytes()==first.tobytes()
    tap(155,188)
    page.wait_for_timeout(350)
    assert slot()==prior and not errors,errors
    browser.close()
    server.shutdown()
    print('OK visor, movimiento, cambio táctil, Esc, F7 y guardado intacto')
