"""Sala 48. Guardar sobre el poste y continuar la orden después de bajar."""
from time import monotonic
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':670,'height':590})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')

    def click(x,y,button='left'):
        box=canvas.bounding_box()
        canvas.click(button=button,position={
            'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})

    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save') || ''").split()

    def check(x,y,perched,far,door=0,facing=None):
        # No aceptar una partida anterior mientras el motor impide guardar
        # durante la subida, el cruce, el descenso o la caminata.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        until=monotonic()+12
        while monotonic()<until:
            page.wait_for_timeout(250)
            saved=save()
            if saved:break
        else:raise AssertionError((x,y,errors))
        assert saved[2:5]==['48',str(x),str(y)],saved
        if facing is not None:assert saved[5]==str(facing),saved
        assert saved[28]==str(perched) and saved[72]=='1',saved
        assert saved[82:85]==[str(far),'0',str(door)],saved
        print('Posición',saved[3:5],'en poste',saved[28],'orilla y puerta',saved[82:85],flush=True)

    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[:3]==['ISLA','23','38']
    # Mismo progreso que en meathook.py tras la visión, antes de cruzar.
    state[2:5]=['48','264','129']
    state[7]=state[8]='1'
    state[72:82]='1001011002'
    state[107]='1'
    state[108]='2'
    state[109:119]='1111010101'
    state[119]=state[121]='1'
    state[128]=state[131]='1'
    state[146:151]=['65535','65535','0','4','0']
    state[151]='1'
    state[157:162]=['1']*5
    state[164:166]=['1','1']
    state[167:169]=['1','1']
    state[170]='1'
    state[196:199]=['2','2','2']
    state[201]='3'
    state[205]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(800)
    check(264,129,0,0)
    click(264,96)  # Poste 599.
    check(248,73,1,0)
    page.reload()
    page.wait_for_selector('#load:enabled',timeout=60000)
    page.click('#load')
    page.wait_for_timeout(800)
    check(248,73,1,0)
    def look(x,y):
        page.keyboard.press('l')
        click(x,y)
        page.wait_for_timeout(450)
        page.keyboard.press('Escape')

    look(264,96)
    check(248,73,1,0,facing=1)
    click(196,109)
    check(248,73,1,0)
    click(196,135)
    check(196,135,0,0)

    click(17,192)  # Pollo con polea.
    click(234,28)
    check(153,51,1,1)
    look(155,62)
    check(153,51,1,1,facing=2)
    click(132,55)
    check(153,51,1,1)
    # Un solo clic en la casa 606 debe bajar al jugador y abrir la puerta 596.
    click(220,32,'right')
    check(240,52,0,1,1)
    assert not errors,errors
    browser.close()
