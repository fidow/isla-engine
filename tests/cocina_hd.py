"""Sala 41 HD desde el bar. Solo se prepara la posición inicial detrás de la cortina."""
import argparse
from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
from time import monotonic
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from PIL import Image
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas
from retratos_hd import ink
from tipografia import speech_pixels

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/revision'
LINES = json.loads((ROOT/'game/dialogues/respuestas.json').read_bytes())
ITEMS = [(331, 'cacho de carne'), (333, 'cacerola'), (378, 'pescado')]


def crop(image, box):
    return image.crop(tuple(v*4 for v in box))


def changed(before, after, box):
    a, b = crop(before, box), crop(after, box)
    return sum(x != y for x, y in zip(a.getdata(), b.getdata()))


def background(entry):
    # En el primer tramo vertical (0 a 60) se muestrean los centros de
    # píxel. Solo tomar columnas de anclaje, fuera del texto y los actores.
    anchors = ((8, 45), (24, 149), (51, 301), (216, 1266),
               (257, 1483), (277, 1633), (290, 1687))
    with Image.open(ROOT/'assets/hd/0041.png') as art:
        pairs = [(entry.getpixel((4*x, y)), art.getpixel((u, (2*y+1)*353//480)))
                 for x, u in anchors for y in range(64, 236, 4)]
    return sum(a == b for a, b in pairs), len(pairs)


def inventory(image, state, count):
    assert state[199:202] == ['1']*count+['0']*(3-count), state[199:]
    order = ['@MELEEORDER', str(count)] + [str(n) for n, _ in ITEMS[:count]]
    if count:
        assert state[-len(order):] == order, state[199:]
    else:
        assert '@MELEEORDER' not in state
    for i, (_, name) in enumerate(ITEMS):
        dots = ink(name, 157, 162+i*9)
        actual = sum(image.getpixel((4*(p%320)+2, 4*(144+p//320)+2)) == (87, 255, 255)
                     for p in dots)
        assert actual == (len(dots) if i < count else 0), (name, count, actual, len(dots))


def run(browser, url):
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query))
    query['hd'] = '1'
    OUT.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={'width': 1600, 'height': 1080}, device_scale_factor=1)
    preserve_canvas(page)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('requestfailed', lambda r: errors.append((r.url, r.failure)))
    page.goto(urlunsplit(parts._replace(query=urlencode(query))))
    page.wait_for_selector('#save:enabled', timeout=60000)
    page.wait_for_selector('#hd[aria-pressed=true]:enabled', timeout=60000)
    canvas = page.locator('#canvas')

    def frame(name, data=None):
        # El alto CSS puede redondear a 801. Leer siempre el lienzo real.
        if data is None:
            data = canvas.evaluate("c=>c.toDataURL('image/png').split(',')[1]")
        raw = b64decode(data)
        (OUT/f'cocina-hd-{name}.png').write_bytes(raw)
        with Image.open(BytesIO(raw)) as image:
            assert image.size == (1280, 800), image.size
            assert not errors, errors
            return image.convert('RGB')

    def act(x, y, key=None):
        if key:
            page.keyboard.press(key)
        box = canvas.bounding_box()
        canvas.click(position={'x': (x+.5)*box['width']/320, 'y': (y+.5)*box['height']/200})

    def save(name, ready, timeout=14):
        # El guardado queda bloqueado durante la marcha. Las condiciones
        # distinguen el siguiente estado del anterior todavía en la ranura.
        end = monotonic()+timeout
        while monotonic()<end:
            assert not errors, errors
            page.click('#save')
            data = page.evaluate("localStorage.getItem('isla.coast.save')||''").split()
            if data and ready(data):
                assert data[:2] == ['ISLA', '23']
                print(name, data[2:5], data[199:202], data[205:207], flush=True)
                return data
            page.wait_for_timeout(100)
        frame('error')
        raise AssertionError((name, data[:9], data[199:], errors))

    def speech(name, key, x, y):
        text = LINES[key][0]
        points = [(4*u+2, 4*v+2) for u, v in speech_pixels(text, x, y)]
        assert points
        # Esperar el texto y capturarlo antes de que avance el guion.
        data = page.wait_for_function("""points=>{
            const src=document.querySelector('#canvas'), c=document.createElement('canvas');
            c.width=1280;c.height=320;
            const ctx=c.getContext('2d',{willReadFrequently:true});
            ctx.drawImage(src,0,0);
            const rgb=ctx.getImageData(0,0,c.width,c.height).data;
            for(const [x,y] of points){
                const i=(1280*y+x)*4;
                if(rgb[i]!==255||rgb[i+1]!==255||rgb[i+2]!==255)return false;
            }
            return src.toDataURL('image/png').split(',')[1];
        }""", arg=points, timeout=8000).json_value()
        return frame(name, data)

    def fly(reference):
        # La primera subida recorre 30 píxeles lógicos y el tablón solo
        # permanece inclinado dos ciclos. Observar el agua sobre el pescado.
        points = [(x, y) for x in range(240*4, 271*4, 4) for y in range(23*4, 116*4, 4)]
        samples = [[x, y, *reference.getpixel((x, y))] for x, y in points]
        act(301, 134)
        return page.wait_for_function("""samples=>{
            const src=document.querySelector('#canvas'), c=document.createElement('canvas');
            c.width=1280;c.height=464;
            const ctx=c.getContext('2d',{willReadFrequently:true});
            ctx.drawImage(src,0,0);
            const rgb=ctx.getImageData(0,0,c.width,c.height).data;
            let n=0;
            for(const [x,y,r,g,b] of samples){
                const i=(1280*y+x)*4;
                if(rgb[i]!==r||rgb[i+1]!==g||rgb[i+2]!==b)++n;
            }
            return n>15&&src.toDataURL('image/png').split(',')[1];
        }""", arg=samples, timeout=6500).json_value()

    page.keyboard.press('v')
    seed = save('Mirador', lambda d: d[2] == '38')
    # Mismo estado de servicio que en umbral.py. No se toca el inventario.
    seed[2:5] = ['28', '593', '128']
    seed[7] = '1'
    seed[207:211] = ['0', '0', '0', '1', '@CURTAIN', '@DETOUR', '114', '130', '0']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)", ' '.join(seed)+'\n')
    page.click('#load')
    initial = save('Bar', lambda d: d != seed and d[2:5] == seed[2:5] and '@CURTAIN' in d)
    inventory(frame('bar'), initial, 0)
    act(284, 92)  # OC 323
    kitchen = save('Cocina', lambda d: d[2:5] == ['41', '51', '129'])
    entry = frame('entrada')
    inventory(entry, kitchen, 0)
    assert kitchen[210] == '1' and kitchen[205] == '0' and 'GULL' not in kitchen
    matches, total = background(entry)

    act(40, 100, 'c')  # OC 894
    save('Cerrar al bar', lambda d: d[210] == '0')
    closed = frame('cerrada')
    door = (26, 81, 39, 113)
    assert changed(entry, closed, door) > 200, 'La puerta 894 no cambió'
    act(40, 100, 'o')
    save('Abrir al bar', lambda d: d[210] == '1')
    act(78, 100, 'p')
    meat = save('Carne', lambda d: d[199] == '1')
    inventory(frame('carne'), meat, 1)
    act(111, 116, 'p')
    pan = save('Cacerola', lambda d: d[200] == '1')
    inventory(frame('cacerola'), pan, 2)
    act(51, 129)  # Apartarse de las dos zonas de recogida.
    packed = save('Recogida', lambda d: d[3:5] == ['51', '129'])
    empty = frame('recogida')
    inventory(empty, packed, 2)
    for name, box in [('carne', (64, 96, 96, 104)), ('cacerola', (104, 112, 120, 120))]:
        assert changed(entry, empty, box) > 100, name

    # Cambiar una puerta después de guardar. Recuperar el estado anterior
    # mediante el botón de carga sin sustituir el contenido de la ranura.
    act(40, 100, 'c')
    end = monotonic()+5
    while changed(empty, frame('antes-de-cargar'), door) <= 200:
        assert monotonic() < end, 'No se cerró la puerta antes de cargar'
    page.click('#load')
    end = monotonic()+7
    while True:
        restored = frame('restaurada')
        if changed(empty, restored, door) == 0:
            break
        assert monotonic() < end, 'La puerta no se restauró'
    inventory(restored, packed, 2)
    assert changed(empty, restored, (64, 96, 120, 120)) == 0

    act(211, 90, 'o')  # OC 324
    pier = save('Muelle', lambda d: d[205:207] == ['1', '0'] and 'GULL' in d)
    assert pier[3:5] == ['175', '129']
    gull = frame('muelle')
    assert changed(empty, gull, (192, 73, 222, 127)) > 200, 'La puerta 324 no cambió'
    assert changed(empty, gull, (241, 116, 270, 134)) > 100, 'No llegó la gaviota'
    act(239, 131, 'p')
    speech('replica', 'kitchenBird', 237, 49)
    page.keyboard.press('Escape')
    act(294, 131)
    ready = save('Tablón', lambda d: d[3:5] == ['294', '131'])
    board = frame('tablon')
    inventory(board, ready, 2)

    for n in (1, 2):
        airborne = frame(f'salto-{n}', fly(board))
        assert changed(board, airborne, (249, 120, 277, 142)) > 100, 'No se inclinó el tablón'
        landing = save(f'Vuelo {n}', lambda d: d[206] == str(n))
        assert 'GULL' not in landing and landing[201] == '0'

    # El tercer vuelo permite caminar hasta el pescado antes de que aterrice.
    frame('salto-3', fly(board))
    act(239, 131, 'p')
    fish = save('Pescado', lambda d: d[201] == '1')
    inventory(frame('pescado'), fish, 3)
    act(301, 134)
    stuck = speech('enganche', 'kitchenBoard', 240, 51)
    assert changed(entry, stuck, (232, 128, 248, 136)) > 100, 'Sigue el pescado en el muelle'
    page.keyboard.press('Escape')
    act(40, 100)
    bar = save('Regreso al bar', lambda d: d[2] == '28')
    assert '@CURTAIN' not in bar and bar[205:207] == ['1', '2']
    inventory(frame('vuelta'), bar, 3)
    assert not errors, errors
    assert matches == total, ('Fondo HD de la cocina y el muelle', matches, total)
    print(f'OK cocina HD {matches}/{total}, puertas, guardado, inventario, gaviota y tablón')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', help='URL de la web que se va a probar')
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
        try:
            run(browser, args.url)
        finally:
            browser.close()
