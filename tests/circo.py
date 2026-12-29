from color_vga import vga_bytes
from pathlib import Path
from PIL import Image
from time import monotonic
import io,json
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern
from reloj_vga import comprobar_recarga, instalar_reloj
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0051.json').read_bytes())]
stunt=json.loads((assets/'animations/0040.json').read_bytes())
def sprite(action,x,y):
    cell=stunt['frames'][stunt['actions'][str(action)]['0']['frames'][-1]]
    pixels={}
    with Image.open(assets/'sprites/0040.png') as sheet:
        for j in range(cell['h']):
            for i in range(cell['w']):
                code=sheet.getpixel((cell['u']+i,cell['v']+j))
                if code:pixels[x+cell['x']+i,y+cell['y']+j]=palette[stunt['palette'][code]]
    assert pixels
    return pixels
helmet=sprite(26,243-64,135)
landed=sprite(46,170-112,105)
glyphs=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']
lines=json.loads((root/'game/dialogues/circo.json').read_bytes())
approval=lines['valid'][0]
attention=[lines[f'attention{i}'][0] for i in range(1,6)]
def width(text):
    return sum(glyphs[ch]['w'] for ch in text)
def ink(text,left,top,font=1):
    letters=glyphs if font==1 else json.loads((assets/f'fonts/{font}.json').read_bytes())['glyphs']
    with Image.open(assets/f'fonts/{font}.png') as atlas:
        for ch in text:
            g=letters[ch]
            for j in range(g['h']):
                for i in range(g['w']):
                    if atlas.getpixel((g['u']+i,g['v']+j)):
                        yield left+g['x']+i,top+g['y']+j
            left+=g['w']
def speech(text,x,y,color):
    pattern=speech_pattern(text,max(80,min(x-64,240)),max(1,y-80))
    return {p:palette[color if value==1 else 0] for p,value in pattern.items()}
