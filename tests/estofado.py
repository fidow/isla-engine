"""Distingue el pétalo aplicado al pescado del que se echa en la olla."""
from color_vga import vga_bytes
import json
from pathlib import Path
from time import monotonic

from PIL import Image
from playwright.sync_api import sync_playwright
from lienzo_320 import preserve_canvas, snapshot

root=Path(__file__).resolve().parents[1]
glyphs=json.loads((root/'assets/fonts/1.json').read_bytes())['glyphs']
ink=tuple(vga_bytes(json.loads((root/'assets/palettes/0041.json').read_bytes())[11]))

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':960,'height':750})
    errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    preserve_canvas(page)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#save:enabled',timeout=60000)
    canvas=page.locator('canvas')
    def click(x,y):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
    def save():
        # No leer la partida anterior si aún se está acercando a la olla.
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        hasta=monotonic()+7
        while monotonic()<hasta:
            page.click('#save')
            data=page.evaluate("localStorage.getItem('isla.coast.save')")
            if data:
                row=data.split()
                # @BUBBLE es el contador opcional de LS 201. Para contar
                # los campos fijos desde el final se omite solo en esta copia.
                if '@BUBBLE' in row:
                    at=row.index('@BUBBLE')
                    assert row[2]=='41' and 1<=int(row[at+1])<=15,row[at:at+2]
                    del row[at:at+2]
                return row
            page.wait_for_timeout(100)
        snapshot(canvas).save(root/'build/estofado-espera.png')
        raise AssertionError(('Aún no se puede guardar',errors))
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
    def fish_label(text,name):
        # Tercera fila del inventario. Comparar los glifos del juego en el canvas.
        points=[]
        x=157
        with Image.open(root/'assets/fonts/1.png') as atlas:
            for char in text:
                g=glyphs[char]
                for j in range(g['h']):
                    for i in range(g['w']):
                        if atlas.getpixel((g['u']+i,g['v']+j)):
                            points.append((x+g['x']+i,180+g['y']+j))
                x+=g['w']
        limit=monotonic()+3
        while monotonic()<limit:
            scene=snapshot(canvas)
            if sum(scene.getpixel(p)==ink for p in points)>=.95*len(points):
                scene.save(root/'build'/f'estofado-{name}.png')
                return
        scene.save(root/'build'/f'estofado-{name}-error.png')
        raise AssertionError((text,name,errors))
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
        cocido=cooked()
        assert cocido[-12+i]=='2',(i,cocido[-15:])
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

    # Otra partida con la olla sin condimentar. El pétalo afecta al nombre
    # del pescado hasta que Guybrush lo saca cocido.
    page.evaluate("s=>localStorage.setItem('isla.coast.save',s)",' '.join(state)+'\n')
    page.click('#load')
    page.wait_for_timeout(500)
    assert save()[2:5]==state[2:5]
    click(267,165)
    click(166,183)
    def direct_fish(boiled):
        data=save()
        assert data[2]=='41' and 'SPICE' not in data,data
        if boiled:
            assert 'TOPPING' not in data,data
        else:
            assert data[-2:]==['TOPPING','2'],data
            data=data[:-2]
        assert data[-68]==data[-84]=='0',data
        assert data[-10]=='1' and data[-7]==str(int(boiled)),data
    for boiled,text,name in [(False,'pescado condimentado','directo'),(True,'estofado de pescado','cocido')]:
        if boiled:
            click(166,183)
            pot()
            page.wait_for_timeout(1600)
            in_pot=save()
            assert in_pot[-2:]==['TOPPING','2'] and in_pot[:-2][-10]=='2',in_pot
            page.keyboard.press('p')
            pot()
            close_text()
        direct_fish(boiled)
        fish_label(text,name)
        page.reload()
        page.wait_for_selector('#load:enabled',timeout=60000)
        page.click('#load')
        page.wait_for_timeout(500)
        direct_fish(boiled)
        fish_label(text,name+'-recarga')
    assert not errors,errors
    browser.close()
    print('OK olla picante, rechazo de mezcla, pétalo directo y nombres del pescado tras recargar')
