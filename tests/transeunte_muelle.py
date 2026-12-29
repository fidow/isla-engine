"""Comprueba el paseo opcional del muelle y la restauración de la sesión con F9."""
from color_vga import vga_image
from reloj_vga import instalar_reloj
from base64 import b64decode
from io import BytesIO
from pathlib import Path
from time import monotonic

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright

assets=Path(__file__).resolve().parents[1]/'assets'
background=vga_image(Image.open(assets/'backgrounds/0033.png').convert('RGB'))
door=vga_image(Image.open(assets/'objects/0033-0437.png').convert('RGB'))
closed=background.crop((696,80,736,136))
door_pixels=[(x,y) for y in range(56) for x in range(40)
             if door.getpixel((x,y))!=closed.getpixel((x,y))]
strip=(55,64,314,143)
east=background.crop((688,0,1008,144))


def camera(image,left):
    # Esta hilera queda por encima de los actores y fuera de la etiqueta DBG.
    return image.crop((0,45,320,46)).tobytes()==background.crop((left,45,left+320,46)).tobytes()


with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750},has_touch=True)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    instalar_reloj(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(150)

    def frame():
        data=canvas.evaluate("c=>c.toDataURL().split(',')[1]")
        with Image.open(BytesIO(b64decode(data))) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def slot():
        return page.evaluate("localStorage.getItem('isla.coast.save')")

    key('v')
    key('Space')
    page.click('#save')
    original=slot()
    assert original and original.split()[2]=='38'
    key('F8')
    key('2')
    until=monotonic()+5
    while not camera(frame(),144):
        assert monotonic()<until,('Entrada al muelle',errors)
        page.wait_for_timeout(50)
    key('F8')
    key('i')
    key('7')
    page.evaluate('holdClock()')
    page.keyboard.press('F8')

    samples=[]
    opened=False
    # Muestrear un ciclo de tres pasos por iteración. El tiempo de
    # transferir y leer cada PNG no forma parte del paseo de LS 200.
    for cycle in range(71):
        page.evaluate('gameCycles(1)')
        image=frame()
        if camera(image,688):
            tile=image.crop((8,80,48,136))
            if not opened:
                matches=sum(tile.getpixel(p)==door.getpixel(p) for p in door_pixels)
                opened=matches>len(door_pixels)*.8
            # Fuera de la puerta, solo el transeúnte debe alterar el fondo.
            bounds=ImageChops.difference(image.crop(strip),east.crop(strip)).getbbox()
            if bounds and bounds[3]-bounds[1]>15:
                samples.append((cycle/10,strip[0]+(bounds[0]+bounds[2])/2))
        elif samples and camera(image,144):
            break
    else:
        raise AssertionError(('No se recuperó la cámara del muelle',samples,errors))
    page.evaluate('releaseClock()')
    assert opened,'No se vio la puerta 437 abierta'
    positions=[x for _,x in samples]
    assert len(set(positions))>=12 and min(positions)<90 and max(positions)>250,positions
    # Grupo D de panoramas.py. 49 o 51 ciclos de 100 ms y tres de puerta.
    assert cycle+1 in (52,54),(cycle+1,samples)
    distance=positions[-1]-positions[0]
    assert abs(distance)>160 and all((b-a)*(1 if distance>0 else -1)>=-5
                                     for a,b in zip(positions,positions[1:])),positions
    speed=abs(distance)/(samples[-1][0]-samples[0][0])
    assert 57<speed<66,(speed,positions)

    # La puerta queda fuera de plano al volver. Caminar hasta verla de nuevo.
    for left in (288,432,576,688):
        box=canvas.bounding_box()
        canvas.tap(position={'x':311.5*box['width']/320,'y':138.5*box['height']/200})
        until=monotonic()+4
        while not camera(frame(),left):
            assert monotonic()<until,('Cámara al caminar',left)
            page.wait_for_timeout(50)
    # La cámara puede llegar al límite mientras el personaje aún tapa la puerta.
    until=monotonic()+2
    while True:
        image=frame()
        if camera(image,688) and image.crop((8,80,48,136)).tobytes()==closed.tobytes():
            break
        assert monotonic()<until,'No se vio la puerta 437 cerrada al volver'
        page.wait_for_timeout(50)
    key('F9')
    assert slot()==original
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    page.click('#save')
    assert slot()==original
    assert not errors,errors
    browser.close()
    print('OK transeúnte del muelle, puerta 437, cámara y F9')
