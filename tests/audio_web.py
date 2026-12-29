"""Mide la señal enviada por la aplicación web al destino de audio de Chromium."""
from color_vga import vga_image
from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
import io
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('console',lambda msg: print(msg.text[:240]) if msg.type=='error' else None)
    page.add_init_script("""
        const direct=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                direct.call(this,window.meter);
            }
            return direct.call(this,destination,...args);
        };
        window.peak=()=>{
            if(!window.meter)return -1;
            const data=new Float32Array(window.meter.fftSize);
            window.meter.getFloatTimeDomainData(data);
            return Math.max(...data.map(x=>Math.abs(x)));
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#music').disabled")
    page.click('canvas')
    page.wait_for_timeout(2400)
    def level():
        samples=[]
        for _ in range(10):
            samples.append(page.evaluate('window.peak()'))
            page.wait_for_timeout(50)
        print('peak',max(samples))
        return max(samples)
    assert 0.0001<level()<1,errors
    page.click('#music')
    page.wait_for_timeout(550)
    # El analizador incluye muestras en cola anteriores al cambio de estado.
    page.wait_for_function("window.peak()===0",timeout=3000)
    assert level()==0
    page.click('#music')
    page.wait_for_timeout(450)
    assert 0.0001<level()<1
    def status(expected):
        page.wait_for_function("value=>document.querySelector('#audio').textContent===value",arg=expected,timeout=9000)
    status('Música en curso')
    page.keyboard.press('F8')
    status('Música en pausa')
    # El analizador incluye muestras en cola anteriores al cambio de estado.
    page.wait_for_function("window.peak()===0",timeout=3000)
    assert level()==0
    page.keyboard.press('Escape')
    status('Música en curso')
    assert level()>0.0001
    page.keyboard.press('v')
    status('Sin música en esta escena')
    # El analizador incluye muestras en cola anteriores al cambio de estado.
    page.wait_for_function("window.peak()===0",timeout=3000)
    assert level()==0
    page.keyboard.press('F8')
    page.keyboard.press('ArrowRight')
    page.keyboard.press('3')
    status('Música en curso')
    assert 0.0001<level()<1
    page.keyboard.press('Space')
    status('Música en pausa')
    # El analizador incluye muestras en cola anteriores al cambio de estado.
    page.wait_for_function("window.peak()===0",timeout=3000)
    assert level()==0
    page.keyboard.press('Space')
    status('Música en curso')
    assert level()>0.0001
    page.keyboard.press('F9')
    status('Sin música en esta escena')
    # El analizador incluye muestras en cola anteriores al cambio de estado.
    page.wait_for_function("window.peak()===0",timeout=3000)
    assert level()==0
    audio=page.evaluate("typeof Module.SDL3?.audioContext?.suspend")
    assert audio=='function',audio
    page.evaluate("Module.SDL3.audioContext.suspend()")
    status('Pulsa para activar audio')
    page.click('#music')
    status('Sin música en esta escena')
    assert page.evaluate("Module.SDL3.audioContext.state")=='running'
    # La cocina del barco no tiene música antes de terminar la receta.
    # Medir la mezcla real que llega al destino, incluido el silencio posterior.
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    # F8 usa un guardado temporal. Identificar la sala por su fondo visible.
    def room(number):
        path=Path(__file__).resolve().parents[1]/'assets/backgrounds'/f'{number:04d}.png'
        start={65:640,77:111}.get(number,0)
        bg=vga_image(Image.open(path).convert('RGB')).crop((start,16,start+320,136))
        frame=Image.open(io.BytesIO(canvas.screenshot())).convert('RGB')
        actual=frame.resize((320,200),Image.Resampling.NEAREST).crop((0,16,320,136))
        agreement=sum(a==b for a,b in zip(actual.getdata(),bg.getdata()))/(320*120)
        assert agreement>0.60,(number,agreement,errors)
    page.keyboard.press('F8')
    page.keyboard.press('ArrowRight')
    page.keyboard.press('5')
    page.wait_for_timeout(450)
    status('Sin música en esta escena')
    assert level()==0
    click(85,193)
    def mix():
        page.keyboard.press('u')
        click(176,165)
        click(196,94)
    mix()
    page.wait_for_function('window.peak()>0.001',timeout=6500)
    assert 0.001<level()<1
    page.wait_for_function('window.peak()===0',timeout=5000)
    assert level()==0
    page.keyboard.press('Escape')
    page.click('#music')
    status('Audio silenciado')
    mix()
    assert level()==0
    page.click('#music')
    status('Sin música en esta escena')
    assert level()==0
    page.keyboard.press('Escape')
    mix()
    page.wait_for_function('window.peak()>0.001',timeout=6500)
    page.keyboard.press('F9')
    page.wait_for_function('window.peak()===0',timeout=3000)
    assert level()==0
    # La despensa usa SC 25 y 26. Abrir dos veces no debe repetir el sonido.
    page.keyboard.press('F8')
    page.keyboard.press('2')
    page.wait_for_timeout(500)
    status('Sin música en esta escena')
    def pantry(verb):
        page.keyboard.press(verb)
        click(96,64)  # Evitar la caja visible dentro del armario abierto.
    pantry('o')
    page.wait_for_function('window.peak()>0.001',timeout=6500)
    page.wait_for_function('window.peak()===0',timeout=5000)
    assert level()==0
    pantry('o')
    assert level()==0
    pantry('c')
    page.wait_for_function('window.peak()>0.001',timeout=5000)
    page.wait_for_function('window.peak()===0',timeout=5000)
    assert level()==0
    print('OK olla, silencio, apertura y cierre de la despensa')
    # Desde Viaje, avanzar al cuarto grupo y medir el título y el mapa.
    page.keyboard.press('F8')
    page.keyboard.press('ArrowRight')
    page.keyboard.press('1')
    status('Música en curso')
    page.wait_for_function('window.peak()>0.001',timeout=6500)
    assert 0.0001<level()<1
    page.keyboard.press('Escape')
    status('Sin música en esta escena')
    page.wait_for_function('window.peak()===0',timeout=3000)
    assert level()==0
    page.keyboard.press('F8')
    page.keyboard.press('4')
    status('Música en curso')
    page.wait_for_function('window.peak()>0.001',timeout=6500)
    assert 0.0001<level()<1
    click(153,148)
    status('Sin música en esta escena')
    page.wait_for_function('window.peak()===0',timeout=3000)
    assert level()==0
    print('OK pistas 106 y 116, silencio en la playa')
    # La bodega tiene efectos de ambiente sin una pista musical propia.
    page.keyboard.press('F8')
    page.wait_for_timeout(250)
    click(100,32)
    page.wait_for_timeout(250)
    page.keyboard.press('3')
    page.wait_for_timeout(1800)
    status('Sin música en esta escena')
    assert 0.0001<level()<1
    page.keyboard.press('F8')
    page.wait_for_function('window.peak()===0',timeout=3000)
    assert level()==0
    print('OK ambiente de bodega y pausa')
    # SC 105 cambia del efecto de los vapores al tema 115. Tras el
    # despertar, salir por OC 184 y volver sin pasar por cubierta.
    page.keyboard.press('5')
    page.wait_for_timeout(500)
    status('Sin música en esta escena')
    inventory=0
    for slot,row in [(1,1),(4,3),(4,1),(3,0),(4,2),(3,4),(2,0),(3,3)]:
        while inventory!=slot:
            click(85,193)
            inventory=(inventory+1)%6
        page.keyboard.press('u')
        click(176,156+9*row)
        click(196,94)
        if (slot,row)!=(3,3):
            page.wait_for_timeout(1400 if slot==1 else 600)
            page.keyboard.press('Escape')
            page.wait_for_timeout(120)
    status('Música en curso')
    page.wait_for_function('window.peak()>0.001',timeout=6500)
    page.keyboard.press('Escape')
    page.wait_for_timeout(550)
    click(123,93)
    page.wait_for_timeout(4300)
    assert 0.0001<level()<1
    page.keyboard.press('Escape')
    click(25,92)
    status('Sin música en esta escena')
    page.wait_for_function('window.peak()===0',timeout=3000)
    room(9)
    click(235,78)
    page.wait_for_timeout(2400)
    status('Sin música en esta escena')
    assert level()==0
    room(14)
    page.keyboard.press('F8')
    print('OK tema de la receta, despertar y segunda entrada a la cocina')
    def ghost_jump(option):
        status('Música en pausa')
        click(258,162)
        page.wait_for_timeout(250)
        page.keyboard.press(str(option))

    ghost_jump(1)
    status('Música en curso')
    page.wait_for_function('window.peak()>0.0001',timeout=6500)
    assert 0.0001<level()<1
    room(77)
    # La cueva 818 devuelve al acantilado. No debe seguir oyéndose la cubierta.
    click(160,63)
    status('Sin música en esta escena')
    page.wait_for_function('window.peak()===0',timeout=3000)
    assert level()==0
    room(70)
    print('OK música en cubierta fantasma y silencio en el acantilado')
    # El regreso por 745 a la sala 65 solicita el tema 115.
    click(10,95)
    status('Música en curso')
    page.wait_for_function('window.peak()>0.001',timeout=6500)
    assert 0.0001<level()<1
    room(65)
    print('OK tema del pasillo al regresar desde el acantilado')

    # En la sala 75 los animales suenan a intervalos. Capturar el pico en
    # cuanto aparece, incluso si el efecto termina antes del siguiente sondeo.
    page.keyboard.press('F8')
    ghost_jump(3)
    peak=page.wait_for_function('()=>{const p=window.peak();return p>0.0001?p:0}',
                                polling=12,timeout=10000).json_value()
    assert 0.0001<peak<1,peak
    status('Sin música en esta escena')
    room(75)
    page.keyboard.press('F8')
    status('Música en pausa')
    page.wait_for_function('window.peak()===0',timeout=3000)
    assert level()==0
    print('OK efectos de la bodega fantasma sin música y pausa, pico',peak)
    assert not errors,errors
    browser.close()
