from pathlib import Path
from PIL import Image
from time import monotonic
import io,json
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(bytes.fromhex(c)) for c in json.loads((assets/'palettes/0051.json').read_bytes())]
stunt=json.loads((assets/'animations/0040.json').read_bytes())
cell=stunt['frames'][stunt['actions']['26']['0']['frames'][-1]]
helmet={}
with Image.open(assets/'sprites/0040.png') as sheet:
    for j in range(cell['h']):
        for i in range(cell['w']):
            code=sheet.getpixel((cell['u']+i,cell['v']+j))
            if code:helmet[243-64+cell['x']+i,135+cell['y']+j]=palette[stunt['palette'][code]]
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
approval=json.loads((root/'game/dialogues/circo.json').read_bytes())['valid'][0]
left=283-64-sum(glyphs[ch]['w'] for ch in approval)//2
with Image.open(assets/'fonts/1.png') as atlas:
    for ch in approval:
        g=glyphs[ch]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    helmet[left+g['x']+i,138-50-10+g['y']+j]=palette[10]
        left+=g['w']

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+6
        while monotonic()<until:
            page.click('#save')
            record=page.evaluate("localStorage.getItem('isla.coast.save')")
            if record and record.split()[2]==str(room):return record
            page.wait_for_timeout(150)
        raise AssertionError((room,record,errors))
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(2400)
        save(room)
    # La ruta completa para obtener la cacerola se prueba sin inyección en pueblo.cpp.
    pan=200  # Kitchen::Pan, antes de los sufijos opcionales de la partida 23.
    assert state[:2]==['ISLA','23']
    state[pan]='1'
    state[27]='1'  # Circo descubierto en el mapa.
    load(52,215,118)
    # La primera orden de entrar se detiene en la curva y se cancela.
    click(93,60)
    page.wait_for_timeout(650)
    stopped=save(52).split()
    assert 200<int(stopped[3])<215,stopped
    def press(key,delay=240):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    click(93,60)
    page.wait_for_timeout(3300)
    press('Escape',2700)
    snap('circus-intro')
    press('1')
    press('Escape',900)
    press('Escape')
    snap('circus-deal')
    press('2')
    press('Escape')
    press('1')
    press('Escape')
    press('2')
    press('Escape')
    snap('circus-give')
    press('u')
    click(175,175)
    until=monotonic()+7
    while monotonic()<until:
        capture=canvas.screenshot()
        with Image.open(io.BytesIO(capture)) as raw:
            frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
        if all(frame.getpixel(p)==rgb for p,rgb in helmet.items()):break
        page.wait_for_timeout(80)
    else:
        snap('circus-pan-error')
        raise AssertionError(('No se vio la cacerola y la aprobación de Alfredo',errors))
    (root/'build/circus-pan.png').write_bytes(capture)
    print(approval,flush=True)
    for i in range(32):
        press('Escape',450)
        if i in (9,17,26):snap('circus-act'+str(i))
    snap('circus-reply')
    press('1')
    for i in range(5):press('Escape',380)
    snap('circus-done')
    data=save(52).split()
    assert data[9]=='478' and data[pan]=='3',data
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(2200)
    assert save(52).split()==data
    state=data.copy()
    load(35,413,131)
    press('t')
    click(164,93)
    page.wait_for_timeout(2300)
    press('Escape')
    snap('seller-first')
    press('4');press('Escape')
    snap('seller-offer')
    press('2');press('Escape')
    assert save(35).split()[9]=='378'
    click(270,155)
    press('Escape')
    snap('treasure-map')
    click(150,90)
    page.wait_for_timeout(900)
    assert save(35).split()[9]=='378'
    assert not errors,errors
    browser.close()
