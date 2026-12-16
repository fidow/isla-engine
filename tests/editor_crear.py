"""Crea dos salas en una copia y genera su cabecera para prueba_salas.cpp."""
from pathlib import Path
import json,shutil,subprocess,sys,tempfile,threading
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,read_room,save_room
with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py'):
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
        assert first!=target and source.read_bytes()==old and not errors,errors
        browser.close()
        http.shutdown()
    subprocess.run([sys.executable,'tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    if '--cxx' in sys.argv:
        dest=root/'build/prueba-salas'
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(temp/'recursos.hpp',dest/'recursos.hpp')
    print('OK creación, edición, recarga, segunda sala y generación de C++')
