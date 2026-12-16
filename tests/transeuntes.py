"""Comprueba el primer cruce de la calle del pueblo y el control posterior del jugador."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    page.keyboard.press('F8')
    page.wait_for_timeout(300)
    page.keyboard.press('4')
    page.wait_for_timeout(650)
    base=frame()
    base.save(root/'build/transeuntes-calle.png')
    # La semilla 168 programa un cruce desde 459 a 458. Evitar las luces
    # (hasta y=56 en esta cámara), el grupo, la rata, el héroe y el vendedor.
    left=(170,58,208,139)
    right=(238,58,278,139)
    fixed=(4,4,50,45)
    def changed(diff,area):
        return sum(pixel!=(0,0,0) for pixel in diff.crop(area).getdata())
    phase=0
    until=monotonic()+22
    while monotonic()<until:
        image=frame()
        diff=ImageChops.difference(image,base)
        assert not diff.crop(fixed).getbbox(),'La cámara se movió durante el cruce'
        a,b=changed(diff,left),changed(diff,right)
        if phase==0 and a>=20 and not b:
            image.save(root/'build/transeuntes-izquierda.png')
            phase=1
        elif phase==1 and not a and b>=20:
            image.save(root/'build/transeuntes-derecha.png')
            phase=2
        elif phase==2 and not a and not b:
            break
        page.wait_for_timeout(40 if phase else 90)
    else:
        image.save(root/'build/transeuntes-error.png')
        raise AssertionError((phase,a,b,errors))

    # Caminar por el suelo libre desplaza la cámara. Contrastar el nuevo
    # fondo con una franja conocida y medir el desplazamiento horizontal.
    box=canvas.bounding_box()
    canvas.click(position={'x':245.5*box['width']/320,'y':132.5*box['height']/200})
    until=monotonic()+6
    while monotonic()<until:
        moved=frame()
        strip=moved.crop((0,60,90,74))
        # Tolerar el redondeo del reescalado CSS en las aristas de las casas.
        if any(changed(ImageChops.difference(strip,base.crop((x,60,x+90,74))),
                       (0,0,90,14))<63 for x in range(55,100)):break
    else:
        moved.save(root/'build/transeuntes-camara-error.png')
        raise AssertionError('No se pudo caminar después del cruce')
    # LS 201 espera una cámara estable junto al vendedor. Comprobar la
    # forma de las letras además del color para excluir a los peatones.
    glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
    color=tuple(bytes.fromhex(json.loads((root/'assets/palettes/0035.json').read_bytes())[10]))
    letters=[]
    x=0
    with Image.open(root/'assets/fonts/1.png') as atlas:
        for char in '¡Braaak!':
            glyph=glyphs[char]
            for j in range(glyph['h']):
                for i in range(glyph['w']):
                    if atlas.getpixel((glyph['u']+i,glyph['v']+j)):
                        letters.append((x+glyph['x']+i,60+glyph['y']+j))
            x+=glyph['w']
    def calling(scene):
        pixels=scene.load()
        dx,dy=letters[0]
        return any(pixels[start+dx,dy]==color and sum(pixels[start+i,j]==color for i,j in letters)>.95*len(letters)
                   for start in range(3,319-x))
    until=monotonic()+22
    while monotonic()<until:
        scene=frame()
        if calling(scene):
            scene.save(root/'build/transeuntes-aviso.png')
            break
    else:raise AssertionError(('sin aviso en la calle baja',errors))
    page.wait_for_timeout(650)
    assert not calling(frame())
    assert not errors,errors
    browser.close()
    print('OK transeúnte de izquierda a derecha, fondo restaurado y paseo posterior')
