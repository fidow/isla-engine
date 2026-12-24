"""Sala 82, SC 90 y LS 202. Comprueba el anuncio del vendedor tras pulsar Escape."""
import io
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0082.json').read_bytes())]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
with Image.open(assets/'fonts/1.png') as font:
    # SC 22 centra el verbo 62 en (160,160). Comparar las letras, no solo el color.
    label='<PUBLICIDAD>'
    x=160-sum(glyphs[ch]['w'] for ch in label)//2
    expected=set()
    for ch in label:
        g=glyphs[ch]
        for dy in range(g['h']):
            for dx in range(g['w']):
                if font.getpixel((g['u']+dx,g['v']+dy)):
                    expected.add((x+g['x']+dx,160+g['y']+dy))
        x+=g['w']
assert expected

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':800,'height':700})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def frame():
        return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def sign(image):
        panel=image.crop((0,144,320,200))
        green={(i%320,144+i//320) for i,color in enumerate(panel.getdata()) if color==palette[10]}
        assert not green or green==expected,('Texto o posición incorrectos',len(green),len(expected))
        return bool(green)
    def menu(image):
        return list(image.crop((0,144,320,200)).getdata()).count(palette[11])>300

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    page.wait_for_timeout(600)
    page.click('#save')
    state=page.evaluate("localStorage.getItem('isla.coast.save')").split()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['28','68','125']
    state[7]='1'
    page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(1700)
    page.keyboard.press('t')
    click(263,101)
    page.wait_for_timeout(2700)
    until=monotonic()+8
    while monotonic()<until:
        initial=frame()
        if menu(initial):break
        page.wait_for_timeout(110)
    else:raise AssertionError(('Sin menú del vendedor',errors))
    assert not sign(initial)
    page.keyboard.press('3')
    page.wait_for_timeout(220)
    click(80,90)
    # La primera réplica aún no anuncia el producto. El salto inicia la oferta adicional.
    page.wait_for_timeout(750)
    opening=frame()
    assert not menu(opening) and not sign(opening)
    page.keyboard.press('Escape')
    cycle=[]
    until=monotonic()+5
    while monotonic()<until:
        image=frame()
        assert not menu(image),'Escape cerró la oferta antes de tiempo'
        visible=sign(image)
        if visible or cycle:
            if not cycle or visible!=cycle[-1]:
                cycle.append(visible)
                image.save(root/'build'/f'publicidad-{len(cycle)}.png')
        if len(cycle)==3:break
        page.wait_for_timeout(75)
    assert cycle==[True,False,True],(cycle,errors)
    # Terminar la oferta por clics y comprobar que el nuevo menú ya no parpadea.
    for _ in range(8):
        final=frame()
        if menu(final):break
        click(80,90)
        page.wait_for_timeout(140)
    assert menu(final) and not sign(final)
    assert final.crop((0,144,320,200)).tobytes()!=initial.crop((0,144,320,200)).tobytes()
    final.save(root/'build'/'publicidad-menu.png')
    for _ in range(8):
        page.wait_for_timeout(100)
        image=frame()
        assert menu(image) and not sign(image)

    # SC 90 marca 504 al ofrecer la réplica 123. Al elegir 120 o 121
    # desaparecen la opción elegida y la réplica, aunque no se pulsara.
    page.keyboard.press('1')
    page.wait_for_timeout(250)
    for _ in range(8):
        result=frame()
        if menu(result):break
        click(80,90)
        page.wait_for_timeout(190)
    assert menu(result) and not sign(result)
    assert palette[11] not in result.crop((0,144,320,181)).getdata()
    # La numeración cambia. Compara los dos textos después de su cifra.
    for source,dest in ((172,181),(190,190)):
        assert final.crop((8,source,320,source+9)).tobytes()==result.crop((8,dest,320,dest+9)).tobytes()

    # F8 permite comprobar el remapeo de EN 82 sin tocar la partida.
    def key(name):
        page.keyboard.press(name)
        page.wait_for_timeout(200)
    def toggle():
        for name in ('F8','i','7','F8'):key(name)
    key('F8')
    key('3')
    toggle()
    key('t')
    click(263,101)
    until=monotonic()+9
    while monotonic()<until:
        if menu(frame()):break
        page.wait_for_timeout(100)
    else:raise AssertionError('No apareció el vendedor en F8')
    page.wait_for_timeout(600)
    recolored=frame()
    with Image.open(assets/'backgrounds/0082.png') as bg:
        mapping={1:3,6:5,8:2,9:4,7:3}
        for y in range(24,144):
            for x in range(320):
                index=bg.getpixel((x,y))
                assert recolored.getpixel((x,y))==palette[mapping.get(index,index)],(x,y,index)
    # LS 201 alterna dos objetos que contienen los mismos píxeles negros.
    box=(200,120,248,144)
    assert recolored.crop(box).getbbox()
    toggle()
    for _ in range(5):
        assert not frame().crop(box).getbbox()
        page.wait_for_timeout(110)
    toggle()
    assert frame().crop(box).tobytes()==recolored.crop(box).tobytes()
    key('F9')
    assert frame().crop(box).tobytes()==final.crop(box).tobytes()
    assert not errors,errors
    browser.close()
    print('OK vendedor, salto, parpadeo de <PUBLICIDAD> y regreso al menú')
