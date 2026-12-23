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
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save(room):
        page.click('#save')
        record=page.evaluate("localStorage.getItem('isla.coast.save')")
        assert record and record.split()[2]==str(room),record
        print('Sala',room)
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
    # La ruta desde el mirador se comprueba en pueblo.cpp.
    state[9]='378'
    load(34,750,128)
    def press(key,delay=330):
        page.keyboard.press(key)
        page.wait_for_timeout(delay)
    def wait(room,condition=lambda data:True):
        for i in range(50):
            page.wait_for_timeout(300)
            page.click('#save')
            data=page.evaluate("localStorage.getItem('isla.coast.save')").split()
            if data[2]==str(room) and condition(data):
                print(room,data[3:5],data[9],flush=True)
                return data
        raise AssertionError((data,errors))
    click(60,93)
    wait(34,lambda d:d[3]=='544' and 'CHURCH' not in d)
    press('o')
    click(156,93)
    wait(34,lambda d:'CHURCH' in d)
    snap('iglesia-abierta')
    click(156,93)
    wait(178,lambda d:d[3:5]==['145','142'])
    page.wait_for_function("document.querySelector('#audio').textContent==='Música en curso' && window.peak()>0.001",timeout=6000)
    snap('iglesia-temprana')
    press('r')
    page.click('#load')
    page.wait_for_timeout(650)
    snap('iglesia-cargada')
    click(155,104)
    wait(178,lambda d:int(d[4])<=106)
    for side in [9,308]:
        click(side,119)
        wait(34,lambda d:'CHURCH_OPEN' in d)
        page.wait_for_function("window.peak()===0",timeout=5000)
        if side==9:
            click(156,93)
            wait(178)
    press('c')
    click(156,93)
    wait(34,lambda d:'CHURCH_SHUT' in d)
    snap('iglesia-cerrada')
    assert not errors,errors
    browser.close()
    print('OK iglesia, puerta, música, partida y ambas salidas')
