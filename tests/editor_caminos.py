"""Modifica y compila una copia de la geometría del mirador."""
import json,shutil,subprocess,sys,tempfile,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,room_ids
from editor.caminos import apply_geometry,apply_paths,direct_links,preview,PathError
from copy import deepcopy

def shapes(scene):return [deepcopy(a['corners']) for a in scene['areas']]

def check_rejected(scene,change):
    proposed=shapes(scene)
    change(proposed)
    try:apply_geometry(scene,proposed)
    except PathError:return
    raise AssertionError('Se aceptó una geometría incorrecta')

with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py','validar_inicio.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)
    rooms=temp/'game/rooms'
    source=rooms/'0038.json'
    old=source.read_bytes()
    scene=json.loads(old)
    for room in room_ids:
        data=json.loads((rooms/(room+'.json')).read_bytes())
        assert apply_geometry(data,shapes(data))==[]
    check_rejected(scene,lambda s:s[0][0].__setitem__(0,184))
    check_rejected(scene,lambda s:s[2][1].__setitem__(0,210))
    check_rejected(scene,lambda s:s[2][2].__setitem__(0,330))
    check_rejected(scene,lambda s:s[2][2].__setitem__(1,False))
    check_rejected(scene,lambda s:s[2][2].__setitem__(0,210))
    for edits in ([[0,4,True]],[[0,0,False]],[[0,2,1]],[[0,2,False],[0,2,True]],[[0,5,False]]):
        try:apply_paths(deepcopy(scene),shapes(scene),edits)
        except PathError:continue
        raise AssertionError(edits)
    rectangle=[[280,55],[312,55],[312,73],[280,73]]
    for template,corners in [(True,rectangle),(5,rectangle),(0,[[280,55]]*4),
            (0,[[-1,55],*rectangle[1:]]),(0,[rectangle[i] for i in (0,2,1,3)])]:
        try:apply_paths(deepcopy(scene),shapes(scene)+[corners],[],[template])
        except PathError:continue
        raise AssertionError((template,corners))
    mast=json.loads((rooms/'0017.json').read_bytes())
    apply_paths(mast,shapes(mast)+[rectangle],[],[0])
    assert mast['routes']==[[[0,0,0]],[[1,1,1]]]
    hold=json.loads((rooms/'0008.json').read_bytes())
    original=direct_links(hold)
    assert (1,2) not in original
    apply_paths(hold,shapes(hold),[[1,2,True]])
    assert direct_links(hold)==original|{(1,2)}
    for a,b in [(1,2),(2,1)]:
        assert any(lo<=b<=hi and step==b for lo,hi,step in hold['routes'][a])
    with server(0,temp/'game/dialogues',temp/'copies') as http:
        threading.Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1220,'height':870})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(10000)
        page.goto(http.origin+'/salas')
        page.wait_for_selector('#path:text("0038.json")')
        page.click('#pathsTab')
        for room in room_ids:
            page.select_option('#room',room)
            page.wait_for_selector(f'#path:text("{room}.json")')
            assert page.locator('#areas button').count()==len(json.loads((rooms/(room+'.json')).read_bytes())['areas'])
        page.select_option('#room','0038')
        page.wait_for_selector('#path:text("0038.json")')
        assert page.locator('#corners input').count()==4
        box=page.locator('#map').bounding_box()
        def screen(x,y):
            return (box['x']+(x+.5)*box['width']/scene['width'],box['y']+(y+.5)*box['height']/scene['height'])
        page.mouse.move(*screen(199,106))
        page.mouse.down()
        page.mouse.move(*screen(195,106),steps=5)
        page.mouse.up()
        assert page.input_value('#vertex0-0')=='195'
        page.locator('#areas button').nth(2).click()
        assert page.input_value('#vertex0-0')=='195'
        page.fill('#vertex1-0','210')
        page.click('#save')
        page.wait_for_selector('#status.error')
        assert source.read_bytes()==old
        page.fill('#vertex1-0','244')
        page.locator('#areas button').first.click()
        page.fill('#vertex2-0','145')
        page.fill('#vertex2-1','104')
        page.screenshot(path=root/'build/editor-caminos.png')
        page.click('#preview')
        page.mouse.click(*screen(100,90))
        with page.expect_response('**/preview-path') as response:
            page.mouse.click(*screen(260,90))
        expected=[[145,104],[195,106],[243,106],[258,91],[260,90]]
        assert response.value.json()['path']==expected
        page.wait_for_selector('#guide:text("Destino ajustado")')
        page.screenshot(path=root/'build/editor-ruta.png')
        page.keyboard.press('Control+s')
        page.wait_for_selector('#status:text("Guardado.")')
        updated=json.loads(source.read_bytes())
        assert preview(updated,[[100,90],[260,90]])['path']==expected
        assert updated['objects']==scene['objects'] and updated['routes']==scene['routes']
        assert next((temp/'copies').glob('sala-0038-*.json')).read_bytes()==old
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        page.click('#pathsTab')
        assert page.input_value('#vertex2-0')=='145'
        page.click('#links')
        page.wait_for_selector('#link-2')
        assert page.is_checked('#link-2')
        page.uncheck('#link-2')
        page.locator('#areas button').nth(2).click()
        page.wait_for_selector('#link-0')
        assert not page.is_checked('#link-0')
        page.screenshot(path=root/'build/editor-conexiones.png',full_page=True)
        page.click('#preview')
        page.mouse.click(*screen(100,90))
        page.mouse.click(*screen(260,90))
        page.wait_for_selector('#status:text("No hay paso")')
        assert json.loads(source.read_bytes())==updated
        page.click('#save')
        page.wait_for_selector('#status:text("Guardado.")')
        closed=json.loads(source.read_bytes())
        assert direct_links(closed)==direct_links(updated)-{(0,2)}
        assert closed['routes'][0]==[[0,0,0]]
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        page.click('#pathsTab')
        page.click('#links')
        page.check('#link-2')
        page.click('#preview')
        page.mouse.click(*screen(100,90))
        with page.expect_response('**/preview-path') as restored:
            page.mouse.click(*screen(260,90))
        assert restored.value.json()['path']==expected
        page.click('#save')
        page.wait_for_selector('#status:text("Guardado.")')
        assert json.loads(source.read_bytes())==updated
        page.click('#vertices')
        page.fill('#vertex2-0','144')
        page.click('#undo')
        assert page.input_value('#vertex2-0')=='145'
        page.locator('#areas button').nth(4).click()
        page.click('#addArea')
        page.mouse.click(*screen(312,73))
        page.mouse.click(*screen(280,55))
        page.wait_for_selector('#link-4')
        assert page.locator('#areas button').count()==6
        page.check('#link-4')
        page.click('#vertices')
        page.fill('#vertex0-0','278')
        page.click('#preview')
        page.mouse.click(*screen(155,105))
        with page.expect_response('**/preview-path') as extended:
            page.mouse.click(*screen(300,65))
        path=extended.value.json()
        assert path['areas']==[0,2,1,4,5] and path['path'][-1]==[300,65],path
        assert json.loads(source.read_bytes())==updated
        page.screenshot(path=root/'build/editor-zona-nueva.png',full_page=True)
        page.click('#save')
        page.wait_for_selector('#status:text("Guardado.")')
        extended=json.loads(source.read_bytes())
        assert extended['areas'][:5]==updated['areas']
        assert extended['areas'][5]==dict(corners=[[278,55],*rectangle[1:]],flags=0,depth=1,scale=32768)
        assert direct_links(extended)==direct_links(updated)|{(4,5)}
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        page.click('#pathsTab')
        page.locator('#areas button').nth(5).click()
        assert page.input_value('#vertex0-0')=='278'
        page.click('#addArea')
        page.mouse.click(*screen(278,55))
        page.mouse.click(*screen(239,34))
        page.wait_for_selector('#link-5')
        page.click('#undo')
        assert page.locator('#areas button').count()==6
        page.set_viewport_size({'width':375,'height':780})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth') and not errors,errors
        page.fill('#vertex2-0','146')
        source.write_bytes(source.read_bytes()+b' ')
        page.click('#save')
        page.wait_for_selector('#status:text("archivo cambió")')
        browser.close()
        http.shutdown()
    subprocess.run([sys.executable,'tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    header=temp/'recursos.hpp'
    assert '{{195,106},{195,106},{145,104},{145,104}}' in header.read_text('utf8')
    assert old==(root/'game/rooms/0038.json').read_bytes()
    if '--cxx' in sys.argv:
        dest=root/'build/prueba-caminos'
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(header,dest/'recursos.hpp')
    print('OK mapas, vértices, prueba de ruta, validación, guardado y compilación')
