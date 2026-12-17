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
        page.wait_for_timeout(2400)
        save(room)
    # La prueba nativa gana el dinero y compra el mapa sin preparar el estado.
    assert state[:3]==['ISLA','23','38']
    state[133:137]=['1']*4  # Conoce al vendedor, recibió la oferta, compró y leyó el mapa.
    load(85,77,119)
    def travel(x,y,room):
        click(x,y)
        for _ in range(35):
            page.wait_for_timeout(350)
            page.click('#save')
            record=page.evaluate("localStorage.getItem('isla.coast.save')").split()
            if record[2]==str(room):break
        else:raise AssertionError((room,record,errors))
        # Posiciones finales de las dos entradas laterales tras ajustar al suelo.
        expected={218:(294,110),215:(294,110),213:(294,120),212:(27,98),204:(27,120),211:(27,110)}
        if room in expected:
            assert tuple(map(int,record[3:5]))==expected[room],(room,record[3:5],expected[room])
        print(room,record[3:5],flush=True)
        page.wait_for_timeout(350)
        snap('forest-'+str(room))
    travel(70,87,218)
    assert page.evaluate("Module._music_status()")==4
    import json
    forest=json.loads((root/'game/rooms/bosque.json').read_text('utf8'))
    here=218
    for target,there in [(666,215),(669,220),(668,213),(669,212),(668,204),(666,211),(668,216),(669,201),(666,64)]:
        tile=next(t for t in forest[str(here)]['layers'] if t['object']==target)
        travel(tile['x']+8,55,there)
        here=there
    click(300,110)
    page.wait_for_timeout(4000)
    snap('forest-treasure')
    assert not errors,errors
    browser.close()
