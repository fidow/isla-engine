"""Prueba las zonas de interacción sobre una copia de game/rooms."""
import json,shutil,subprocess,sys,tempfile,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,room_ids

def test_rules(page,origin,source):
    # El cajón de la sala original no admite reglas, el de su copia sí.
    original=source.read_bytes()
    assert not page.is_visible('#ruleTools')
    page.click('#newRoomButton')
    page.fill('#roomTitle','Camarote con llave')
    with page.expect_response('**/create-room') as created:
        page.click('#confirmRoom')
    assert created.value.ok,created.value.text()
    room=created.value.json()['id']
    page.wait_for_selector(f'#path:text("{room}.json")')
    target=source.with_name(room+'.json')
    before=json.loads(target.read_bytes())
    assert before['objects'][0]['id']==0 and not page.is_visible('#ruleTools')
    # En una copia el editor hace explícito el valor de interacción a distancia.
    next(obj for obj in before['objects'] if obj['id']==89).setdefault('interactAtDistance',False)
    page.click('#list button[value="89"]')
    assert page.is_visible('#ruleTools') and not page.is_checked('#ruleEnabled')
    page.check('#ruleEnabled')
    assert page.is_disabled('#ruleExpected') and page.is_disabled('#ruleValue')
    assert page.is_disabled('#addCondition')
    page.fill('#ruleRequired','llave')
    assert page.is_disabled('#save')
    page.fill('#ruleBlocked','Falta llave')
    page.fill('#ruleChange','abierta')
    page.fill('#ruleSuccess','Abierta')
    for field,bad,good in (('#ruleRequired','2llaves','llave'),('#ruleChange','sin llave','abierta'),
                           ('#ruleBlocked','@','Falta llave'),('#ruleSuccess','Abiert@','Abierta')):
        page.fill(field,bad)
        assert page.is_disabled('#save'),bad
        page.fill(field,good)
    page.select_option('#ruleExpected','false')
    page.select_option('#ruleValue','false')
    rule=dict(required='llave',expected=False,change='abierta',value=False,blocked='Falta llave',success='Abierta')
    def save_rule(value):
        with page.expect_response('**/save-room') as saved:
            page.click('#save')
        assert saved.value.ok,saved.value.text()
        assert saved.value.request.post_data_json['rule']==value
        page.wait_for_selector('#status:text("Guardado.")')
        current=json.loads(target.read_bytes())
        obj=next(obj for obj in current['objects'] if obj['id']==89)
        if value is None:assert 'rule' not in obj
        else:assert obj.pop('rule')==value
        assert current==before
    save_rule(rule)

    def payload(path,number):
        data=page.request.get(origin+'/room/'+path.stem).json()
        obj=next(o for o in data['room']['objects'] if o['id']==number)
        coords=[obj['x'],obj['y'],obj['width'],obj['height'],*obj['approach'],obj['facing']]
        return dict(room=path.stem,revision=data['revision'],id=number,coords=coords)
    def post(data):
        return page.request.post(origin+'/save-room',headers={'Origin':origin},data=data)
    raw=target.read_bytes()
    editable=payload(target,89)
    extra=[dict(required=f'pista_{i}',expected=i%2==0) for i in range(8)]
    for invalid in (dict(required='Llave'),dict(change='a'*25),dict(change='dos-llaves'),
                    dict(blocked=''),dict(success='@'),dict(blocked='x'*73),dict(expected=1),dict(value='true'),
                    dict(mode='all'),dict(extra=extra[:1]),dict(mode='none',extra=extra[:1]),
                    dict(mode='all',extra=[]),dict(mode='any',extra=extra),
                    dict(mode='all',extra=extra[:1],required='',expected=True,blocked=''),
                    dict(mode='any',extra=[dict(required='llave',expected=True)]),
                    dict(mode='all',extra=[extra[0],dict(extra[0],expected=False)]),
                    dict(mode='all',extra=[dict(extra[0],expected=1)]),
                    dict(mode='any',extra=[dict(extra[0],required='Pista')]),
                    dict(mode='all',extra=[dict(extra[0],change='otra')])):
        assert post(dict(editable,rule={**rule,**invalid})).status==400,invalid
    for path,number in ((source,89),(target,0)):
        assert post(dict(payload(path,number),rule=rule)).status==400
    assert target.read_bytes()==raw and source.read_bytes()==original
    # Un cliente que solo actualiza coordenadas debe conservar la regla.
    assert post(editable).ok and target.read_bytes()==raw
    rows=page.locator('#extraConditions .extraCondition')
    def reopen(mode=None,conditions=()):
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        page.select_option('#room',room)
        page.wait_for_selector(f'#path:text("{room}.json")')
        page.click('#list button[value="89"]')
        assert page.is_checked('#ruleEnabled') and page.is_disabled('#save')
        for key,value in rule.items():
            expected=str(value).lower() if isinstance(value,bool) else value
            assert page.input_value('#rule'+key.capitalize())==expected,key
        assert rows.count()==len(conditions)
        if mode:assert page.input_value('#ruleMode')==mode
        for i,condition in enumerate(conditions):
            assert rows.nth(i).locator('.extraRequired').input_value()==condition['required']
            assert rows.nth(i).locator('.extraExpected').input_value()==str(condition['expected']).lower()
    reopen()
    for i,condition in enumerate(extra[:7]):
        page.click('#addCondition')
        assert page.is_disabled('#save')
        field=rows.last.locator('.extraRequired')
        if i<2:
            field.fill('llave' if i==0 else 'pista_0')
            assert page.is_disabled('#save')
        field.fill(condition['required'])
        rows.last.locator('.extraExpected').select_option(str(condition['expected']).lower())
    assert page.is_disabled('#addCondition')
    page.select_option('#ruleMode','all')
    save_rule(dict(rule,mode='all',extra=extra[:7]))
    reopen('all',extra[:7])
    rows.first.locator('.removeCondition').click()
    page.select_option('#ruleMode','any')
    page.click('#undo')
    assert rows.count()==7 and page.input_value('#ruleMode')=='all' and page.is_disabled('#save')
    for _ in range(6):rows.first.locator('.removeCondition').click()
    page.select_option('#ruleMode','any')
    save_rule(dict(rule,mode='any',extra=extra[6:7]))
    reopen('any',extra[6:7])
    rows.first.locator('.removeCondition').click()
    save_rule(rule)
    reopen()
    page.uncheck('#ruleEnabled')
    page.click('#undo')
    assert page.is_checked('#ruleEnabled') and page.is_disabled('#save')
    page.uncheck('#ruleEnabled')
    save_rule(None)
    assert json.loads(target.read_bytes())==before and source.read_bytes()==original

with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    shutil.copyfile(root/'tools/ramas.py',temp/'tools/ramas.py')
    shutil.copyfile(root/'tools/recursos.py',temp/'tools/recursos.py')
    shutil.copyfile(root/'tools/validar_inicio.py',temp/'tools/validar_inicio.py')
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
        test_rules(page,http.origin,source)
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
