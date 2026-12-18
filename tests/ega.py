"""Con la web en 127.0.0.1:8138, prueba F10 y los clics lógicos de 320 × 200."""
from io import BytesIO
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright


assets = Path(__file__).resolve().parents[1] / 'assets'
vga = [tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0038.json').read_bytes())]
ega = [tuple(bytes.fromhex(c)) for c in (
    '000000 0000aa 00aa00 00aaaa aa0000 aa00aa aa5500 aaaaaa '
    '555555 5555ff 55ff55 55ffff ff5555 ff55ff ffff55 ffffff').split()]
table = json.loads((assets/'ega.json').read_bytes())['0038']
assert len(table) == 512
costume = json.loads((assets/'animations/0001.json').read_bytes())['palette']
actor_inks = {vga[i]: i for i in costume if vga.count(vga[i]) == 1}
with Image.open(assets/'backgrounds/0038.png') as source:
    assert source.mode == 'P' and source.size == (320, 144)
    background = source.copy()


def pair(index, y, dither):
    if not dither:
        return vga[index], vga[index]
    left = 2*index + y%2
    return ega[int(table[left], 16)], ega[int(table[left ^ 1], 16)]


# Franja de cielo sin actores, fuego ni mensajes del guardado.
sky = [(x, y, background.getpixel((x, y))) for y in range(18, 42) for x in range(20, 240)]
assert all(any(y%2 == row and len(set(pair(i, y, True))) == 2 for _, y, i in sky)
           for row in (0, 1))


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 1200, 'height': 900})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled', timeout=60000)
    canvas = page.locator('canvas')
    # En el lienzo SDL de 960 × 600, los extremos de cada tripleta horizontal
    # corresponden a los dos puntos EGA. Se evita muestrear el centro ambiguo.
    page.add_style_tag(content='canvas {width:960px!important;height:600px!important}')
    canvas.evaluate("""c=>{
        c.parentElement.style.width='960px'
        c.parentElement.style.height='600px'
        const {x,y}=c.getBoundingClientRect()
        c.style.transform='translate('+(Math.round(x)-x)+'px,'+(Math.round(y)-y)+'px)'
    }""")

    def frame(dither):
        expected = [(x, y, pair(i, y, dither)) for x, y, i in sky]
        deadline = monotonic() + 5
        while monotonic() < deadline:
            with Image.open(BytesIO(canvas.screenshot())) as raw:
                assert raw.size == (960, 600), raw.size
                image = raw.convert('RGB').resize((640, 200), Image.Resampling.NEAREST)
            pixels = image.load()
            for x, y, colors in expected:
                actual = pixels[2*x, y], pixels[2*x+1, y]
                if actual != colors:
                    break
            else:
                return image
        raise AssertionError(('EGA' if dither else 'VGA', x, y, actual, colors))

    def save(room=38):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        page.wait_for_function("localStorage.getItem('isla.coast.save')!==null", timeout=5000)
        fields = page.evaluate("localStorage.getItem('isla.coast.save')").split()
        assert fields[0] == 'ISLA' and fields[2] == str(room), fields[:6]
        return tuple(map(int, fields[3:5]))

    def walk(x, y):
        canvas.click(position={'x': 3*x+1, 'y': 3*y+1})
        page.wait_for_timeout(3500)
        assert save() == (x, y)

    page.wait_for_timeout(450)
    page.keyboard.press('v')
    page.wait_for_timeout(350)
    frame(False)
    assert save() != (175, 106)
    canvas.focus()
    page.keyboard.press('F10')
    frame(True)
    walk(175, 106)
    patterned = frame(True).load()
    canvas.focus()
    page.keyboard.press('F10')
    restored = frame(False).load()
    # Aislar el traje quieto por sus tintas VGA únicas y su diferencia con el
    # fondo. El cálculo de pares no reutiliza la conversión del motor.
    counts = [0, 0]
    for y in range(60, 106):
        for x in range(160, 191):
            color = restored[2*x, y]
            if color not in actor_inks or color == vga[background.getpixel((x, y))]:
                continue
            assert restored[2*x+1, y] == color
            expected = pair(actor_inks[color], y, True)
            actual = patterned[2*x, y], patterned[2*x+1, y]
            assert actual == expected, (x, y, actual, expected)
            if expected[0] != expected[1]:
                counts[y%2] += 1
    assert min(counts) >= 10, counts
    assert save() == (175, 106)
    walk(210, 106)
    page.click('#ega')
    frame(True)
    assert page.get_attribute('#ega','aria-pressed') == 'true'
    page.click('#ega')
    frame(False)
    assert save() == (210, 106)
    # La misma capa 659 usa los registros 4 y 5 en 202 y 215.
    # Contrastar los dos puntos de cada pétalo con el fondo del bosque.
    forest = json.loads((assets/'ega.json').read_bytes())['0058']
    with Image.open(assets/'objects/0058-0659.png') as layer:
        petals = [(248+x,104+y,layer.getpixel((x,y))) for y in range(layer.height)
                  for x in range(layer.width) if layer.getpixel((x,y)) in (196,197)]
    assert len(petals)==162
    state=page.evaluate("localStorage.getItem('isla.coast.save')").split()
    state[7]='1'
    page.click('#ega')
    for room in (202,215,202):
        state[2:5]=[str(room),'27','110']
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(450)
        assert save(room)[0]<200
        assert page.evaluate("localStorage.getItem('isla.coast.save')").split()[2]==str(room)
        mapping={4:14,5:6} if room==215 else {}
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            image=raw.convert('RGB').resize((640,200), Image.Resampling.NEAREST)
        for x,y,index in petals:
            for dot in (0,1):
                ink=int(forest[2*index+(dot^(y%2))],16)
                color=image.getpixel((2*x+dot,y))
                assert color==ega[mapping.get(ink,ink)],(room,x,y,index,dot,ink,color)
    print('OK 162 píxeles de la capa 659 en los claros 202, 215 y 202')
    assert not errors, errors
    browser.close()
    print('OK F10 en el mirador, tramado del fondo y del traje, paseos EGA y VGA.', counts)
