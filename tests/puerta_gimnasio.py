"""OC 592 y SC 57. Llamar, apartarse, recibir un rechazo y volver a llamar."""
from color_vga import vga_bytes
import io
import json
from pathlib import Path
from time import monotonic

from PIL import Image, ImageChops
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern

root = Path(__file__).resolve().parents[1]
lines = json.loads((root / 'game/dialogues/gimnasio.json').read_bytes())
palette = [tuple(vga_bytes(c)) for c in json.loads((root / 'assets/palettes/0043.json').read_bytes())]


def speech(frame, line, x, y, ink):
    pattern = speech_pattern(line, x, y)
    assert all(frame.getpixel(p) == palette[ink if v == 1 else 0] for p, v in pattern.items()), line


with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 800, 'height': 700})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas = page.locator('canvas')
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")

    def key(name, delay=160):
        page.keyboard.press(name)
        page.wait_for_timeout(delay)

    def click(x=70, y=90, delay=150):
        box = canvas.bounding_box()
        canvas.click(position={'x': (x+.5)*box['width']/320, 'y': (y+.5)*box['height']/200})
        page.wait_for_timeout(delay)

    def frame(name=None):
        pixels = canvas.screenshot()
        image = Image.open(io.BytesIO(pixels)).convert('RGB').resize((320, 200), Image.Resampling.NEAREST)
        if name:
            image.save(root / 'build' / f'gym-door-{name}.png')
        return image

    def save():
        # Si una conversación impide guardar, no aceptar una partida anterior.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        record = page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record, errors
        return record.split()

    def reply(name, closed):
        # La tinta 10 corresponde a la voz del instructor, no a la del jugador.
        until = monotonic() + 6
        while monotonic() < until:
            image = frame()
            delta = ImageChops.difference(image, closed)
            green = (85, 255, 85)
            count = lambda im: list(im.crop((30, 0, 320, 50)).getdata()).count(green)
            if count(image) > count(closed) + 35:
                speech(image, lines[name][0], 136, 9, 10)
                image.save(root / 'build' / f'gym-door-{name}.png')
                assert delta.crop((126, 56, 144, 89)).getbbox(), name
                assert delta.crop((107, 67, 123, 92)).getbbox(), name
                return image
            page.wait_for_timeout(60)
        raise AssertionError((name, errors))

    def options(name):
        click()
        panel = frame(name).crop((0, 144, 320, 200))
        ink = list(panel.getdata()).count((0, 170, 0))
        assert ink > 250, (name, ink)
        return ink

    key('v', 600)
    state = save()
    assert state[:3] == ['ISLA', '23', '38']
    state[2:5] = ['43', '136', '89']
    state[7] = '1'
    state[-60] = '1'
    state[-10] = '3'
    state[-6] = '1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)", ' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(1700)
    click(135, 73, 1100)  # Ir a
    closed = frame('walk')
    walked = save()
    assert walked[2] == '43' and walked[-54] == '0', walked
    # El aviso de guardado tapa la zona y=0…11 durante 2,4 segundos.
    page.wait_for_timeout(2450)

    key('o')
    click(135, 73, 350)
    first = frame('knock')
    click()
    second = frame('polite')
    speech(first, lines['knock'][0], 136, 9, 15)
    speech(second, lines['knock'][1], 136, 9, 15)
    assert first.crop((0, 0, 320, 50)).tobytes() != second.crop((0, 0, 320, 50)).tobytes()
    click()
    frame('strikes')
    opened = reply('worm', closed)
    initial = options('request')
    key('2')  # cold, pardon, freezing y las dos páginas de hmm.
    # El objetivo (113,87) está fuera de la zona. La marcha termina en (117,91).
    speech(frame('cold'), lines['cold'][0], 117, 11, 15)
    click(delay=320)
    click()
    click()
    # Tras la réplica de Guybrush, el instructor espera 18 + 33 pasos.
    page.wait_for_timeout(1900)
    click()
    click()
    page.wait_for_timeout(500)
    outside = frame('closed')
    assert outside.crop((126, 56, 144, 89)).tobytes() != opened.crop((126, 56, 144, 89)).tobytes()
    result = save()
    assert result[2:5] == ['43', '117', '91'], result
    assert result[-54:-48] == ['1', '0', '0', '0', '0', '1'], result
    page.wait_for_timeout(2450)

    key('o')
    click(135, 73)
    reply('what', closed)
    assert options('again') < initial  # La opción sobre el frío desaparece.
    page.reload()
    page.wait_for_selector('#save:enabled')
    key('v', 600)
    for k in ('F8', '5', 'F8', 'i', '7', 'F8'):
        key(k, 350)

    def inside(name):
        return frame(name).crop((24, 56, 49, 88)).tobytes()

    shut = inside('inside')
    key('o')
    click(40, 86, 2600)
    ajar = inside('inside-open')
    assert ajar != shut
    page.click('#save')
    key('c')
    click(40, 86, 500)
    assert inside('inside-closed') == shut
    page.click('#load')
    page.wait_for_timeout(500)
    assert inside('inside-restored') == ajar
    click(40, 86, 800)
    assert inside('outside') != ajar
    assert not errors, errors
    browser.close()
    print('OK Ir a, dos llamadas, rechazo y posición al cerrar la puerta del gimnasio')
