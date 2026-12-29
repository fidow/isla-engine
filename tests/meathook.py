from pathlib import Path
import io
import json
from time import monotonic
from PIL import Image
from tipografia import speech_lines,speech_pattern
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
normal=['Abrir','Cerrar','Empujar','Tirar','Ir a','Coger','Hablar a','Dar','Usar','Mirar','Encender','Apagar']
lines=json.loads((root/'game/dialogues/meathook.json').read_bytes())
bird=lines['birdVerbs']
parrot=json.loads((root/'game/dialogues/respuestas.json').read_bytes())['parrot']
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
atlas=Image.open(root/'assets/fonts/1.png')
def ink(label,x,y):
    for char in label:
        g=glyphs[char]
        for j in range(g['h']):
            for i in range(g['w']):
                if atlas.getpixel((g['u']+i,g['v']+j)):
                    yield x+g['x']+i,y+g['y']+j
        x+=g['w']

def verb_pixels(labels):
    assert len(labels)==12,labels
    expected=set()
    for n,label in enumerate(labels):
        expected.update(ink(label,(2,48,100)[n//4],153+9*(n%4)))
    return expected

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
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
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        print(record.split()[:6],flush=True)
        return record
    def snap(name):
        canvas.screenshot(path=root/'build'/f'{name}.png')
    def image():
        with Image.open(io.BytesIO(canvas.screenshot())) as raw:
            return raw.convert('RGB').resize((320,200),Image.Resampling.NEAREST)
    def wait_speech(text,color=(255,85,85)):
        # Los pies determinan el centro y qué espacios pasan a ser saltos.
        # Fijar primero el centro evita aceptar una frase del ancho equivocado.
        patterns={}
        for center in range(80,241):
            span=2*min(center,318-center)
            rows=tuple(speech_lines(text,span))
            if rows not in patterns:
                points=speech_pattern(text,center,0)
                pattern=[(x-center,y,color if value==1 else (0,0,0)) for (x,y),value in points.items()]
                pattern.sort(key=lambda pixel:pixel[2],reverse=True)
                patterns[rows]=([],pattern)
            patterns[rows][0].append(center)
        until=monotonic()+6
        while monotonic()<until:
            shot=image()
            pixels=shot.load()
            if any(all(pixels[x+i,y+j]==rgb for i,j,rgb in pattern)
                   for centers,pattern in patterns.values() for y in range(1,75) for x in centers):
                return
            page.wait_for_timeout(80)
        raise AssertionError((text,errors))
    def check_verbs(labels):
        # SC 22. Incluir tanto el verbo seleccionado como los disponibles.
        frame=image()
        colors={(0,170,0),(85,255,255),(255,255,85)}
        actual={(x,y) for x in range(150) for y in range(153,189)
                if frame.getpixel((x,y)) in colors}
        expected=verb_pixels(labels)
        assert actual==expected,(labels,len(actual-expected),len(expected-actual),errors)
    def shore():
        # Mientras haya diálogo, guardar puede conservar el registro de la casa.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+10
        while monotonic()<until:
            page.wait_for_timeout(250)
            page.click('#save')
            record=page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
            if record and record[2]=='48':
                assert record[82:85]==['1','0','0'],record[82:85]
                check_verbs(normal)
                return record
        raise AssertionError((record,errors))
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    def load(room,x,y):
        state[2:5]=map(str,(room,x,y))
        state[7]='1'
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(150 if room==85 else 2400)
        save(room)
    def press(key,delay=350):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    assert state[1]=='23'
    # Partida preparada con las tres pruebas, con nota.
    state[109:119]='1111010101'
    state[119]=state[121]='1'
    state[108]='2'
    state[167:169]=['1','1']
    state[164:166]=['1','1']
    state[170]='1'
    state[201]='3'
    state[205]='1'
    state[151]='1'
    state[157:162]=['1']*5
    state[146:151]=['65535','65535','0','4','0']
    state[128]=state[131]='1'
    state[196:199]=['2','2','2']
    state[8]='1'
    state[107]='1'
    load(29,122,106)
    snap('fortune-front')
    press('p')
    click(244,111)
    page.wait_for_timeout(3900)
    snap('fortune-chicken')
    press('Escape')
    state=save(29).split()
    assert state[72]=='1'
    click(290,116)
    page.wait_for_timeout(2600)
    press('Escape')
    snap('fortune-menu')
    press('2')
    press('Escape')
    press('2')
    press('Escape')
    press('1')
    page.wait_for_timeout(500)
    snap('fortune-vision')
    press('Escape')
    # 08D4 salta a la primera despedida y espera el regreso al expositor.
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    page.wait_for_function("""()=>{
        Module._save_slot();
        return localStorage.getItem('isla.coast.save')!==null;
    }""",polling=250,timeout=20000)
    state=save(29).split()
    state[81]=state[81].split('/')[0]  # Se abandona la sala y termina LS 202.
    assert state[81]=='1' and state[3:5]==['200','107'],state
    state[74]='0'
    # El temporizador de música solo es válido dentro de la tienda vudú.
    timer=state.index('@VOODOO')
    del state[timer:timer+2]
    assert state[-3:]==['@MELEEORDER','1','391']
    load(48,264,129)
    click(17,192)
    click(234,28)
    page.wait_for_timeout(1550)
    snap('hook-pole')
    page.wait_for_timeout(1300)
    snap('hook-slide')
    page.wait_for_timeout(1900)
    def wait_shore(x,y,opened):
        until=monotonic()+12
        while monotonic()<until:
            page.evaluate("localStorage.removeItem('isla.coast.save')")
            page.click('#save')
            record=page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
            if record and record[2]=='48' and record[82]=='1' and record[84]==str(opened):
                if x is None or record[3:5]==[str(x),str(y)]:
                    return record
            page.wait_for_timeout(200)
        raise AssertionError((record[:6],record[82:85],errors))
    state=wait_shore(153,51,0)
    snap('hook-far')
    press('l')
    click(132,56)
    wait_shore(154,67,0)
    press('o')
    click(238,46)
    wait_shore(None,None,1)
    click(238,46)
    page.wait_for_timeout(3000)
    press('Escape')
    snap('hook-menu')
    press('1')
    press('Escape')
    snap('hook-plan')
    press('3')
    # LS 201 mantiene tres movimientos de compuertas incluso al adelantar el diálogo.
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    until=monotonic()+22
    while monotonic()<until:
        press('Escape',300)
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
        if record and record[2]=='37':
            break
    snap('hook-door')
    state=save(37).split()
    assert state[85]=='1' and state[94]=='0'
    page.set_viewport_size({'width':1000,'height':750})
    check_verbs(normal)
    press('o')
    click(215,80)
    page.wait_for_timeout(3600)
    snap('hook-close')
    # La orden de abrir incluye el ascenso de la puerta, el grito y SC 49.
    # El guardado registra cuándo está disponible el panel del ave.
    page.evaluate("localStorage.removeItem('isla.coast.save')")
    until=monotonic()+12
    while monotonic()<until:
        page.wait_for_timeout(180)
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()
        if record and record[2]=='37' and record[94]=='1':
            break
    snap('hook-bird')
    check_verbs(bird)
    bird_save=save(37)
    assert bird_save.split()[91:95]==['0','1','0','1'],bird_save
    # SC 22. Usar un verbo del loro con el túnel no inicia la fuga.
    press('u')
    click(305,105)
    wait_speech(parrot[0],(255,255,255))
    snap('hook-parrot-reply')
    press('Escape')
    check_verbs(bird)
    assert save(37).split()[91:95]==['0','1','0','1']
    # LS 207 registra la fuga después de las dos primeras páginas.
    for early in (True,False):
        click(305,105)
        wait_speech(lines['escape'][0])
        if not early:
            click(245,30)
            wait_speech(lines['escape'][1])
            click(245,30)
            wait_speech(lines['first'][0])
        press('Escape')
        fled=shore()
        assert fled[91:95]==['0' if early else '1','1','0','0'],fled
        snap('hook-fled-early' if early else 'hook-fled')
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",bird_save)
        page.click('#load')
        page.wait_for_timeout(450)
        check_verbs(bird)
    press('u')
    click(215,80)
    page.wait_for_timeout(650)
    press('Escape')
    wait_speech(lines['believe'][0])
    snap('hook-join')
    press('Escape')
    click(245,30)
    wait_speech(lines['bold'][0])
    press('Escape')
    state=shore()
    assert state[91:95]==['0','1','1','0'] and not errors,(state,errors)
    # Regresar tras reclutarlo recorre la despedida de SC 60.
    press('o')
    click(238,46)
    page.wait_for_timeout(800)
    assert save(48).split()[84]=='1'
    click(238,46)
    page.wait_for_timeout(2800)
    press('Escape')
    again=shore()
    assert again[91:95]==state[91:95] and not errors,(again,errors)
    browser.close()
