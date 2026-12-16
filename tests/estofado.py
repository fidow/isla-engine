"""Condimentar la olla y recuperar las dos raciones en la cocina del bar."""
from playwright.sync_api import sync_playwright

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        page.click('#save')
        return page.evaluate("localStorage.getItem('isla.coast.save')").split()
    def cooked():
        data=save()
        assert data[-1]=='SPICE' and data[2]=='41',(data[-14:],errors)
        return data[:-1]
    def pot():
        click(169,94)
        page.wait_for_timeout(450)
    def close_text():
        page.keyboard.press('Escape')
        page.wait_for_timeout(200)
    page.wait_for_timeout(500)
    page.keyboard.press('v')
    state=save()
    assert state[2]=='38'
    state[2:5]=['41','51','129']
    state[7]=state[-1]=state[-6]=state[-12]=state[-10]=state[-68]='1'
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(500)
    assert save()[2:5]==state[2:5]
    click(267,165)
    pot()
    page.wait_for_timeout(1600)
    close_text()
    assert cooked()[-68]=='0'
    page.click('#load')
    page.wait_for_timeout(400)
    for i in [0,2]:
        click(166,165+9*i)
        pot()
        assert cooked()[-12+i]=='2'
        if i==0:
            click(166,183)
            pot()
            close_text()
            assert cooked()[-12:-9]==['2','0','1']
        page.keyboard.press('p')
        pot()
        close_text()
        data=cooked()
        assert data[-12+i]==data[-9+i]=='1'
        assert data[-85:-83]==(['1','0'] if i==0 else ['1','1'])
        page.click('#load')
        page.wait_for_timeout(350)
        assert cooked()[-85:-83]==data[-85:-83]
    assert not errors,errors
    browser.close()
    print('OK pétalo, cocido picante, rechazo de mezcla y dos raciones guardadas')
