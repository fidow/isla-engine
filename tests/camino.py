from color_vga import vga_bytes
from pathlib import Path
from PIL import Image
import io
import json
from playwright.sync_api import sync_playwright
from tipografia import speech_pixels
root=Path(__file__).resolve().parents[1]
assets=root/'assets'
ink=tuple(vga_bytes(json.loads((assets/'palettes/0085.json').read_bytes())[15]))

def caption(x,y):
    # SC 24 empieza en la Y elegida y limita el centro a 40–280.
    return speech_pixels('Guybrush',max(40,min(280,x)),y)

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    # Pausar el reloj solo para comparar la misma instantánea antes y después de F4.
    page.add_init_script("""
        const realNow = performance.now.bind(performance);
        const origin = Date.now() - realNow();
        let frozen = null, paused = 0;
        performance.now = () => (frozen ?? realNow()) - paused;
        Date.now = () => Math.floor(origin + performance.now());
        window.holdMap = () => { frozen = realNow(); };
        window.resumeMap = () => { paused += realNow() - frozen; frozen = null; };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        assert not errors,errors
        return record
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    def frame():
        return Image.open(io.BytesIO(canvas.screenshot())).convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def check_greeting(image):
        # SC 111 y SC 110 solicitan 123. putActor proyecta a 121 en la
        # sala 49, de modo que el saludo del viajero se dibuja en (184,41).
        phrases=json.loads((root/'game/dialogues/esgrima.json').read_bytes())
        rivals=json.loads((root/'game/rivales.json').read_bytes())
        palette=json.loads((assets/'palettes/0049.json').read_bytes())
        colors={tuple(vga_bytes(palette[p['ink']])) for p in rivals.values()}
        for name in ('gutter','risk','leaveRoad','important'):
            points=speech_pixels(phrases[name][0],184,41)
            pixels={image.getpixel(p) for p in points}
            if len(pixels)==1 and pixels<=colors:return
        raise AssertionError(('saludo de la sala 49',errors))
    def check_name(visible):
        # El cursor no apunta al protagonista ni a un destino. Solo puede aparecer
        # el rótulo automático de la sala 85 en la posición anterior al encuentro.
        canvas.hover(position={'x':4,'y':4})
        page.wait_for_timeout(100)
        points=caption(72,86)
        # SC 24 protege el rótulo incluso si un viajero cruza por debajo.
        # Esperar el primer cuadro de la etiqueta, que aparece tras dos ciclos.
        for _ in range(6):
            im=frame()
            matches=sum(im.getpixel(p)==ink for p in points)
            if visible and matches==len(points):return
            if not visible and matches<len(points)//2:return
            page.wait_for_timeout(50)
        raise AssertionError((visible,matches,len(points),errors))
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(400)
        save(room)
    # LS 200. Un viajero que se aproxima a la bifurcación, antes de la clase.
    initial=state.copy()
    state[9]='0'
    state[-102]='1'
    state[-49]+='/R:4:0:-1:0:1:0:0:3:49:86:1:0:1:72:86'
    load(85,72,86)
    # LS 202 avanza un píxel cada tres pasos.
    page.wait_for_timeout(2050)
    page.keyboard.press('Escape')
    page.wait_for_timeout(150)
    page.keyboard.press('2')
    page.wait_for_timeout(150)
    for i in range(3):
        click(130,53)
        # Tras la voz del jugador, SC 14 conserva dos cesiones.
        page.wait_for_timeout(320 if i==0 else 120)
    snap('road-mints')
    click(130,53)
    page.wait_for_timeout(150)
    loan=save(85).split()
    assert loan[9]=='2' and '/R:4:1:' in loan[-49],loan
    check_name(True)
    page.wait_for_timeout(2300)
    check_name(False)
    state=initial
    # Partida en la bifurcación, recién terminada la clase.
    state[9]='173'
    state[-44:-42]=['1','1']
    state[-10]='3'
    state[-6]='1'
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-65:-63]=['130','130']
    load(85,72,86)
    snap('road-map')
    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(240)
    # La zona inferior del mapa se vuelve negra al cambiar a la sala 49.
    for i in range(90):
        page.wait_for_timeout(350)
        image=frame()
        if image.crop((4,148,308,186)).getbbox() is None:break
    else:raise AssertionError(('sin encuentro',errors))
    check_greeting(image)
    snap('road-hello')
    press('Escape')
    snap('road-talk')
    press('2')
    press('Escape')
    snap('road-attack')
    press('3')
    snap('road-say')
    # Dejar pasar las dos réplicas y los cinco intercambios sin saltar el punto.
    poses=set()
    for i in range(52):
        page.wait_for_timeout(225)
        image=frame()
        poses.add(image.crop((85,74,225,129)).tobytes())
        if i==28:snap('road-animation')
    assert len(poses)>=8,len(poses)
    press('Escape')
    press('Escape')
    snap('road-reply')
    for _ in range(3):press('8')
    snap('road-end')
    press('6')
    press('Escape')
    check_name(True)
    page.evaluate('holdMap()')
    snap('road-return')
    result=save(85).split()
    # El ataque sorteado puede pertenecer al repertorio inicial. El saludo
    # y el tiempo del menú ya consumen el mismo generador que los insultos.
    assert int(result[-65])&130==130 and int(result[-65]).bit_count() in (2,3) and result[-64]=='130',result
    assert result[3:5]==state[3:5] and result[-61].startswith('1~:2:') and '/R:4:1:' in result[-49],result
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.evaluate('holdMap()')
    page.click('#load')
    page.wait_for_timeout(300)
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    assert save(85).split()==result
    page.evaluate('resumeMap()')
    page.wait_for_timeout(240)
    assert save(85).split()[-49]!=result[-49]
    browser.close()
    print('OK préstamo de mentas, duelo, rótulo temporal de Guybrush y reanudación del mapa')