helmet.update(speech(approval,283,138,10))
rows=[set(ink(text,0,145+8*i)) for i,text in enumerate(attention)]

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':1000,'height':800})
    instalar_reloj(page)
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def point(x,y):
        box=canvas.bounding_box()
        return {'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200}
    def click(x,y):
        canvas.click(position=point(x,y))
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
    def visible(name,expected,timeout=4):
        until=monotonic()+timeout
        while monotonic()<until:
            capture=canvas.screenshot()
            with Image.open(io.BytesIO(capture)) as raw:
                frame=raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
            if all(frame.getpixel(p)==rgb for p,rgb in expected.items()):
                (root/f'build/{name}.png').write_bytes(capture)
                return
            page.wait_for_timeout(60)
        snap(name+'-error')
        raise AssertionError((name,errors))
    def highlight(x,y,selected=None):
        canvas.hover(position=point(x,y))
        expected={p:palette[14 if i==selected else 2] for i,row in enumerate(rows) for p in row}
        visible(f'circus-interrupt-{x}-{y}',expected)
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
    coins=2
    state[9]=str(coins)
    state[pan]='1'
    state[27]='1'  # Circo descubierto en el mapa.
    load(52,215,118)
    # La primera orden de entrar se detiene en la curva y se cancela.
    click(93,60)
    page.wait_for_timeout(650)
    stopped=save(52).split()
    assert stopped[3:5]==['210','117'] and int(stopped[9])==coins,stopped
    def press(key,delay=240):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    click(93,60)
    page.wait_for_timeout(6800)
    press('Escape',2700)
    # LS 209. La zona activa empieza en x=0 y termina con el texto de cada fila.
    highlight(0,144)
    snap('circus-intro')
    for i,text in enumerate(attention):
        y=145+i*8
        highlight(0,y,i)
        highlight(width(text)-1,y+7,i)
        highlight(width(text),y+7)
    highlight(0,185)
    click(width(attention[0]),145)
    highlight(0,145,0)
    click(0,145)
    visible('circus-attention',speech(attention[0],243,135,15))
    press('Escape')
    visible('circus-approach',speech(lines['pitch1'][0],212,138,13))
    press('Escape')
    snap('circus-deal')
    press('2')
    press('Escape')
    press('1')
    press('Escape')
    first,second=lines['haveHelmet'][0].split('\n')
    assert (width(first),width(second))==(251,101)
    option=set(ink(first,0,153))|set(ink(second,0,161))
    for x,y,active in [(251,153,False),(250,153,True),(250,168,True),(251,168,False),(0,169,False)]:
        canvas.hover(position=point(x,y))
        visible(f'circus-helmet-{x}-{y}',dict.fromkeys(option,palette[14 if active else 2]))
    click(251,168)
    visible('circus-helmet-outside',dict.fromkeys(option,palette[2]))
    click(250,168)
    # El salto de la opción no se conserva en la frase de Guybrush.
    visible('circus-helmet-voice',speech(first+second.lstrip(),243,135,15))
    press('Escape')
    press('q')  # Mostrar las filas VGA en esta partida de pruebas sin @MELEELIST.
    snap('circus-give')
    # LS 200. La misma negativa debe salir de la boca del destinatario.
    for brother,x,color,edge in [('alfredo',212,13,(200,93)),('bill',283,10,(295,138))]:
        press('g')
        click(180,155)
        click(edge[0]-64,edge[1])
        visible('circus-coins-'+brother,speech(lines['invalid'][0],x,138,color))
        press('Escape')
    press('g')
    click(180,164)
    click(148,105)
    visible('circus-pan',helmet,7)
    print(approval,flush=True)
    for i in range(32):
        press('Escape',450)
        if i in (9,17,26):snap('circus-act'+str(i))
    visible('circus-reply',landed)
    # LS 207, 0F6E–102B usa la fuente 3 invertida solo para estas opciones.
    canvas.hover(position=point(290,130))
    dizzy={p:palette[2] for i,key in enumerate(('dazed1','dazed2'))
           for p in ink(lines[key][0],0,145+8*i,3)}
    visible('circus-dizzy',dizzy)
    press('1')
    reply=speech_pattern(lines['answer1'][0],80,35)
    visible('circus-bobbin',{p:palette[15 if value==1 else 0] for p,value in reply.items()})
    for i in range(5):press('Escape',380)
    snap('circus-done')
    data=save(52).split()
    assert int(data[9])==coins+478 and data[pan]=='3',data
    comprobar_recarga(page,data)
    # Desde la misma captura los 66 pasos deben producir exactamente el
    # mismo avance de ambos banderines, la fase y los dos registros de SC 156.
    def replay_flags():
        page.evaluate("holdClock()")
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(data)+'\n')
        page.click('#load')
        page.evaluate('gameCycles(22)')
        advanced=save(52).split()
        page.evaluate("releaseClock()")
        return advanced
    def without_flags(record):
        i=record.index('@FLAGS')
        phase1,wait1,phase2,wait2,a,b=map(int,record[i+1:i+7])
        assert phase1 in range(4) and phase2 in range(4)
        assert 1<=wait1<=12 and 1<=wait2<=12 and 0<a<2**32 and 0<b<2**32
        return record[:i]+record[i+7:]
    after=replay_flags()
    assert after==replay_flags() and after[150]!=data[150],(data[150],after[150])
    state=without_flags(data)
    baseline=without_flags(after)
    assert baseline[:150]+baseline[151:]==state[:150]+state[151:] and after!=data
    load(35,413,131)
    press('t')
    click(164,93)
    page.wait_for_timeout(2300)
    press('Escape')
    snap('seller-first')
    press('4');press('Escape')
    snap('seller-offer')
    press('2');press('Escape')
    assert int(save(35).split()[9])==coins+478-100
    press('l')
    click(182,164)
    # El despliegue del mapa y el giro previo ocupan 60 o 63 pasos.
    page.wait_for_timeout(2250)
    press('Escape')
    snap('treasure-map')
    click(150,90)
    page.wait_for_timeout(900)
    assert int(save(35).split()[9])==coins+478-100
    assert not errors,errors
    browser.close()
