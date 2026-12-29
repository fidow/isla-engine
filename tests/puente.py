from color_vga import vga_bytes
from pathlib import Path
from io import BytesIO
import json
from PIL import Image
from time import monotonic
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
glyphs=json.loads((assets/'fonts/4.json').read_bytes())['glyphs']
palette=json.loads((assets/'palettes/0060.json').read_bytes())
lines=json.loads((root/'game/dialogues/gimnasio.json').read_bytes())

def title_card(key):
    image=Image.new('RGB',(320,144),'black')
    ink={1:tuple(vga_bytes(palette[15])),2:(0,0,0)}
    x=10
    with Image.open(assets/'fonts/4.png') as sheet:
        for letter in lines[key][0]:
            cell=glyphs[letter]
            for j in range(cell['h']):
                for i in range(cell['w']):
                    pixel=sheet.getpixel((cell['u']+i,cell['v']+j))
                    if pixel:
                        image.putpixel((x+cell['x']+i,10+cell['y']+j),ink[pixel])
            x+=cell['w']
    return image.tobytes()

cards=[title_card(key) for key in ('hours','later')]

letters=json.loads((assets/'fonts/1.json').read_bytes())['glyphs']

letters.setdefault('™',letters[chr(15)])

def text_pixels(text,x,y):
    points=set()
    with Image.open(assets/'fonts/1.png') as sheet:
        for ch in text:
            cell=letters[ch]
            for j in range(cell['h']):
                for i in range(cell['w']):
                    if sheet.getpixel((cell['u']+i,cell['v']+j)):
                        points.add((x+cell['x']+i,y+cell['y']+j))
            x+=cell['w']
    return points

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.add_init_script("""
        // Comprobar la recarga antes de que SC 156 avance el azar del mapa.
        const realNow = performance.now.bind(performance);
        const origin = Date.now() - realNow();
        let frozen = null;
        performance.now = () => frozen ?? realNow();
        Date.now = () => Math.floor(origin + performance.now());
        window.holdGym = () => { frozen = realNow(); };
        const attach = AudioNode.prototype.connect;
        AudioNode.prototype.connect = function(target,...args) {
            if (target === this.context.destination && !window.lessonAudio) {
                window.lessonAudio = this.context.createAnalyser();
                attach.call(this,window.lessonAudio);
            }
            return attach.call(this,target,...args);
        };
        window.peak = () => {
            if (!window.lessonAudio) return -1;
            const a = new Float32Array(window.lessonAudio.fftSize);
            window.lessonAudio.getFloatTimeDomainData(a);
            return Math.max(...a.map(Math.abs));
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        print(record)
        return record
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
    # La ruta completa hasta el puente se prueba en pueblo.cpp.
    state[9]='203'
    state[-44:-42]=['1','1']
    state[-10]='1'
    state[-6]='1'
    load(85,77,119)
    def press(key,delay=330):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    def wait(room,condition=lambda data:True,timeout=15):
        # Los diálogos y las caminatas bloquean el guardado. No aceptar una
        # partida antigua de la sala 85 como prueba de que el puente ya se cruzó.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        deadline=monotonic()+timeout
        while monotonic()<deadline:
            page.wait_for_timeout(300)
            page.click('#save')
            data=page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
            if data and data[2]==str(room) and condition(data):
                print(room,data[3:5],data[9],flush=True)
                return data
        raise AssertionError((room,data,errors))

    def capture():
        with Image.open(BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)

    def fish(room,held):
        colors=json.loads((assets/f'palettes/{room:04}.json').read_bytes())
        cyan=tuple(vga_bytes(colors[11]))
        image=capture()
        # Comprobar el saldo evita aceptar como inventario vacío un panel oculto.
        assert all(image.getpixel(p)==cyan for p in text_pixels('203 doblones',157,153)),room
        row={(x,y) for x in range(157,255) for y in range(180,189) if image.getpixel((x,y))==cyan}
        assert row==(text_pixels('pescado',157,180) if held else set()),(room,held,len(row))

    def troll_warning(record):
        text=json.loads((root/'game/dialogues/puente.json').read_bytes())['none'][0]
        # EN 57 fija Pos(160,40) para los diálogos de toda la sala.
        points=speech_pixels(text,160,40)
        green=tuple(vga_bytes(json.loads((assets/'palettes/0057.json').read_bytes())[2]))
        def matches():
            image=capture()
            return sum(image.getpixel(p)==green for p in points)

        assert record.count('@TROLL')==1,record
        i=record.index('@TROLL')+1
        delay,active=map(int,record[i:i+2])
        assert 1<=delay<=213 and 0<=active<=102,(delay,active)
        # Acortar la espera del primer aviso sin iniciar una conversación.
        record[i:i+2]=['24','0']
        page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(record)+'\n')
        page.click('#load')
        assert matches()<len(points)//2,'Aviso antes de cumplirse la espera'
        for visible in (True,False):
            deadline=monotonic()+4
            while monotonic()<deadline:
                count=matches()
                if visible and count==len(points):break
                if not visible and count<len(points)//2:break
                page.wait_for_timeout(50)
            else:raise AssertionError((text,visible,count,len(points),errors))
        print('OK aviso automático del duende, aparición y retirada',flush=True)

    click(271,104)
    bridge=wait(57)
    troll_warning(bridge)
    fish(57,True)
    snap('bridge-entrance')
    press('t');click(135,99)
    page.wait_for_timeout(1450)
    press('Escape')
    snap('bridge-talk')
    price=json.loads((root/'game/dialogues/puente.json').read_bytes())['price'][0]
    width=sum(letters[c]['w'] for c in price)
    def row(y):
        frame=capture()
        return {(x,k) for k in range(y,y+8) for x in range(320) if frame.getpixel((x,k))!=(0,0,0)}
    assert row(161)==text_pixels(price,0,161)
    click(width,161)
    assert row(161)==text_pixels(price,0,161)
    click(width-1,168)
    page.wait_for_timeout(330)
    press('Escape')
    snap('bridge-cost')
    press('Escape')
    press('g');click(170,181);click(135,99)
    page.wait_for_timeout(1650)
    snap('bridge-fish')
    # LS 205 añade 225 pasos y LS 204 otros 60 al final, además de las frases y el paseo.
    result=wait(85,lambda data:data[3:5]==['171','135'],timeout=35)
    assert result[-60]=='1' and result[-10]=='3' and result[9]=='203',result
    click(271,104)
    wait(43)
    fish(43,False)
    snap('gym-entrance')
    press('o');click(135,73)
    page.wait_for_timeout(2800)
    snap('gym-door')
    press('Escape')
    for i in range(6):
        snap('gym-choice'+str(i))
        if i==0:assert row(145)==text_pixels(lines['best'][0],0,145)
        if i in (1,2,3):
            frame=capture()
            keys=['yes','right','voice'] if i==1 else ['insist','right']
            expected=set().union(*(text_pixels(lines[key][0],0,145+8*j) for j,key in enumerate(keys)))
            actual={(x,y) for y in range(144,200) for x in range(320) if frame.getpixel((x,y))!=(0,0,0)}
            assert actual==expected,(i,len(actual),len(expected),sorted(actual^expected)[:8])
        if i==2:click(4,148)
        else:press('1')
        press('Escape')
    snap('gym-lesson')
    # Dejar que SC 57 complete la clase y comprobar ambos carteles de tiempo.
    titles=0
    black=False
    frames=set()
    peaks=[]
    until=monotonic()+175
    while monotonic()<until:
        page.wait_for_timeout(240)
        snap('gym-current')
        with Image.open(root/'build/gym-current.png') as image:
            frame=image.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        scene=frame.crop((0,0,320,144))
        # SC 57 deja un ciclo completamente negro antes de cada cartela.
        if scene.getbbox() is None:
            continue
        title=scene.crop((0,35,320,144)).getbbox() is None
        if title and not black:
            titles+=1
            frame.save(root/'build'/f'gym-title{titles}.png')
            assert titles<=len(cards) and scene.tobytes()==cards[titles-1],(titles,errors)
        if not title and black and titles==2:
            break
        if not title and titles==1:
            frames.add(frame.crop((110,75,225,129)).tobytes())
            peaks.append(page.evaluate('window.peak()'))
            frame.save(root/'build'/f'gym-machine{len(frames)}.png')
        black=title
    assert titles==2 and len(frames)>=2 and max(peaks)>0.001,(titles,len(frames),peaks,errors)
    # El override 1016 salta ambas preguntas. La ruta nativa también las contesta.
    press('Escape')
    page.wait_for_timeout(850)
    snap('gym-finished')
    press('Escape')
    result=wait(43,lambda data:data[-50]=='1')
    assert result[3:6]==['136','89','2'],result
    assert result[1]=='23' and result[-65:-61]==['130','130','0','0'],result
    registers,sep,phase=result[-61].partition('/')
    assert sep and phase in ('0','1','2'),result[-61]
    defeats,practice,first,second=map(int,registers.split(':'))
    assert (defeats,practice)==(0,3) and all(0<n<=0xffffffff and n!=0x80000000 for n in (first,second))
    assert result[9]=='173' and not errors,(result,errors)
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.evaluate("holdGym()")
    page.click('#load')
    page.wait_for_timeout(300)
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    assert save(43).split()==result
    # ISLA 8 guardaba la clase pero no las frases. La migración reconstruye las dos parejas.
    state=result.copy()
    state[1]='8'
    del state[-173:-78]
    del state[-65:-60]
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.evaluate("holdGym()")
    load(43,int(result[3]),int(result[4]))
    # ISLA 8 tampoco conservaba los registros de azar de los duelos.
    migrated=result.copy()
    migrated[-61]='0'
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    loaded=save(43).split()
    assert loaded==migrated,[(i,a,b) for i,(a,b) in enumerate(zip(loaded,migrated)) if a!=b]
    print('OK gimnasio, dos cartelas, sonido, guardado actual y migración de ISLA 8',flush=True)
    browser.close()
