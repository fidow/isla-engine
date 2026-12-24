"""SC 88, 89 y 90 en el lienzo HD real. F8 y 3 abren una sesión de prueba en el bar."""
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
from recorrido_hd import HD, POINTS, project
from tipografia import speech_pixels

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/revision'
ASSETS = ROOT / 'assets'
LINES = json.loads((ROOT/'game/dialogues/taberna.json').read_bytes())
GLYPHS = json.loads((ASSETS/'fonts/1.json').read_bytes())['glyphs']
GLYPHS['™'] = GLYPHS[chr(15)]
with Image.open(ASSETS/'fonts/1.png') as sheet:
    FONT = sheet.copy()

# Alto de la primera franja del PNG, comienzo de la segunda y centro de la boca.
PORTRAITS = {79: (485, 486, 96, 102), 81: (496, 498, 196, 94), 82: (497, 499, 246, 92)}


def ink(label, x, y):
    """Píxeles de la fuente 1 en el panel inferior desde la fila 144."""
    result = set()
    for char in label:
        g = GLYPHS[char]
        for dy in range(g['h']):
            for dx in range(g['w']):
                if FONT.getpixel((g['u']+dx, g['v']+dy)):
                    result.add((y-144+g['y']+dy)*320+x+g['x']+dx)
        x += g['w']
    return result


