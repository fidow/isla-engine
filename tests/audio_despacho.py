"""Comprueba la salida real del despacho, LS 208, y el silencio tras saltarlo."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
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
            const samples=new Float32Array(window.meter.fftSize);
            window.meter.getFloatTimeDomainData(samples);
            let peak=0;
            for(const s of samples)peak=Math.max(peak,Math.abs(s));
            return peak;
        };
        window.measure=ms=>new Promise(resolve=>{
            let value=0;
            const timer=setInterval(()=>{value=Math.max(value,window.peak());},15);
            setTimeout(()=>{clearInterval(timer);resolve(value);},ms);
        });
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        # Los índices negativos se refieren al bloque fijo de la partida.
        data=page.evaluate("localStorage.getItem('isla.coast.save')").split()
        return data[:data.index('@MELEEORDER')] if '@MELEEORDER' in data else data
    def silence():
        assert page.evaluate("window.meter.context.state")=='running'
        assert page.evaluate('window.measure(700)')==0,errors
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    # Vestíbulo con los perros dormidos, puertas abiertas y jarrón en el inventario.
    state[2:5]=['53','170','97']
    state[7]='1'
    state[-92:-85]=['0','0','1','1','1','1','0']
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(700)
    foyer=save()
    assert foyer[2:5]==state[2:5] and foyer[-92:-85]==state[-92:-85],foyer
    page.wait_for_function('!!window.meter',timeout=5000)
    silence()
    # La cámara está a x=10. Atravesar la puerta del despacho en (178,76).
    click(168,76)
    # La traza de prueba_escenas alcanza LS 207/208 en el paso 327.
    # Dejar pasar los sonidos 2 y 3 de la puerta antes de medir el ruido.
    page.wait_for_timeout(10800)
    peak=page.wait_for_function('()=>{const p=window.peak();return p>.0001?p:0}',polling=12,timeout=14000)
    print('Pico durante LS 208',peak.json_value(),flush=True)
    page.keyboard.press('Escape')
    # Vaciar la cola de salida sin dejar que termine por sí solo un sonido largo.
    page.wait_for_timeout(200)
    silence()
    click(30,35)
    click(30,35)
    done=save()
    assert done[2]=='53' and int(done[3])>500 and done[-92]=='1' and done[-87]=='0',done
    # Segunda entrada con la lima después del intercambio en la cárcel.
    done[3:5]=['318','135']
    done[-102:-93]='1 1 1 1 0 1 0 1 1'.split()
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(done)+'\n')
    page.click('#load')
    page.wait_for_timeout(700)
    loaded=save()
    assert loaded[3:5]==done[3:5] and loaded[-95:-92]==['1','1','0'],loaded
    silence()
    click(130,65)
    page.wait_for_timeout(3200)
    peak=page.wait_for_function('()=>{const p=window.peak();return p>.0001?p:0}',polling=12,timeout=14000)
    print('Pico durante el segundo robo',peak.json_value(),flush=True)
    # LS 211 corta los ruidos y arranca LS 215 incluso al saltar.
    page.keyboard.press('Escape')
    page.wait_for_timeout(100)
    impact=page.evaluate('window.measure(160)')
    assert impact>.0001,impact
    print('Pico de la ventana',impact,flush=True)
    page.keyboard.press('Escape')
    page.wait_for_timeout(200)
    silence()
    assert not errors,errors
    browser.close()
    print('OK despacho, sonido de LS 208, silencio tras el salto y control recuperado')
