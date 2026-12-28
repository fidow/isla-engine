"""Recorrido desde el mirador sin F8 ni partidas preparadas. Requiere la web con isla.hd."""
import argparse
from base64 import b64decode
from io import BytesIO
from pathlib import Path
from time import monotonic
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from PIL import Image
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'build/revision'
# Puntos de referencia entre el mapa navegable y los PNG de cada panorama.
HD = {
    38: ([(0, 0), (82, 475), (142, 830), (194, 1144), (227, 1332), (295, 1726), (320, 1870)],
         [(0, 0), (44, 267), (88, 519), (115, 679), (144, 841)]),
    33: ([(0, 0), (136, 295), (222, 481), (277, 598), (443, 955), (579, 1238),
          (650, 1390), (697, 1498), (729, 1566), (819, 1750), (1008, 2170)],
         [(0, 213), (70, 355), (84, 387), (128, 482), (144, 513)]),
    28: ([(0, 0), (32, 97), (69, 217), (127, 402), (179, 555), (252, 778), (309, 960),
          (342, 1057), (369, 1144), (383, 1162), (495, 1556), (528, 1633), (594, 1841),
          (623, 1935), (640, 1983)],
         [(0, 147), (46, 295), (72, 378), (93, 443), (104, 472), (112, 501),
          (121, 527), (128, 550), (144, 643)])}

POINTS = [(x, y) for x in range(10, 1270, 53) for y in (41, 85, 162, 218)]


def project(k, anchors):
    for (x, a), (y, b) in zip(anchors, anchors[1:]):
        if k < 4*y:
            return a + ((2*(k-4*x)+1)*(b-a)) // (8*(y-x))
    raise ValueError(k)


def colors(image, positions):
    return [int.from_bytes(bytes(image.getpixel(p)), 'big') for p in positions]


