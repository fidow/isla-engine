from color_vga import vga_image, vga_bytes
import json
from lienzo_320 import preserve_canvas, snapshot
from tipografia import speech_pattern
from reloj_vga import instalar_reloj
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    preserve_canvas(page)
    instalar_reloj(page)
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
        if room==85:assert record.split()[3:5]==['76','120']
        print(record)
        return record
    def snap(name):
        if name in ('viaje-titulo','viaje-debate','viaje-camarote','sopa-despertar'):
            assert page.evaluate("Module._music_status()")==4,name
        if name=='sopa-isla':
            assert page.evaluate("Module._music_status()")==3,name
        path=root/'build'/f'{name}.png'
        canvas.screenshot(path=path)
        with Image.open(path) as raw:
            frame=raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        if name in ('viaje-otis','viaje-carla'):
            for y in range(164,200,9):
                assert frame.crop((0,y,320,y+8)).getcolors(9999) and any(
                    count>65 and color==(85,255,255)
                    for count,color in frame.crop((0,y,320,y+8)).getcolors(9999)),(name,y)
        if name in ('sopa-nube','sopa-despertar','sopa-levantarse'):
            ink=sum(n for n,c in frame.crop((0,155,145,188)).getcolors(9999) if max(c)>100)
            assert (ink==0 if name=='sopa-nube' else ink>100),(name,ink)
        if name=='viaje-titulo':
            assert sum(n for n,(r,g,b) in frame.getcolors(100000) if b>r+45 and b>g+45)>800
        if name=='viaje-diario':
            assert sum(n for n,c in frame.crop((0,0,320,78)).getcolors(9999) if c==(255,255,255))>90
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    # Arrancar con posiciones de exploración verificadas por pueblo.cpp.
    state=save(38).split()
    assert state[:2]==['ISLA','23'] and len(state)==211,state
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
    state[-102:-92]='1111010101'
    state[-92]=state[-90]='1'
    state[-103]='2'
    # Partida preparada con las tres pruebas, con nota.
    state[-44:-42]=['1','1']
    state[-47:-45]=['1','1']
    state[-41]='1'
    state[-10]='3'
    state[-6]='1'
    state[-60]='1'
    state[-54:-49]=['1']*5
    state[-65:-60]=['65535','65535','0','4','0']
    state[-83]=state[-80]='1'
    state[-15:-12]=['2','2','2']
    state[8]='1'
    state[-104]='1'
    # Barco comprado con la carta y los tres tripulantes reclutados.
    state[-164:-149]='1 1 1 0 4 0 0 0 4 4700 5000 5 1 96 1'.split()
    state[-149:-139]='1 1 0 0 1 1 2 3 1 -'.split()
    for i in (-139,-126,-124,-122,-119,-118,-109,-106):
        state[i]='1'
    load(85,76,120)
    click(70,126)
    page.wait_for_timeout(2800)
    snap('viaje-stan')
    press('Escape')
    snap('viaje-otis')
    press('4')
    press('Escape',2800)
    press('Escape')
    press('Escape')
    snap('viaje-carla')
    press('4')
    # La cuarta respuesta permite terminar la réplica elegida antes del salto.
    for _ in range(25):
        if page.evaluate('Module._music_status()===4'):break
        click(60,90)
        press('Escape',270)
    # SC 119 deja una pausa en negro antes de arrancar la música del título.
    page.wait_for_function('Module._music_status()===4',timeout=9500)
    snap('viaje-titulo')
    press('Escape',700)
    snap('viaje-debate')
    # LS 200 de la cubierta termina con la última intervención de Guybrush.
    # El primer cuadro con verbos pertenece a LF 7, antes de admitir órdenes.
    page.evaluate('holdClock()')
    def ciclos(n):
        page.evaluate('n => gameCycles(n)',n)
    page.keyboard.press('Escape')
    ciclos(2)
    page.keyboard.press('Escape')
    for _ in range(24):
        ciclos(1)
        if len(set(snapshot(canvas).crop((0,153,146,189)).getdata()))>1:
            break
    else:
        raise AssertionError('No se llegó al camarote')
    def frase():
        return snapshot(canvas).crop((0,144,320,152)).tobytes()
    orden=frase()
    page.keyboard.press('l')
    ciclos(0)
    assert frase()==orden, 'Mirar se admitió antes de devolver el control'
    ciclos(1)
    page.keyboard.press('l')
    ciclos(0)
    assert frase()!=orden, 'Mirar no se admitió durante la entrada de LF 7'
    texto=json.loads((root/'game/dialogues/camarote.json').read_bytes())['lost'][0]
    paleta=[tuple(vga_bytes(c)) for c in json.loads((root/'assets/palettes/0007.json').read_bytes())]
    patron=speech_pattern(texto,160,60)
    def perdido():
        pixeles=snapshot(canvas).load()
        return all(pixeles[p]==paleta[15 if c==1 else 0] for p,c in patron.items())
    ciclos(17)
    assert not perdido(), 'Aviso anticipado'
    ciclos(1)
    assert perdido(), 'Falta el aviso al terminar la marcha'
    page.keyboard.press('Escape')
    ciclos(17)
    assert perdido(), 'Escape o el reloj cortaron el aviso'
    ciclos(1)
    assert not perdido(), 'El aviso sigue en pantalla tras 18 ciclos'
    snap('viaje-camarote')
    record=save(7).split()
    assert record[3:5]==['160','140'],record
    page.evaluate('releaseClock()')
    print('LF 7 · control en 1, aviso del ciclo 19 al 36 y guardado en (160,140)',flush=True)
    press('o')
    click(118,104)
    page.wait_for_timeout(1200)
    press('l')
    click(118,104)
    page.wait_for_timeout(600)
    press('Escape')
    snap('viaje-cajon')
    click(166,182)
    page.wait_for_timeout(350)
    click(166,182)
    page.wait_for_timeout(250)
    snap('viaje-diario')
    press('Escape')
    for x,y in [(157,74),(149,86)]:
        press('p')
        click(x,y)
        page.wait_for_timeout(1050)
    # El final del registro admite extensiones como @CARGO. El bloque
    # de la receta y las provisiones ocupa los campos 38 a 44 de ISLA 23.
    record=save(7)
    assert record.split()[40:45]==['1']*5,record
    page.click('#load')
    page.wait_for_timeout(500)
    click(14,130)
    page.wait_for_timeout(3000)
    snap('viaje-cubierta')
    save(19)
    click(105,60)
    page.wait_for_timeout(3300)
    assert save(7).split()[40:45]==['1']*5
    # Desde aquí no se modifica la partida ni la posición. Se espera un guardado nuevo.
    def checkpoint(room):
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        for _ in range(70):
            page.wait_for_timeout(150)
            page.click('#save')
            record=page.evaluate("localStorage.getItem('isla.coast.save')")
            if record and record.split()[2]==str(room):
                print('Sala',room,record.split()[3:5],record.split()[39],flush=True)
                return record.split()
        snap('barco-fallo')
        raise AssertionError((room,record))
    def restore_exact(room,expected):
        # SC 156 y LS 205 pueden avanzar mientras se pulsa Guardar. Recargar
        # y volver a guardar en el mismo ciclo conserva ambos relojes y semillas.
        page.evaluate('holdClock()')
        try:
            page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(expected)+'\n')
            page.click('#load')
            page.evaluate('gameCycles(0)')
            actual=checkpoint(room)
            assert actual==expected,[(i,a,b) for i,(a,b) in enumerate(zip(expected,actual)) if a!=b]
        finally:
            page.evaluate('releaseClock()')
    def move(x,y,room,verb='w'):
        press(verb,80)
        click(x,y)
        return checkpoint(room)
    move(14,130,19)
    move(192,35,17)
    snap('barco-mastil')
    assert move(155,20,17,'p')[39][8]=='1'
    record=move(145,130,19)
    camera=max(0,min(32,int(record[3])-160))
    move(158-camera,71,9)
    snap('barco-entrepuente')
    move(205,124,8)
    move(285,123,8,'o')
    snap('barco-bodega')
    assert move(285,123,8,'l')[39][-1]=='1'
    move(201,56,9)
    move(235,78,14)
    move(96,99,14,'p')
    pantry=move(59,64,14,'o')
    snap('barco-cocina')
    move(78,75,14,'p')
    assert move(166,156,14,'o')[39][:4]=='1110'
    move(170,165,14,'l')
    snap('barco-llave')
    move(25,92,9)
    record=move(271,55,19)
    move(109-max(0,int(record[3])-160),60,7)
    press('u')
    click(175,165)
    click(272,92)
    assert checkpoint(7)[39][4]=='1'
    def check_chest(name,inside):
        with Image.open(root/f'build/{name}.png') as image:
            frame=image.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        with Image.open(root/'assets/backgrounds/0007.png') as image:
            room=vga_image(image.convert('RGB'))
        corner=(8,8,16,16)
        if inside:
            assert frame.crop(corner).tobytes()==room.crop(corner).tobytes(),name
        else:
            assert frame.crop(corner).getcolors()==[(64,(16,4,0))],name
        def tile(number):
            with Image.open(root/f'assets/objects/0007-{number:04}.png') as resource:
                return vga_image(resource.convert('RGB'))
        # La derecha del armario queda fuera de la silueta de Guybrush.
        expected=tile(86 if inside else 87)
        top=80 if inside else 96
        for y in range(104,120):
            for x in range(282,296):
                assert frame.getpixel((x,y))==expected.getpixel((x-280,y-top)),(name,x,y)
        if not inside:
            chest=tile(84)
            for j in range(chest.height):
                for i in range(chest.width):
                    pixel=chest.getpixel((i,j))
                    at=(144+i,112+j)
                    if pixel!=room.getpixel(at):
                        assert frame.getpixel(at)==pixel,(name,at)
    page.wait_for_timeout(2800)  # La notificación de guardado tapa la esquina.
    snap('barco-armario')
    check_chest('barco-armario',True)
    move(287,110,7,'p')
    move(150,121,7,'o')
    assert move(150,121,7,'l')[39]=='111111111111'
    page.wait_for_timeout(2800)
    snap('barco-baul')
    check_chest('barco-baul',False)
    page.set_viewport_size({'width':750,'height':590})
    page.add_style_tag(content='main {width:640px} body {align-items:start} header {height:80px}')
    click(165,174)
    page.wait_for_timeout(300)
    snap('barco-receta')
    with Image.open(root/'build/barco-receta.png') as image:
        recipe=image.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
    for y in (25,65,161,169):
        assert sum(count for count,color in recipe.crop((40,y,280,y+8)).getcolors(9999) if color==(0,0,0))>60,y
    press('Escape')
    page.click('#load')
    page.wait_for_timeout(500)
    assert checkpoint(7)[39]=='111111111111'
    # Desde el papel hasta el primer avistamiento. El guardado de cocina anterior
    # sigue disponible para comprobar la otra ruta al premio al final.
    move(14,130,19)
    move(158,71,9)
    move(205,124,8)
    assert int(move(102,105,8,'p')[38])==256
    move(201,56,9)
    move(235,78,14)
    inventory=4
    def select_item(number,row):
        global inventory
        while inventory!=number:
            click(85,193)
            inventory=(inventory+1)%6
        press('u',100)
        click(176,156+9*row)
    def mix(number,row,expected):
        select_item(number,row)
        click(196,94)
        record=checkpoint(14)
        assert int(record[38])==expected,record[38]
        return record
    mix(1,1,1281)
    mix(1,1,1281)
    mix(4,3,1027)
    mix(4,1,1031)
    half=mix(3,0,1039)
    restore_exact(14,half)
    inventory=0
    mix(4,2,1055)
    mix(3,4,1087)
    mix(2,0,1151)
    select_item(3,3)
    click(196,94)
    page.wait_for_timeout(1300)
    snap('sopa-nube')
    press('Escape',900)
    snap('sopa-despertar')
    click(135,99)
    press('o',250)
    snap('sopa-levantarse')
    assert int(checkpoint(14)[38])==1279
    move(25,92,9)
    sight=move(271,55,19)
    assert int(sight[38])==1791 and int(sight[3])>=320
    page.wait_for_timeout(2600)
    snap('sopa-isla')
    restore_exact(19,sight)
    # Segundo recorrido desde el guardado real de la cocina. Se abre la caja en el estante.
    restore_exact(14,pantry)
    assert move(77,74,14,'o')[39][:4]=='1110'
    assert move(165,156,14,'o')[39][:4]=='1110'
    assert not errors,errors
    browser.close()
    print('OK viaje')
