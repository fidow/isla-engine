"""Mide los efectos de la cocina del bar en la salida de audio de Chromium."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page()
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.add_init_script("""
        const connect=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.meter){
                window.meter=this.context.createAnalyser();
                connect.call(this,window.meter);
            }
            return connect.call(this,destination,...args);
        };
        window.measure=ms=>new Promise(resolve=>{
            const samples=new Float32Array(window.meter.fftSize);
            let peak=0;
            const timer=setInterval(()=>{
                window.meter.getFloatTimeDomainData(samples);
                for(const s of samples)peak=Math.max(peak,Math.abs(s));
            },15);
            setTimeout(()=>{clearInterval(timer);resolve(peak);},ms);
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
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def status(text):
        page.wait_for_function("s=>document.querySelector('#audio').textContent===s",arg=text,timeout=9000)
    def peak(label,ms=1100):
        value=page.evaluate('ms=>window.measure(ms)',ms)
        print(label,value,flush=True)
        return value

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    state[2:5]=['41','51','129']
    state[7]=state[-1]='1'
    # El campo del jarrón conserva su posición aunque se añada @BUBBLE al guardar.
    estate=slice(len(state)-92,len(state)-87)
    state[estate]=['0','0','1','1','1']  # Antes del robo, con el jarrón.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(500)
    assert save()[2:5]==state[2:5]
    status('Sin música en esta escena')
    page.wait_for_function('!!window.meter',timeout=5000)
    # El efecto 67 es intermitente. Medir más de dos intervalos de 12 pasos.
    background=peak('cocina 67')
    assert .0001<background<1,errors
    page.click('#music')
    status('Audio silenciado')
    page.wait_for_timeout(550)
    assert peak('silencio')==0
    page.click('#music')
    status('Sin música en esta escena')
    assert .7*background<peak('reactivación')<1.3*background

    page.keyboard.press('u')
    click(20,193)
    click(20,128)
    # La portadora del vertido (48) tiene mayor amplitud que la del ambiente.
    assert 1.5*background<peak('vertido 48',1600)<1
    page.keyboard.press('Escape')
    page.wait_for_timeout(450)
    broken=save()
    if "@BUBBLE" in broken:
        assert 1<=int(broken[broken.index("@BUBBLE")+1])<=15,broken
    assert broken[2]=='41' and broken[estate]==['0','1','1','1','0'],broken
    assert .7*background<peak('ambiente tras el vertido')<1.3*background

    click(40,100)  # Puerta abierta al bar.
    status('Música en curso')
    assert .0001<peak('bar')<1
    assert save()[2]=='28'
    page.keyboard.press('F8')
    status('Música en pausa')
    page.keyboard.press('1')
    status('Sin música en esta escena')
    page.wait_for_timeout(550)
    assert peak('mirador')==0
    assert not errors,errors
    browser.close()
    print('OK ambiente de cocina, silencio, vertido, regreso al bar y mirador')
