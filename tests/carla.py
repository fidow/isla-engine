from pathlib import Path
from PIL import Image
import io
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    # Fijar ambos relojes de SDL. Durante el duelo las teclas llegan sin ciclos
    # adicionales de espera, independientemente de la carga de Chromium.
    page.add_init_script("""
        const realNow = performance.now.bind(performance);
        const origin = Date.now() - realNow();
        let frozen = null, paused = 0;
        Date.now = () => Math.floor(origin + performance.now());
        performance.now = () => (frozen ?? realNow()) - paused;
        window.holdDuel = () => { frozen = realNow(); };
        window.resumeDuel = () => { paused += realNow() - frozen; frozen = null; };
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
        page.wait_for_timeout(750)
        save(room)
    def press(key):
        page.keyboard.press(key)
        page.wait_for_timeout(170)
    def greet():
        click(240,67)
        page.wait_for_timeout(480)
        snap('carla-portrait')
        press('Enter')
        snap('carla-eyes')
        press('Escape')
        snap('carla-menu')
        press('2')
    # La ruta nativa aprende las frases en los caminos. Aquí se fija un repertorio
    # completo para probar el desplazamiento del menú y las cinco respuestas.
    state[9]='173'
    state[-44:-42]=['1','1']
    state[-10]='3'
    state[-6]='1'
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-65:-60]=['65535','65535','0','2','0']
    load(61,370,75)
    snap('carla-outside')
    greet()
    press('Escape')
    blocked=save(61).split()
    assert blocked[-62]=='2' and blocked[-83]=='1' and blocked[-80]=='0',blocked
    state[-62]='3'
    # Dos secuencias de SC 80 intercalando los sorteos de SC 97 y 98.
    # La segunda reanuda tras dos sorteos y comienza con el ataque 33.
    for seed,attacks,final in [
        ('0',[2,13,4,3,8],'0:1:2646784881:3797711706'),
        ('0:3:3728078728:2663895483',[16,11,4,0,3,5],'0:1:3327674210:1041954972'),
    ]:
        state[-61]=seed
        load(61,370,75)
        greet()
        page.evaluate("holdDuel()")
        press('Escape')
        snap('carla-first')
        offset=0
        for i,attack in enumerate(attacks):
            snap('carla-attack'+str(i))
            press('Escape')
            snap('carla-options'+str(i))
            # El 33 no tiene respuesta ganadora. Fallar ese punto y ganar los otros cinco.
            reply=0 if attack==16 else attack
            while offset>reply:
                press('7')
                offset-=1
            while offset+6<=reply:
                press('8')
                offset+=1
            press(str(reply-offset+1))
            press('Escape')
        page.evaluate('resumeDuel()')
        snap('carla-win')
        press('Escape')
        snap('carla-reward')
        press('Escape')
        press('Escape')
        snap('carla-shirt')
        saved=save(61).split()
        # La camiseta se añade al final del inventario de Mêlée.
        result=saved[:len(state)]
        assert saved[len(state):]==['@MELEEORDER','1','721'],saved[len(state):]
        assert result[-61]==final,result[-61]
        assert int(result[-63])==sum(1<<n for n in attacks),result[-63]
        assert result[-62]=='4' and result[-15]=='2' and result[-80]=='1',(result,errors)
    page.reload()
    page.wait_for_function("!document.querySelector('#load').disabled")
    page.click('#load')
    page.wait_for_timeout(550)
    assert save(61).split()==saved and not errors
    click(180,191)
    page.wait_for_timeout(300)
    snap('carla-read')
    browser.close()
