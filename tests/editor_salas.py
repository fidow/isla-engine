"""Prueba las zonas de interacción sobre una copia de game/rooms."""
import json,shutil,subprocess,sys,tempfile,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,room_ids

with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    shutil.copyfile(root/'tools/ramas.py',temp/'tools/ramas.py')
    shutil.copyfile(root/'tools/recursos.py',temp/'tools/recursos.py')
    rooms=temp/'game/rooms'
    source=rooms/'0007.json'
    old=source.read_bytes()
    with server(0,temp/'game/dialogues',temp/'copies') as http:
        threading.Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1220,'height':870})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(6000)
        page.goto(http.origin+'/salas')
        page.wait_for_selector('#path:text("0038.json")')
        for room,items in room_ids.items():
            page.select_option('#room',room)
            page.wait_for_selector(f'#path:text("{room}.json")')
            assert page.locator('#list button').count()==len(items)
        for room,number in [('0072',301),('0015',194)]:
            page.select_option('#room',room)
            page.locator(f'#list button[value="{number}"]').click()
            assert page.is_checked('#distance')
            page.uncheck('#distance')
            page.click('#undo')
            assert page.is_checked('#distance') and page.is_disabled('#save')
            page.uncheck('#distance')
            with page.expect_response('**/save-room') as saved:
                page.click('#save')
            assert saved.value.ok
            data=json.loads((rooms/(room+'.json')).read_bytes())
            assert next(o for o in data['objects'] if o['id']==number)['interactAtDistance'] is False
        page.select_option('#room','0007')
        page.locator('#list button[value="89"]').click()
        revision=page.request.get(http.origin+'/room/0007').json()['revision']
        page.fill('#coord2','999')
        assert page.is_disabled('#save')
        page.click('#undo')
        box=page.locator('#map').bounding_box()
        def screen(x,y):
            return box['x']+(x+.5)*box['width']/320,box['y']+(y+.5)*box['height']/144
        page.mouse.click(*screen(122,126))
        page.click('#bounds')
        page.mouse.move(*screen(134,110))
        page.mouse.down()
        page.mouse.move(*screen(113,97),steps=6)
        page.mouse.up()
        page.select_option('#face',index=1)
        page.screenshot(path=root/'build/editor-salas.png')
        page.keyboard.press('Control+s')
        page.wait_for_selector('#status:text("Guardado.")')
        data=json.loads(source.read_bytes())
        obj=next(o for o in data['objects'] if o['id']==89)
        expected=json.loads(old)
        next(o for o in expected['objects'] if o['id']==89).update(
            x=113,y=97,width=22,height=14,approach=[122,126],facing=1)
        assert data==expected,obj
        assert next((temp/'copies').glob('sala-0007-*.json')).read_bytes()==old
        result=page.request.post(http.origin+'/save-room',headers={'Origin':http.origin},
            data={'room':'0007','revision':revision,'id':89,'coords':[0,0,1,1,1,1,0]})
        assert result.status==409 and data==json.loads(source.read_bytes())
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        for room,number in [('0072',301),('0015',194)]:
            page.select_option('#room',room)
            page.locator(f'#list button[value="{number}"]').click()
            assert not page.is_checked('#distance') and page.is_disabled('#save')
        page.select_option('#room','0007')
        page.locator('#list button[value="89"]').click()
        assert page.input_value('#coord4')=='122'
        page.select_option('#room','0016')
        page.locator('#list button[value="246"]').click()
        page.fill('#coord4','281')
        page.click('#save')
        page.wait_for_selector('#status:text("Guardado.")')
        terrace=json.loads((rooms/'0016.json').read_bytes())
        assert next(o for o in terrace['objects'] if o['id']==246)['approach']==[281,66]
        page.goto(http.origin)
        page.wait_for_selector('#p0')
        page.select_option('#book','creditos')
        page.wait_for_selector('#ticks')
        page.locator('#list').get_by_text('2',exact=True).click()
        box=page.locator('canvas').bounding_box()
        def point(y):return (box['x']+box['width']/2,box['y']+box['height']*y/200)
        page.mouse.move(*point(94.5))
        page.mouse.down()
        page.mouse.move(*point(110.5),steps=5)
        page.mouse.up()
        assert page.input_value('#creditY')=='106'
        page.fill('#p0','Prueba de tarjeta')
        page.fill('#ticks','180')
        page.select_option('#creditInk','14')
        page.click('#save')
        page.wait_for_selector('#status:text("Guardado.")')
        page.locator('#list').get_by_text('3',exact=True).click()
        page.select_option('#creditLine',label='2')
        assert page.input_value('#creditY')==str(json.loads((temp/'game/creditos.json').read_bytes())[2]['lines'][1][0])
        page.locator('#list').get_by_text('2',exact=True).click()
        assert page.input_value('#creditY')=='106' and page.input_value('#creditInk')=='14'
        assert page.input_value('#ticks')=='180' and page.is_disabled('#save')
        page.screenshot(path=root/'build/editor-tarjeta.png')
        page.set_viewport_size({'width':375,'height':780})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors,errors
        browser.close()
        http.shutdown()
    subprocess.run([sys.executable,'tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    assert '{89,U"cajón",{113,97},{22,14},{122,126},1,false}' in (temp/'recursos.hpp').read_text('utf8')
    assert '{180,{{106,14,U"Prueba de tarjeta"}}}' in (temp/'recursos.hpp').read_text('utf8')
    assert 'approach246{281,66}' in (temp/'recursos.hpp').read_text('utf8')
    assert old==(root/'game/rooms/0007.json').read_bytes()
    print('OK salas y generación de C++')
