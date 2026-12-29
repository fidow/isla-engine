"""Observa el trayecto de la tienda a la iglesia y la restauración de las puertas."""
from color_vga import vga_bytes
from io import BytesIO
import json
from pathlib import Path
from reloj_vga import instalar_reloj

from PIL import Image,ImageChops
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
colors=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0034.json').read_bytes())]
camera=480
doors={}
with Image.open(root/'assets/backgrounds/0034.png') as bg:
    for obj in json.loads((root/'game/rooms/0034.json').read_bytes())['objects']:
        n=obj['id']
        if n not in (446,447):continue
        x,y=obj['x'],obj['y']
        with Image.open(root/f'assets/objects/0034-{n:04}.png') as tile:
            # Sólo interesan los píxeles que realmente cambian al abrir.
            doors[n]=[(x+i-camera,y+j,colors[tile.getpixel((i,j))])
                      for j in range(tile.height) for i in range(tile.width)
                      if colors[tile.getpixel((i,j))]!=colors[bg.getpixel((x+i,y+j))]]
        assert len(doors[n])>100

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    instalar_reloj(page)
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def frame():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    # Mismo inicio de exploración que en iglesia.py, con las dos puertas cerradas.
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.click('#save')
    state=page.evaluate("localStorage.getItem('isla.coast.save')").split()
    assert state[2]=='38'
    state[2:5]=['34','750','128']
    state[7]='1'
    # Tras haber conocido al sheriff. En la primera visita, el aviso de
    # LS 203 puede ocupar la fachada en la muestra de partida y confundir
    # la retirada del texto con una hoja de la puerta sin restaurar.
    state.append('ALLEY')
    # Vigésima salida de la secuencia de SC 47 con el callejón libre.
    # Retroceder hasta doce pasos antes de que aparezca el actor 8.
    state.extend('TRAFFIC R 0 168 2646784881 3797711706 4 12 0 -1 -1 -1 -1 -1'.split())
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.evaluate('holdClock()')
    page.click('#load')
    page.evaluate('gameCycles(1)')
    base=frame()
    base.save(root/'build/calle-alta-inicio.png')
    closed=base.load()
    for samples in doors.values():
        assert sum(closed[x,y]==c for x,y,c in samples)<.1*len(samples)

    # La fachada tapa al peatón en el centro. Medir a ambos lados antes de abrir la iglesia.
    first=(133,75,174,136)
    second=(53,75,80,127)
    def changes(diff,region):
        return sum(rgb!=(0,0,0) for rgb in diff.crop(region).getdata())
    opened=set()
    phase=0
    # El siguiente peatón se programa para dentro de 61 ciclos.
    for cycle in range(60):
        page.evaluate('gameCycles(1)')
        image=frame()
        pixels=image.load()
        diff=ImageChops.difference(image,base)
        for n,samples in doors.items():
            # El transeúnte puede tapar parcialmente la hoja de la puerta.
            if n not in opened and sum(pixels[x,y]==c for x,y,c in samples)>.55*len(samples):
                opened.add(n)
                image.save(root/'build'/f'calle-alta-puerta-{n}.png')
        a,b=changes(diff,first),changes(diff,second)
        if phase==0 and a>=20 and not b:
            page.click('#save')
            current=page.evaluate("localStorage.getItem('isla.coast.save')").split()
            walker=current.index('TRAFFIC')+13
            assert current[walker+1:walker+3]==['5','4'],current[walker:]
            image.save(root/'build/calle-alta-tienda.png')
            phase=1
        elif phase==1 and not a and b>=20 and 447 not in opened:
            image.save(root/'build/calle-alta-iglesia.png')
            phase=2
        elif phase==2 and opened=={446,447} and not diff.crop((48,70,200,133)).getbbox():
            image.save(root/'build/calle-alta-restaurada.png')
            break
    else:
        image.save(root/'build/calle-alta-error.png')
        raise AssertionError((phase,opened,a,b,errors))
    assert not errors,errors
    browser.close()
    print('OK tránsito hacia la iglesia y fondo restaurado. Puertas observadas',sorted(opened))
