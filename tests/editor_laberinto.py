"""Comprueba la composición y el guardado sobre una copia aislada."""
import json,shutil,subprocess,sys,tempfile,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,room_ids
from editor import laberinto
from copy import deepcopy
def reference(rooms):
    room=json.loads((rooms/'0039.json').read_bytes())
    layouts=laberinto.read_layouts(rooms)[3]
    rows=[]
    for pair in laberinto.combinations(layouts):
        variant=deepcopy(room)
        laberinto.rebuild(variant,layouts,pair)
        for i,a in enumerate(variant['areas']):
            row=pair+[i,a['flags']]+[v for route in variant['routes'][i] for v in route]
            rows.append(' '.join(map(str,row)))
    return ('\n'.join(rows)+'\n').encode()
with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)
    rooms=temp/'game/rooms'

    source=rooms/'laberinto.json'
    old=source.read_bytes()
    scene=json.loads((rooms/'0039.json').read_bytes())
    with server(0,temp/'game/dialogues',temp/'copies') as http:
        threading.Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1220,'height':870})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(10000)
        page.goto(http.origin+'/salas')
        page.wait_for_selector('#path:text("0038.json")')
        def open_layers():
            page.select_option('#room','0039')
            page.wait_for_selector('#path:text("0039.json")')
            page.click('#layersTab')
            assert page.input_value('#pair')=='1-11'
        open_layers()
        pairs=laberinto.combinations(json.loads(old))
        assert len(pairs)==30 and page.locator('#pair option').count()==31
        for a,b in pairs:
            page.select_option('#pair',f'{a}-{b}')
            assert page.locator('#layers button').count()==sum(len(json.loads(old)[p-1]['layers']) for p in (a,b))
        page.select_option('#pair','1-12')
        page.locator('#layers button').filter(has_text='corazón 529').click()
        assert 'Destino (415, 58)' in page.inner_text('#layerInfo')
        page.fill('#layerX','393')
        assert 'Destino (416, 58)' in page.inner_text('#layerInfo')
        page.click('#undo')
        page.select_option('#pair','1-11')
        page.locator('#layers button').filter(has_text='ojos 531').click()
        assert 'punto pulsado' in page.inner_text('#layerInfo')
        page.locator('#layers button').nth(7).click()
        assert page.input_value('#layerX')=='136'
        assert page.evaluate('''()=>{
            const img=maze.tiles.get(509),c=document.createElement("canvas")
            c.width=img.width;c.height=img.height
            const ref=c.getContext("2d");ref.drawImage(img,0,0)
            const a=ctx.getImageData(137,9,40,30).data,b=ref.getImageData(1,1,40,30).data
            return a.every((v,i)=>v===b[i])&&new Set(a).size>3
        }''')
        page.screenshot(path=root/'build/editor-laberinto.png')
        page.fill('#layerX','420')
        with page.expect_response('**/save-layer') as bad:
            page.click('#save')
        assert bad.value.status==400 and source.read_bytes()==old
        page.click('#undo')
        box=page.locator('#map').bounding_box()
        def screen(x,y):
            return (box['x']+(x+.5)*box['width']/scene['width'],box['y']+(y+.5)*box['height']/scene['height'])
        page.mouse.move(*screen(144,18))
        page.mouse.down()
        page.mouse.move(*screen(145,18))
        page.mouse.up()
        assert page.input_value('#layerX')=='137'
        with page.expect_response('**/save-layer') as saved:
            page.keyboard.press('Control+s')
        page.wait_for_selector('#status:text("Guardado.")')
        def post(endpoint,data):
            return page.request.post(http.origin+endpoint,headers={'Origin':http.origin},data=data)
        assert post('/save-layer',saved.value.request.post_data_json).status==409
        expected=json.loads(old)
        expected[0]['layers'][7][1]=137
        assert json.loads(source.read_bytes())==expected
        assert next((temp/'copies').glob('laberinto-*.json')).read_bytes()==old
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        open_layers()
        page.locator('#layers button').nth(7).click()
        assert page.input_value('#layerX')=='137'
        page.click('#pathsTab')
        page.click('#preview')
        page.mouse.click(*screen(43,114))
        with page.expect_response('**/preview-path') as route:
            page.mouse.click(*screen(120,120))
        assert route.value.json()['areas']==[0,3,5]
        request=route.value.request.post_data_json
        assert request['pair']==[1,11]
        assert post('/preview-path',dict(request,pair=[1,10])).status==400
        assert json.loads((rooms/'0039.json').read_bytes())==scene
        # La edición de dos zonas comparte un vértice, pero no debe guardar
        # el estado de bloqueo ni las rutas temporales de la combinación.
        for shape in request['shapes']:
            for point in shape:
                if point==[64,106]:point[0]+=1
        static=deepcopy(scene)
        for area,shape in zip(static['areas'],request['shapes']):area['corners']=shape
        result=post('/save-paths',request)
        assert result.status==200 and result.json()['changed']==[5,7]
        assert json.loads((rooms/'0039.json').read_bytes())==static
        (rooms/'0039.json').write_bytes((root/'game/rooms/0039.json').read_bytes())
        page.click('#objectsTab')
        page.click('#layersTab')
        page.set_viewport_size({'width':375,'height':780})
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        page.select_option('#room','0038')
        page.wait_for_selector('#path:text("0038.json")')
        assert page.is_hidden('#layersTab') and page.is_hidden('#pair') and not errors,errors
        browser.close()
        http.shutdown()
    if '--cxx' in sys.argv:
        dest=root/'build/prueba-laberinto'
        dest.mkdir(parents=True,exist_ok=True)
        subprocess.run([sys.executable,'tools/recursos.py',str(dest/'recursos.hpp')],cwd=temp,check=True)
        (dest/'expected.txt').write_bytes(reference(rooms))
    print('OK 30 combinaciones, imagen, puerta, copia, conflicto y caminos')