def signatures():
    # 96 píxeles por encuadre. El muelle desplaza la cámara de ocho en ocho.
    for room, (xs, ys) in HD.items():
        hd = Image.open(ROOT/f'assets/hd/{room:04}.png').convert('RGB')
        classic = Image.open(ROOT/f'assets/backgrounds/{room:04}.png').convert('RGB')
        cameras = range(0, 689, 8) if room == 33 else (0, 320) if room == 28 else (0,)
        for c in cameras:
            yield room, c, True, colors(hd, [(project(x+c*4, xs), project(y, ys)) for x, y in POINTS])
            yield room, c, False, colors(classic, [(x//4+c, y//4) for x, y in POINTS])


def check_progress(before, after):
    # Tras los campos fijos avanzan el reloj y las posturas de la taberna.
    # El temporizador del cocinero y el giro miden los mismos pasos.
    a, b = before.split(), after.split()
    for data in (a, b):
        assert len(data) == 230 and data[211] == '@BAR28', data[207:]
        assert int(data[212]) > 0 and 325 <= int(data[213]) <= 327
        assert data[214] in ('368', '369') and all(0 <= int(n) <= 2 for n in data[221:])
    assert int(b[212])-int(a[212]) == int(a[207])-int(b[207]), (a[207:], b[207:])
    a, b = a[:211], b[:211]
    changed = [(i, u, v) for i, (u, v) in enumerate(zip(a, b))
               if u != v and i not in (3, 4, 5, 33, 207)]
    assert not changed, changed
    assert 0 < int(b[207]) <= int(a[207]), (a[207], b[207])


def check_lamp(canvas, reference):
    # Capturar el lienzo real durante la partida. Se identifica cada postura
    # por la botella y la vela superior, sin depender de la velocidad de la GPU.
    src = canvas.evaluate("""async src=>{
        const c=document.createElement('canvas');
        c.width=224;c.height=288;
        const ctx=c.getContext('2d',{willReadFrequently:true});
        const found={}, end=performance.now()+12000;
        while(performance.now()<end && Object.keys(found).length<6){
            await new Promise(resolve=>requestAnimationFrame(resolve));
            ctx.drawImage(src,600,0,224,288,0,0,224,288);
            const rgb=ctx.getImageData(0,0,224,288).data;
            if(!rgb[0] && !rgb[1] && !rgb[2])continue; // Aviso de guardado.
            let sum=0,n=0;
            for(let i=0;i<rgb.length;i+=4){
                const r=rgb[i],g=rgb[i+1],b=rgb[i+2];
                if(g>80 && 2*g>3*r && 2*b<g){sum+=(i/4)%224;n++}
            }
            if(n<90)continue;
            const x=sum/n;
            const frame=x<28?3:x<60?4:x<130?2:x>195?5:rgb[4*(131*224+55)]>200?0:1;
            if(!found[frame])found[frame]=c.toDataURL('image/png').split(',')[1];
        }
        return found;
    }""")
    assert set(src) == set('012345'), sorted(src)
    frames = []
    for i in range(6):
        data = b64decode(src[str(i)])
        (OUT/f'lampara-hd-{i}.png').write_bytes(data)
        with Image.open(BytesIO(data)) as image:
            frames.append(image.convert('RGB'))
    if reference is not None:
        expected = reference.read_bytes()
        stride = 224*288*3
        assert len(expected) == 6*stride, len(expected)
        for i,frame in enumerate(frames):
            assert frame.tobytes() == expected[i*stride:(i+1)*stride], ('Diferencia en la lámpara', 335+i)
        print('Coinciden 387072 píxeles RGB con el ejecutable nativo', flush=True)
    for i,current in enumerate(frames):
        def changed(x0, y0, x1, y1):
            box = (x0-600, y0, x1-600, y1)
            return sum(a != b for a,b in zip(current.crop(box).getdata(), frames[i-1].crop(box).getdata()))
        links = [changed(701, y, 730, y+18) for y in range(0, 108, 18)]
        ring = changed(699, 110, 724, 126)
        ribs = changed(630, 260, 691, 278) + changed(731, 260, 790, 278)
        tip = changed(699, 273, 723, 280)
        assert min(links)>120 and ring>150 and ribs>40 and tip>20, (i, links, ring, ribs, tip)
        assert changed(600, 0, 700, 110) == changed(730, 0, 824, 110) == 0
        print('Lámpara', 335+i, sum(links), ring, ribs, tip, flush=True)


def run(browser, url, reference=None):
    parts = urlsplit(url)
    query = [(k, v) for k, v in parse_qsl(parts.query) if k != 'hd']
    classic = urlunsplit(parts._replace(query=urlencode(query)))
    high = urlunsplit(parts._replace(query=urlencode(query + [('hd', '1')])))
    table = list(signatures())
    OUT.mkdir(parents=True, exist_ok=True)
    page = browser.new_page(viewport={'width': 1600, 'height': 1080}, device_scale_factor=1)
    preserve_canvas(page)
    errors, requests, downloads = [], [], []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.on('console', lambda m: errors.append(m.text) if m.type == 'error' else None)
    page.on('requestfailed', lambda r: errors.append((r.url, r.failure)))

    def package(request):
        return urlsplit(request.url).path.endswith('/isla.hd')

    page.on('request', lambda r: requests.append(r.url) if package(r) else None)
    page.on('response', lambda r: downloads.append(r.status) if package(r) else None)
    canvas = page.locator('#canvas')

    def capture(name):
        # Leer el tamaño real del framebuffer. El alto CSS puede redondear a 801.
        raw = canvas.evaluate("c => c.toDataURL('image/png').split(',')[1]")
        (OUT/f'recorrido-hd-{name}.png').write_bytes(b64decode(raw))
        print(name, flush=True)

    def mode(active):
        page.wait_for_function("""active=>{
            const hd=document.querySelector('#hd'), c=document.querySelector('#canvas');
            return !hd.hidden && !hd.disabled && hd.getAttribute('aria-pressed')===String(active)
                && (!active || (c.width===1280 && c.height===800));
        }""", arg=active, timeout=60000)
        params = dict(parse_qsl(urlsplit(page.url).query))
        assert params.get('hd') == ('1' if active else None), page.url
        width, height = canvas.evaluate('c=>[c.width,c.height]')
        assert (width, height) in ((1280, 800), (960, 600)), (width, height)
        print('HD' if active else 'Clásico', width, height, flush=True)
        assert not errors, errors

    def start(address, active):
        page.goto(address)
        page.wait_for_selector('#save:enabled', timeout=60000)
        mode(active)

    def read(points):
        return canvas.evaluate("""(src,points)=>{
            const c=document.createElement('canvas');
            c.width=src.width;c.height=src.height;
            const ctx=c.getContext('2d',{willReadFrequently:true});
            ctx.drawImage(src,0,0);
            const rgb=ctx.getImageData(0,0,c.width,c.height).data;
            return points.map(([x,y])=>{
                const i=4*(y*c.width+x);
                return (rgb[i]<<16)|(rgb[i+1]<<8)|rgb[i+2];
            });
        }""", points)

    def await_value(name, check, timeout=16):
        limit = monotonic() + timeout
        while monotonic() < limit:
            assert not errors, errors
            result = check()
            if result is not None:
                return result
            page.wait_for_timeout(100)
        capture('error')
        raise AssertionError((name, errors, slot()))

    def camera(room, active=True):
        # SDL puede iniciar el dibujo clásico en una ventana ×3 o ×4.
        scale = 4 if active else canvas.evaluate('c=>c.width/320')
        points = POINTS if active else [(scale*(x//4)+1, scale*(y//4)+1) for x, y in POINTS]
        actual = read(points)
        score, left = max((sum(a == b for a, b in zip(actual, sample)), c)
                          for n, c, hd, sample in table if n == room and hd == active)
        return left if score >= 56 else None

    def room(number, left, active=True):
        await_value(('sala', number, left, active), lambda: True if camera(number, active) == left else None)

    def click(x, y, button='left'):
        box = canvas.bounding_box()
        canvas.click(position={'x': (x+.5)*box['width']/320, 'y': (y+.5)*box['height']/200}, button=button)

    def slot():
        return page.evaluate("localStorage.getItem('isla.coast.save')")

    def save(left):
        # Guardar solo es posible cuando termina el paseo. Conservar el
        # contenido escrito por el juego. Exigir una escritura nueva evita
        # releer la ranura anterior cuando el botón aún no puede guardar.
        prior = slot()

        def ready():
            page.click('#save')
            data = slot()
            if data and data != prior and (int(data.split()[3]) >= 320) == bool(left):
                return data

        data = await_value(('guardar', left), ready)
        record = data.split()
        assert record[:3] == ['ISLA', '23', '28'] and record[7:9] == ['1', '1'], record[:10]
        # OC 322 al entrar y OC 328 al cruzar el telón.
        expected = (330, 137, 2) if left else (67, 125, 1)
        assert tuple(map(int, record[3:6])) == expected, (record[3:6], expected)
        print('Bar', record[3:8], flush=True)
        return data

    start(classic, False)
    room(38, 0, False)
    assert slot() is None and not requests, requests
    start(high, True)
    room(38, 0)
    assert len(requests) == 1 and downloads == [200], (requests, downloads)
    capture('mirador')

    page.keyboard.press('Escape')
    chapter = Image.open(ROOT/'assets/hd/0096.png').convert('RGB')
    points = [(x, y) for y in range(200, 580, 13) for x in range(110, 1170, 17)]
    matches = [(x, y, chapter.getpixel(((2*x+1)*chapter.width//2560, (2*y+1)*chapter.height//1600)))
               for x, y in points]
    dots = [(x, y) for x, y, c in matches if max(c) > 40]
    title = [int.from_bytes(bytes(c), 'big') for _, _, c in matches if max(c) > 40]
    assert len(dots) > 100

    def chapter_visible():
        return True if read(dots) == title else None
    await_value('cartela de la primera parte', chapter_visible)
    capture('primera-parte')
    page.keyboard.press('Escape')
    room(33, 0)
    capture('muelle')
    # OC 438. Las dos líneas de la campaña y el retrato pertenecen a la
    # fachada. Una imagen que vuelva a mostrar la jarra no pasa esta prueba.
    with Image.open(ROOT/'assets/hd/marley.png') as poster:
        grid = [(x, y) for y in range(1, 116, 3) for x in range(1, 92, 3)]
        expected = colors(poster, [((2*x+1)*poster.width//184, (2*y+1)*poster.height//232)
                                   for x, y in grid])
        assert read([(257*4+x, 91*4+y) for x, y in grid]) == expected, 'Cartel GOV MARL'
        print(f'Cartel de Marley, {len(grid)} muestras', flush=True)

    # Avanzar con clics en la calzada. Esperar al fin del barrido antes
    # de convertir las coordenadas del mundo en coordenadas del ratón.
    last_click, changed, last = 0, monotonic(), 0

    def approach():
        nonlocal last_click, changed, last
        left = camera(33)
        now = monotonic()
        if left is None:
            return
        if left != last:
            changed, last = now, left
        if left >= 456:
            if now - changed > .55:
                return left
        elif now - last_click > 1.6:
            click(310, 138)
            last_click = now
    left = await_value('llegar a la puerta', approach, 38)
    assert 0 <= 716-left < 320
    capture('puerta')
    click(716-left, 106, 'right')
    # La luz de la taberna debe provenir del nuevo marco, incluida la parte
    # superior que queda libre aunque Guybrush esté entrando.
    doors = Image.open(ROOT/'assets/hd/puertas.png').convert('RGB')
    samples = [(x, y) for x in range(8, 106, 6) for y in range(10, 78, 8)]
    opened = colors(doors, [(77+(2*x+1)*287//224, 108+(2*y+1)*533//344)
                            for x, y in samples])

    def door():
        edge = camera(33)
        if edge is None:
            return
        points = [((700-edge)*4+x, 86*4+y) for x, y in samples]
        if sum(a == b for a, b in zip(read(points), opened)) > .4*len(samples):
            return edge
    left = await_value('abrir la puerta 437', door)
    capture('abierta')
    click(716-left, 106)
    room(28, 0)
    assert slot() is None
    first = save(0)
    capture('entrada')
    check_lamp(canvas, reference)
    for active in (False, True):
        page.click('#hd')
        mode(active)
        room(28, 0, active)
        assert slot() == first and len(requests) == 1
        current = save(0)
        check_progress(first, current)
        first = current

    click(310, 131)
    room(28, 320)
    saved = save(320)
    check_progress(first, saved)
    capture('bar')
    start(classic, False)
    room(38, 0, False)
    assert slot() == saved and len(requests) == 1
    page.click('#load')
    room(28, 320, False)
    assert slot() == saved
    capture('restaurado')
    restored = save(320)
    check_progress(saved, restored)
    assert len(requests) == 1 and downloads == [200] and not errors, (requests, downloads, errors)
    print('OK mirador, muelle, bar, cambios de modo y restauración en clásico')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', nargs='?', default='http://127.0.0.1:8138/')
    parser.add_argument('--lampara', type=Path, help='RGB emitido por prueba_detalle con --lampara')
    args = parser.parse_args()
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
        try:
            run(browser, args.url, args.lampara)
        finally:
            browser.close()
