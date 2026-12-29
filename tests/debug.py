"""Prueba el selector en la compilación web con un perfil desechable."""
from pathlib import Path
from time import monotonic
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 830, 'height': 720}, has_touch=True)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#debug:enabled', timeout=60000)
    canvas = page.locator('canvas')
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(220)
    def tap(x, y):
        box = canvas.bounding_box()
        canvas.tap(position={'x':x*box['width']/320, 'y':y*box['height']/200})
        page.wait_for_timeout(300)
    def snap(name, menu=False, debug=False):
        page.wait_for_timeout(300)
        path = root/'build'/f'debug-{name}.png'
        canvas.screenshot(path=path)
        with Image.open(path) as raw:
            frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
            assert (frame.getpixel((4,42))==(8,16,32))==menu, name
            assert (frame.getpixel((271,3))==(16,24,48))==debug, name
            return frame
    def panel(frame):
        return len(set(frame.crop((0,153,148,190)).getdata()))>1
    def wait_scene(name,ready,timeout=18):
        # En las transiciones el inventario queda negro. Esperar también al
        # panel evita interpretar las casillas ocultas como objetos entregados.
        until=monotonic()+timeout
        while monotonic()<until:
            frame=snap(name,debug=True)
            if panel(frame) and ready(frame):return frame
        raise AssertionError((name,'no se alcanzó el estado esperado',errors))
    def saved():
        return page.evaluate("localStorage.getItem('isla.coast.save')")
    key('v')
    page.click('#save')
    original = saved()
    assert original and original.split()[2]=='38'
    key('Space')
    page.click('#debug')
    snap('menu', menu=True)
    tap(100,32)
    snap('viaje', menu=True)
    tap(100,125)
    recipe = snap('receta', debug=True)
    page.click('#save')
    assert saved()==original
    key('F8')
    key('1')
    cabin = snap('camarote', debug=True)
    assert recipe.crop((0,35,320,135)).tobytes()!=cabin.crop((0,35,320,135)).tobytes()
    page.click('#load')
    restored = snap('carga', debug=True)
    def matches(a,b):
        return sum(x==y for x,y in zip(a.crop((0,35,320,135)).getdata(),b.crop((0,35,320,135)).getdata()))>29000
    assert matches(recipe,restored) and not matches(cabin,restored)
    tap(292,5)
    key('ArrowLeft')
    key('ArrowUp')
    key('Enter')
    snap('embarque', debug=True)
    key('F9')
    snap('vuelta')
    assert saved()==original
    key('F8')
    key('ArrowRight')
    key('6')
    snap('isla',debug=True)
    key('r')
    snap('reinicio',debug=True)
    key('F8')
    tap(155,185)
    snap('fin')
    key('F8')
    tap(130,32)
    snap('isla-menu',menu=True)
    key('1')
    def music(value):
        page.wait_for_function("s=>document.querySelector('#audio').textContent===s",arg=value,timeout=18000)
    music('Música en curso')
    snap('titulo3',debug=True)
    key('Escape')
    music('Sin música en esta escena')
    snap('mono',debug=True)
    key('Escape')
    page.wait_for_timeout(1900)
    snap('herman',debug=True)
    key('Escape')
    buried=snap('arena',debug=True)
    tap(160,105)
    beach=wait_scene('playa',lambda frame:True)
    assert buried.crop((0,150,150,190)).tobytes()!=beach.crop((0,150,150,190)).tobytes()
    key('p')
    tap(24,92)
    page.wait_for_timeout(1400)
    fruit=snap('platano',debug=True)
    assert fruit.crop((157,153,220,162)).getbbox()
    assert len(set(fruit.crop((157,153,220,162)).getdata()))>1
    tap(260,45)
    music('Música en curso')
    snap('jungla',debug=True)
    tap(153,148)
    music('Sin música en esta escena')
    snap('regreso',debug=True)
    key('F8')
    key('3')
    key('i')
    key('6')
    key('F8')
    dropped=snap('fruta-caida',debug=True)
    assert dropped.crop((16,88,32,96)).tobytes()!=beach.crop((16,88,32,96)).tobytes()
    key('p')
    tap(24,92)
    page.wait_for_timeout(1700)
    three=snap('tres-platanos',debug=True)
    slot=(157,153,220,162)
    assert three.crop(slot).tobytes()!=fruit.crop(slot).tobytes()
    assert len(set(three.crop(slot).getdata()))>1
    key('F8')
    key('6')
    def rowOccupied(frame,row):
        y=153+9*row
        return len(set(frame.crop((157,y,221,y+9)).getdata()))>1
    rim=wait_scene('grieta',lambda f:rowOccupied(f,0) and rowOccupied(f,1))
    def tie(row,x,y):
        key('u')
        tap(166,156+row*9)
        tap(x,y)
    tie(0,106,103)
    branch_area=(104,80,128,112)
    ledge=wait_scene('rama',lambda f:not rowOccupied(f,0) and rowOccupied(f,1)
                     and f.crop(branch_area).tobytes()!=rim.crop(branch_area).tobytes())
    tie(1,138,70)
    root_area=(136,64,160,80)
    ropes=wait_scene('raiz',lambda f:ledge.crop(root_area).tobytes()!=f.crop(root_area).tobytes())
    key('p')
    tap(180,54)
    oar_area=(176,48,192,56)
    floor=wait_scene('remos',lambda f:rowOccupied(f,2) and not rowOccupied(f,0)
                     and f.crop(oar_area).tobytes()!=ropes.crop(oar_area).tobytes())
    page.click('#save')
    key('r')
    page.click('#load')
    wait_scene('grieta-cargada',lambda f:all(f.crop(area).tobytes()==floor.crop(area).tobytes()
                                             for area in (branch_area,root_area,oar_area)))
    tap(13,136)
    music('Música en curso')
    tap(151,149)
    music('Sin música en esta escena')
    snap('costa-remos',debug=True)
    key('u')
    # Tras bajar de la grieta la cámara de LF 20 se queda en la franja 56.
    tap(70,115)
    music('Música en curso')
    snap('remando',debug=True)
    tap(210,172)
    page.wait_for_timeout(2800)
    snap('mar',debug=True)
    tap(151,149)
    music('Sin música en esta escena')
    snap('desembarco',debug=True)
    assert saved()==original
    key('F8')
    key('4')
    page.wait_for_timeout(650)
    tap(151,126)
    page.wait_for_timeout(800)
    grove=snap('claro-desde-mapa',debug=True)
    assert len(set(grove.crop((0,153,148,190)).getdata()))>1
    tap(20,103)
    page.wait_for_timeout(1500)
    music('Música en curso')
    key('F8')
    # Seleccionar la fruta mientras el mono permanece junto al árbol.
    box=canvas.bounding_box()
    def point(x,y):
        page.mouse.click(box['x']+(x+.5)*box['width']/320,box['y']+(y+.5)*box['height']/200)
    page.keyboard.press('5')
    page.keyboard.press('g')
    point(166,156)
    point(214,96)
    page.wait_for_timeout(5100)
    ate=snap('mono-comio',debug=True)
    assert len(set(ate.crop((157,153,220,162)).getdata()))==1
    assert len(set(ate.crop((157,162,240,172)).getdata()))>1
    key('i')
    key('3')
    key('F8')
    bunch=snap('cuatro-frutas',debug=True)
    assert len(set(bunch.crop((157,153,220,162)).getdata()))>1
    page.click('#save')
    key('r')
    page.click('#load')
    loaded=snap('claro-cargado',debug=True)
    assert bunch.crop((157,153,240,162)).tobytes()==loaded.crop((157,153,240,162)).tobytes()
    def appetite(name):
        key('l')
        point(214,96)
        shot=snap(name,debug=True)
        assert len(set(shot.crop((0,153,148,190)).getdata()))==1
        key('Escape')
        return shot.crop((40,10,300,65)).tobytes()
    hungry=appetite('mono-hambre')
    for count in range(2,6):
        page.keyboard.press('g')
        point(166,156)
        point(214,96)
        page.wait_for_timeout(4000)
        state=snap('entrega-'+str(count),debug=True)
        assert len(set(state.crop((157,162,240,172)).getdata()))>1
        assert (len(set(state.crop((157,153,220,162)).getdata()))==1)==(count==5)
        if count==2:more=appetite('mono-mas')
    happy=appetite('mono-feliz')
    assert len({hungry,more,happy})==3
    tap(300,93)
    page.wait_for_timeout(1300)
    south=snap('salida-claro',debug=True)
    assert len(set(south.crop((0,153,148,190)).getdata()))>1
    tap(105,101)
    page.wait_for_timeout(2600)
    together=snap('mono-sigue',debug=True)
    assert south.crop((98,92,115,110)).tobytes()!=together.crop((98,92,115,110)).tobytes()
    assert saved()==original
    key('F8')
    key('3')
    coast=snap('sin-fruta',debug=True)
    assert len(set(coast.crop((157,153,220,162)).getdata()))==1
    assert len(set(coast.crop((157,162,240,172)).getdata()))>1
    key('i')
    before=snap('inventario',menu=True)
    key('1')
    tap(100,70)
    after=snap('inventario-lleno',menu=True)
    assert before.crop((240,63,312,80)).tobytes()!=after.crop((240,63,312,80)).tobytes()
    key('F8')
    added=snap('fruta-debug',debug=True)
    assert len(set(added.crop((157,153,220,162)).getdata()))>1
    page.click('#save')
    key('r')
    page.click('#load')
    restored=snap('fruta-cargada',debug=True)
    assert added.crop((157,153,220,162)).tobytes()==restored.crop((157,153,220,162)).tobytes()
    tap(85,193)
    snap('mochila',debug=True)
    tap(290,5)
    tap(155,10)
    snap('objetos-tactil',menu=True)
    tap(155,10)
    tap(100,32)
    key('1')
    key('i')
    key('5')
    key('F8')
    supplied=snap('receta-debug',debug=True)
    assert len(set(supplied.crop((157,171,240,180)).getdata()))>1
    assert saved()==original
    key('F9')
    assert saved()==original
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    page.click('#save')
    assert saved().split()[2:5]==original.split()[2:5]
    assert not errors, errors
    browser.close()
    print('OK debug: teclado, táctil, regreso, ranura aislada')
