"""LS 209 y 208. Espera real de los paseantes y recogida del ídolo durante la charla."""
from color_vga import vga_bytes
from reloj_vga import instalar_reloj, comprobar_recarga
from io import BytesIO
from pathlib import Path
from time import monotonic
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]

assets=root/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0042.json').read_bytes())]

# Comparar sólo los píxeles que cambian al retirar el ídolo.
with Image.open(assets/'backgrounds/0042.png') as bg, Image.open(assets/'objects/0042-0586.png') as cover:
    idol={}
    for y in range(cover.height):
        for x in range(cover.width):
            p=(120+x,112+y)
            before,after=palette[bg.getpixel(p)],palette[cover.getpixel((x,y))]
            if before!=after:idol[p]=(before,after)

def matches(frame,stage):
    return sum(frame.getpixel(p)==colors[stage] for p,colors in idol.items())

def voices(frame):
    top=frame.crop((0,0,320,40))
    counts={rgb:n for n,rgb in top.getcolors(320*40)}
    return tuple(counts.get(palette[i],0) for i in (13,11))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    instalar_reloj(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def room(number):
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(250)
            saved=save()
            if saved[2]==str(number):return saved
        raise AssertionError((number,saved[:6],errors))
    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(350)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Vestíbulo con el ídolo, después de la conversación con la gobernadora.
    state[2:5]=['53','114','108']
    state[7]=state[119]=state[121]='1'
    state[108]='2'
    state[109:119]='1111010101'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    room(53)
    press('o')
    click(87,66)
    page.wait_for_timeout(5400)
    press('1')
    for _ in range(3):press('Escape')
    page.wait_for_timeout(600)


    def capture():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    start=monotonic()
    initial=capture()
    baseline=voices(initial)
    assert matches(initial,0)>.65*len(idol),matches(initial,0)
    # LS 209 espera 90 segundos antes de hacer entrar a ambos actores.
    page.wait_for_timeout(85000)
    early=voices(capture())
    assert all(n<=base+60 for n,base in zip(early,baseline)),(early,baseline)
    for index,color in enumerate((13,11)):
        while monotonic()-start<110:
            frame=capture()
            counts=voices(frame)
            if counts[index]>baseline[index]+120:break
            page.wait_for_timeout(150)
        else:
            raise AssertionError((color,counts,baseline,errors))
        frame.save(root/'build'/f'paseantes-{color}.png')
        print('Color',color,'segundos',round(monotonic()-start,2),'píxeles',counts,flush=True)

    # Los pies de ambos figurantes quedan por debajo de los subtítulos.
    for center in (170,190):
        changed=sum(frame.getpixel((x,y))!=initial.getpixel((x,y))
                    for x in range(center-9,center+10) for y in range(22,26))
        assert changed>=6,(center,changed)

    # La segunda réplica se recupera con su reloj, la fauna y las dos
    # palabras de azar, aunque antes de cargar se haya movido a Guybrush.
    page.evaluate('holdClock()')
    page.evaluate('gameCycles(0)')
    kept=save()
    assert '@WATER' in kept and kept[kept.index('@WATER')+1]=='0',kept
    click(175,128)
    page.evaluate('gameCycles(12)')
    comprobar_recarga(page,kept)
    assert voices(capture())[1]>baseline[1]+120
    # La réplica no debe consumir la orden ni inmovilizar al protagonista.
    page.keyboard.press('p')
    assert voices(capture())[1]>baseline[1]+120
    click(126,120)
    page.mouse.move(2,2)
    until=monotonic()+4
    best=0
    while monotonic()<until:
        frame=capture()
        best=max(best,matches(frame,1))
        if best>.9*len(idol):break
        page.wait_for_timeout(100)
    assert best>.9*len(idol),(best,len(idol),errors)
    assert not errors,errors
    print('Ídolo retirado',best,'de',len(idol))
    browser.close()