def compare(number, idle, speaking):
    # La expresión es un recorte de la segunda franja. El resto del plano
    # sigue en la primera incluso mientras se leen los subtítulos.
    height, start, cx, cy = PORTRAITS[number]
    with Image.open(ASSETS/f'hd/{number:04}.png') as art:
        def color(x, y, offset=0):
            return art.getpixel(((2*x+1)*art.width//2560, offset+(2*y+1)*height//1152))

        border = [(x, y) for x in (11, 57, 1230, 1266) for y in range(316, 564, 7)]
        mouth = [(x, y) for x in range(4*cx-58, 4*cx+58, 3) for y in range(4*cy-27, 4*cy+27, 3)]
        changes = [p for p in mouth if color(*p) != color(*p, start)]
        assert len(changes) >= 300
        fixed = sum(idle.getpixel(p) == speaking.getpixel(p) == color(*p) for p in border)
        animated = sum(idle.getpixel(p) == color(*p) and speaking.getpixel(p) == color(*p, start)
                       for p in changes)
        print(f'LF {number}, fondo {fixed}/{len(border)}, boca {animated}/{len(changes)}', flush=True)
        return fixed == len(border) and animated == len(changes)


def run(browser, url):
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query))
    query['hd'] = '1'
    OUT.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={'width': 1600, 'height': 1080}, device_scale_factor=1)
    preserve_canvas(page)
    errors, missing = [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('requestfailed', lambda r: errors.append((r.url, r.failure)))
    page.goto(urlunsplit(parts._replace(query=urlencode(query))))
    page.wait_for_selector('#save:enabled', timeout=60000)
    page.wait_for_selector('#hd[aria-pressed=true]:enabled', timeout=60000)
    canvas = page.locator('#canvas')

    def frame(name):
        # Leer el framebuffer, sin el redondeo de altura de las capturas CSS.
        data = canvas.evaluate("c=>c.toDataURL('image/png').split(',')[1]")
        raw = b64decode(data)
        (OUT/f'retrato-hd-{name}.png').write_bytes(raw)
        with Image.open(BytesIO(raw)) as image:
            assert image.size == (1280, 800), image.size
            return image.convert('RGB')

    def click(x, y):
        box = canvas.bounding_box()
        canvas.click(position={'x': (x+.5)*box['width']/320, 'y': (y+.5)*box['height']/200})

    def panel():
        # Las dos pasadas de Scale2x preservan la mayoría de los 16 píxeles
        # de cada muestra de tinta 2 o 14 sobre el fondo negro del menú.
        return set(canvas.evaluate("""src=>{
            const c=document.createElement('canvas');
            c.width=1280;c.height=224;
            const ctx=c.getContext('2d',{willReadFrequently:true});
            ctx.drawImage(src,0,-576);
            const rgb=ctx.getImageData(0,0,1280,224).data, hits=new Uint8Array(320*56);
            const ink=[];
            for(let i=0;i<rgb.length;i+=4){
                const v=(rgb[i]<<16)|(rgb[i+1]<<8)|rgb[i+2];
                if(v!==0x00ab00&&v!==0xffff57)continue;
                const p=Math.floor(i/20480)*320+((i%5120)>>4);
                if(++hits[p]===9)ink.push(p);
            }
            return ink;
        }"""))

    def wait_menu(keys='', advance=False):
        expected = set()
        for row, key in enumerate(keys.split()):
            expected.update(ink(LINES[key][0], 0, 145+8*row))
        end = monotonic()+14
        while monotonic()<end:
            assert not errors, errors
            actual = panel()
            if actual == expected:
                return
            if advance and not actual:
                click(155, 95)
            page.wait_for_timeout(95)
        frame('error')
        raise AssertionError((keys, len(expected), len(actual), len(expected ^ actual)))

    def upper_pixels(points):
        return canvas.evaluate("""(src,points)=>{
            const c=document.createElement('canvas');
            c.width=1280;c.height=256;
            const ctx=c.getContext('2d',{willReadFrequently:true});
            ctx.drawImage(src,0,0);
            const rgb=ctx.getImageData(0,0,1280,256).data;
            return points.map(([x,y])=>Array.from(rgb.slice(4*(1280*y+x),4*(1280*y+x)+3)));
        }""", points)

    def pitch():
        # La voz 2 del vendedor usa tinta 9 al aparecer la expresión 853.
        points = [(4*x+2, 4*y+2) for x, y in speech_pixels(LINES['latest'][0], 184, 34)]
        end = monotonic()+8
        while monotonic()<end:
            assert not errors, errors
            if upper_pixels(points).count([87, 87, 255]) == len(points):
                return
            page.wait_for_timeout(70)
        frame('error')
        raise AssertionError('No se mostró la primera frase del anuncio')

    # Firma del fondo de la sala 28, con la cámara a la izquierda.
    xs, ys = HD[28]
    verbs = ink('Abrir', 2, 153) | ink('Hablar a', 48, 171)
    with Image.open(ASSETS/'hd/0028.png') as bar:
        expected = [list(bar.getpixel((project(x, xs), project(y, ys)))) for x, y in POINTS]

    def wait_bar():
        end = monotonic()+14
        while monotonic()<end:
            assert not errors, errors
            samples = upper_pixels(POINTS)
            if sum(a == b for a, b in zip(samples, expected)) >= 56 and verbs <= panel():
                return
            page.wait_for_timeout(100)
        frame('error')
        raise AssertionError(('No volvió el control al bar HD', errors))

    def talk(x, y, keys, room):
        page.keyboard.press('t')
        click(x, y)
        wait_menu(keys)
        return frame(f'{room}-reposo')

    def answer(index, keys):
        page.keyboard.press(str(index))
        wait_menu()
        wait_menu(keys, advance=True)

    def verify(room, idle):
        if not compare(room, idle, frame(f'{room}-gesto')):
            missing.append(room)

    def leave(index):
        page.keyboard.press(str(index))
        wait_menu()
        page.keyboard.press('Escape')
        wait_bar()

    page.keyboard.press('F8')
    page.keyboard.press('3')
    wait_bar()
    # SC 88 deja 837 activo mientras se elige una réplica sobre el nombre.
    idle = talk(97, 90, 'myName arePirate inCharge pleasure', 79)
    answer(1, 'likeName whoAreYou stupid offended')
    verify(79, idle)
    answer(2, 'become adventure unsure none')
    answer(1, 'whereGovernor pleasure')
    answer(1, 'whyNot welcomeEverywhere visit')
    answer(1, 'why pirateName badLuck')
    leave(2)  # pirateName habilita tellStory sin preparar una partida.

    # SC 89 mantiene el asombro de 849 hasta contestar sobre el fantasma.
    idle = talk(184, 111, 'introduce tellStory target disturb', 81)
    answer(2, 'afraid worse howDied sinister')
    answer(1, 'next secret tale')
    verify(81, idle)
    answer(1, 'introduce target drinkWhere disturb')
    leave(4)

    # SC 90 usa 853 durante el anuncio. Escape lleva a la oferta adicional.
    idle = talk(263, 101, 'yourself hat game goodbye', 82)
    page.keyboard.press('3')
    wait_menu()
    click(80, 90)
    pitch()
    verify(82, idle)
    page.keyboard.press('Escape')
    wait_menu('yourself hat advert goodbye', advance=True)
    leave(4)
    assert not errors, errors
    assert not missing, ('No coinciden los retratos HD o sus expresiones', missing)
    print('OK retratos HD 79, 81 y 82, opciones y regreso al bar')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?', default='http://127.0.0.1:8138/')
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
        try:
            run(browser, args.url)
        finally:
            browser.close()
