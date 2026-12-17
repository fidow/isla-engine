"""Crea dos salas en una copia y genera su cabecera para prueba_salas.cpp."""
from pathlib import Path
import json,shutil,subprocess,sys,tempfile,threading
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,read_room,save_room,save_actors
with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game','editor'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py','validar_inicio.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)
    rooms=temp/'game/rooms'
    source=rooms/'0038.json'
    old=source.read_bytes()
    with server(0,temp/'game/dialogues',temp/'copies') as http:
        threading.Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1220,'height':870})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(10000)
        page.goto(http.origin+'/salas')
        page.wait_for_selector('#path:text("0038.json")')
        assert not page.locator('#addObject').is_visible()
        for title in ('Mirador de prueba','Segunda sala'):
            page.click('#newRoomButton')
            page.fill('#roomTitle',title)
            with page.expect_response('**/create-room') as created:
                page.click('#confirmRoom')
            assert created.value.ok,created.value.text()
            number=created.value.json()['id']
            page.wait_for_selector(f'#path:text("{number}.json")')
            assert page.locator('#customHint').is_visible()
            target=rooms/(number+'.json')
            data=json.loads(target.read_bytes())
            assert data['name']==title and data['background']=='0038'
            assert data['transitions']==[] and data['objects'][0]['id']==0
            if title=='Mirador de prueba':
                first=target
                page.fill('#coord4','175')
                page.fill('#coord5','106')
                page.click('#save')
                page.wait_for_selector('#status:text("Guardado.")')
                page.screenshot(path=root/'build/editor-sala-nueva.png',full_page=True)
                page.reload()
                page.wait_for_selector('#path:text("0038.json")')
                page.select_option('#room',number)
                page.wait_for_selector(f'#path:text("{number}.json")')
                assert page.input_value('#coord4')=='175'
                page.click('#pathsTab')
        assert data['objects'][0]['approach']==[175,106]
        for origin,dest in ((target,first),(first,target)):
            page.select_option('#room',origin.stem)
            page.wait_for_selector(f'#path:text("{origin.name}")')
            page.click('#list button[value="494"]')
            assert page.locator('#exitRoom option').count()>=2
            page.select_option('#exitRoom',dest.stem)
            page.click('#undo')
            assert page.input_value('#exitRoom')==''
            for value in (dest.stem,'',dest.stem):
                page.select_option('#exitRoom',value)
                page.fill('#coord4','241')
                page.fill('#coord5','106')
                page.click('#save')
                page.wait_for_selector('#status:text("Guardado.")')
                links=json.loads(origin.read_bytes())['transitions']
                assert links==([dict(object=494,destination=value)] if value else [])
            page.click('#list button[value="0"]')
            assert not page.locator('#exitRoom').is_visible()
            page.click('#list button[value="494"]')
            assert page.input_value('#exitRoom')==dest.stem
        _,before,revision,_=read_room(rooms,first.stem)
        for obj,dest in ((0,target.stem),(494,first.stem),(494,'0038'),(494,'abcd'),(494,1001)):
            try:
                save_room(rooms,temp/'copies',dict(room=first.stem,revision=revision,id=obj,
                    coords=[224,112,96,32,241,106,2],destination=dest))
            except ValueError:pass
            else:raise AssertionError((obj,dest))
            assert first.read_bytes()==before
        page.click('#addObject')
        assert page.is_disabled('#save')
        page.click('#undo')
        assert first.read_bytes()==before
        for delete in (True,False):
            page.click('#addObject')
            page.fill('#objectName','Puerta')
            page.select_option('#exitRoom',target.stem)
            page.check('#distance')
            page.locator('#map').scroll_into_view_if_needed()
            box=page.locator('#map').bounding_box()
            def move(x,y):
                page.mouse.move(box['x']+(x+.5)*box['width']/320,box['y']+(y+.5)*box['height']/144)
            move(80,45)
            page.mouse.down()
            move(105,90)
            page.mouse.up()
            page.click('#save')
            page.wait_for_selector('#status:text("Guardado.")')
            assert page.inner_text('#count').startswith('5 objetos')
            current=json.loads(first.read_bytes())
            created=current['objects'][1]
            assert created['name']=='Puerta' and created['interactAtDistance']
            assert created['x']==80 and created['width']==26 and created['height']==46,created
            assert current['transitions'][-1]==dict(object=created['id'],destination=target.stem)
            if delete:
                page.once('dialog',lambda dialog:dialog.accept())
                page.click('#deleteObject')
                page.wait_for_selector('#status:text("Objeto eliminado")')
                assert first.read_bytes()==before
                assert page.inner_text('#count').startswith('4 objetos')
        page.fill('#objectName','Pasadizo')
        page.keyboard.press('Control+s')
        page.wait_for_selector('#status:text("Guardado.")')
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        page.select_option('#room',first.stem)
        page.click('#list button:text("Pasadizo")')
        assert page.input_value('#exitRoom')==target.stem and page.is_checked('#distance')
        page.screenshot(path=root/'build/editor-objeto.png',full_page=True)
        for key,number in ((first.stem,0),('0038',494)):
            _,raw,revision,_=read_room(rooms,key)
            try:save_room(rooms,temp/'copies',dict(room=key,revision=revision,id=number,operation='delete'))
            except ValueError:pass
            else:raise AssertionError(key)
            assert read_room(rooms,key)[1]==raw
        assert first!=target and source.read_bytes()==old and not errors,errors
        browser.close()
        http.shutdown()
    # El objeto 496 se usa en las dos salas para verificar que cada regla
    # pertenece a la pareja sala/objeto. La salida normal 494 sigue libre.
    def puzzle(path,number,title,remote,rule):
        _,_,revision,data=read_room(rooms,path.stem)
        obj=next(o for o in data['objects'] if o['id']==number)
        coords=[obj[k] for k in ('x','y','width','height')]+[241,106,2]
        save_room(rooms,temp/'copies',dict(room=path.stem,revision=revision,id=number,
                  coords=coords,title=title,interactAtDistance=remote,rule=rule))
        saved=read_room(rooms,path.stem)[3]
        assert next(o for o in saved['objects'] if o['id']==number)['rule']==rule
    puzzle(first,496,'Llave',False,dict(required='llave',expected=False,change='llave',value=True,
                                         blocked='Ya tienes la llave',success='Llave recogida'))
    puzzle(first,created['id'],'Pasadizo',True,dict(required='llave',expected=True,change='abierta',value=True,
                                                     blocked='Falta llave',success='Abierta'))
    puzzle(target,496,'Devolver',True,dict(required='abierta',expected=True,change='llave',value=False,
                                           blocked='Pasadizo cerrado',success='Llave devuelta'))
    # Otra forma de obtener la misma llave. La primera opción empieza oculta.
    dialogue=dict(name='Simón',greeting='¿Te hace falta algo?',choices=[
        dict(question='Quiero devolver la llave.',answer='Gracias. Abriré el pasadizo.',
             give='llave',rule=dict(required='',expected=True,change='abierta',value=True)),
        dict(question='¿Me prestas la llave?',answer='Toma. Prueba en el arco roto de la izquierda.',
             rule=dict(required='llave',expected=False,change='llave',value=True)),
        dict(question='¿Qué vigilas desde aquí?',answer='El mar. A veces también el camino.'),
        dict(question='¿Has visto pasar a alguien?',answer='Solo a ti. Dos veces, creo.'),
        dict(question='Necesito una pista.',answer='¿Sobre qué?',nextTopic='pistas'),
        dict(topic='pistas',question='¿Dónde está el pasadizo?',
             answer='En el arco roto, a mi izquierda.'),
        dict(topic='pistas',question='Hablemos de otra cosa.',
             answer='Tú dirás.',nextTopic='inicio'),
        dict(topic='pistas',question='Gracias. Hasta luego.',
             answer='Buen viaje.',nextTopic='fin')])
    actor=dict(costume='0001',action='5',x=134,y=108,dialogue=dialogue)
    _,raw,revision,_=read_room(rooms,first.stem)
    def place(person):
        save_actors(rooms,temp/'assets',temp/'copies',dict(room=first.stem,
                    revision=revision,actors=[person]))
    def reject(person):
        try:place(person)
        except ValueError:pass
        else:raise AssertionError(person)
        assert first.read_bytes()==raw
    # El traje alternativo tiene la acción 5, pero carece del gesto de entrega.
    reject(dict(actor,costume='0075'))
    give=dialogue['choices'][0]
    invalid=dict(give,rule=dict(give['rule'],change='llave'))
    reject(dict(actor,dialogue=dict(dialogue,choices=[invalid])))
    # Comprueba por separado las dos orientaciones, sin modificar los originales.
    suit=temp/'assets/animations/0001.json'
    original=suit.read_bytes()
    for action in ('40','41'):
        data=json.loads(original)
        del data['actions'][action]
        suit.write_text(json.dumps(data),encoding='utf8')
        reject(actor)
    suit.write_bytes(original)
    place(actor)
    assert read_room(rooms,first.stem)[3]['actors']==[actor]
    subprocess.run([sys.executable,'tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    if '--cxx' in sys.argv:
        dest=root/'build/prueba-salas'
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(temp/'recursos.hpp',dest/'recursos.hpp')
    print('OK creación, edición, recarga, entrega de llave, segunda sala y generación de C++')
