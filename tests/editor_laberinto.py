"""Comprueba la composición y el guardado sobre una copia aislada."""
import json,shutil,subprocess,sys,tempfile,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,room_ids
from editor import laberinto,caminos
from copy import deepcopy
SCRIPT_SEED=[0xa943de35,0x37a9ed27]
LEGACY_SEED=7193
def reference(rooms,cross=False,guide=False):
    room=json.loads((rooms/'0039.json').read_bytes())
    layouts=laberinto.read_layouts(rooms)[3]
    rows=[]
    for pair in laberinto.combinations(layouts):
        variant=deepcopy(room)
        laberinto.rebuild(variant,layouts,pair)
        for start,end in (([43,114],[120,120]),([35,111],[611,113]),([611,113],[35,111])):
            try:
                path=caminos.preview(variant,[start,end])['path']
            except caminos.PathError:
                continue
            frames=caminos.walk_frames(variant,path)
            for x,y,facing,scale in frames[1:]:
                rows.append(f'paso {pair[0]} {pair[1]} {x} {y} {facing} {scale}')
        for i,a in enumerate(variant['areas']):
            row=pair+[i,a['flags']]+[v for route in variant['routes'][i] for v in route]
            rows.append(' '.join(map(str,row)))
        if cross:
            cases=([[43,114],[319,117]],[[600,110],[320,117]],[[43,114],[319,53]],[[600,110],[320,53]])
            for generator,start_seed in (('script',SCRIPT_SEED),('legacy',LEGACY_SEED)):
                for n,points in enumerate(cases):
                    try:
                        result=laberinto.crossing_preview(variant,layouts,pair,points,start_seed,guide)
                    except caminos.PathError:
                        continue
                    frames=result['frames']
                    initial_seed=result['initialSeed']
                    for i,frame in enumerate(frames[1:],1):
                        end=i==len(frames)-1
                        pieces=result['nextPair'] if end else pair
                        seed=result['seed'] if end else initial_seed
                        values=pair+[n]+frame+pieces+([seed] if generator=='legacy' else seed)
                        if guide:values+=result['guideFrames'][i]
                        rows.append(f'cruce {generator} '+' '.join(str(int(v)) for v in values))
    return ('\n'.join(rows)+'\n').encode()
with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py','validar_inicio.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)
    rooms=temp/'game/rooms'

    source=rooms/'laberinto.json'
    old=source.read_bytes()
    scene=json.loads((rooms/'0039.json').read_bytes())
    # LS 207. Coordenadas de las piezas originales antes de editar la sala.
    layouts=laberinto.read_layouts(rooms)[3]
    # LS 206 salta el filtro de entrada para la cueva fija.
    for pair in ([4,14],[8,14]):
        variant=deepcopy(scene)
        laberinto.rebuild(variant,layouts,pair)
        doors=list(laberinto._doors(variant,layouts,pair,1))
        lower=next(o for o in doors if o['id']==906)
        assert laberinto._reachable(variant,lower,1,[585,53])
        for start,expected_seed in ((SCRIPT_SEED,[905414852,4197935314]),(LEGACY_SEED,1912609246)):
            seed,goal=laberinto._guide(variant,doors,1,[585,53],538,start)
            assert goal['id']==538 and seed==expected_seed
            assert laberinto._direction(variant,goal,1,[585,53])==1
    for pair,target,cases in [
        ([1,12],510,[(517,53,3),(517,55,3),(516,53,1),(422,53,2)]),
        ([3,11],538,[(587,53,1),(599,53,1),(600,53,2),(611,53,2)]),
    ]:
        variant=deepcopy(scene)
        laberinto.rebuild(variant,layouts,pair)
        door=next(o for o in laberinto._doors(variant,layouts,pair,1) if o['id']==target)
        for x,y,direction in cases:
            assert laberinto._direction(variant,door,1,[x,y])==direction,(pair,x,y)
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
        # La puerta puede quedar detrás del fondo. La pieza este no se toca.
        assert page.is_enabled('#backwardLayer')
        for _ in range(7):page.click('#backwardLayer')
        assert page.is_disabled('#backwardLayer') and page.is_enabled('#save')
        assert page.locator('#layers button').first.get_attribute('aria-current')=='true'
        assert json.loads(source.read_bytes())==expected
        page.click('#undo')
        assert page.is_disabled('#save')
        page.click('#forwardLayer');page.click('#forwardLayer')
        assert page.is_disabled('#forwardLayer')
        page.fill('#layerX','138')
        with page.expect_response('**/save-layer') as reorder:
            page.click('#save')
        assert reorder.value.ok,reorder.value.text()
        page.wait_for_selector('#status:text("Guardado.")')
        ordered=deepcopy(expected)
        layers=ordered[0]['layers']
        layers.append(layers.pop(7))
        layers[-1][1]=138
        assert json.loads(source.read_bytes())==ordered
        assert page.locator('#layers button').nth(9).get_attribute('aria-current')=='true'
        payload=dict(reorder.value.request.post_data_json,layoutRevision=reorder.value.json()['revision'],slot=9)
        for invalid in (-1,10,True,'0',None):
            assert post('/save-layer',dict(payload,target=invalid)).status==400
        assert json.loads(source.read_bytes())==ordered
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        open_layers()
        page.locator('#layers button').nth(9).click()
        assert page.input_value('#layerX')=='138' and page.is_disabled('#forwardLayer')
        page.click('#backwardLayer');page.click('#backwardLayer')
        page.fill('#layerX','137')
        with page.expect_response('**/save-layer') as restored:
            page.click('#save')
        assert restored.value.ok and json.loads(source.read_bytes())==expected
        page.click('#pathsTab')
        page.click('#preview')
        box=page.locator('#map').bounding_box()
        page.mouse.click(*screen(43,114))
        with page.expect_response('**/preview-path') as route:
            page.mouse.click(*screen(120,120))
        assert route.value.json()['areas']==[0,3,5]
        frames=route.value.json()['frames']
        assert frames[0]==[43,114,1,243] and frames[-1]==[120,116,1,245] and len(frames)==12
        page.wait_for_selector('#walkPlay:text("Repetir")')
        assert page.input_value('#walkTime')=='11'
        def actor_pixels():
            return page.evaluate('''() => {
                const before=walkPreview.backdrop.getContext('2d').getImageData(0,0,map.width,map.height).data
                const after=ctx.getImageData(0,0,map.width,map.height).data
                const xs=[]
                for(let i=0;i<after.length;i+=4)
                    if(after[i]!==before[i]||after[i+1]!==before[i+1]||after[i+2]!==before[i+2])xs.push((i/4)%map.width)
                return [Math.min(...xs),Math.max(...xs),xs.length]
            }''')
        left,right,pixels=actor_pixels()
        assert 85<left<120<right<160 and pixels>60,(left,right,pixels)
        page.focus('#walkTime')
        page.keyboard.press('Home')
        left,right,pixels=actor_pixels()
        assert 0<left<43<right<80 and pixels>60,(left,right,pixels)
        page.click('#walkPlay')
        page.wait_for_selector('#walkPlay:text("Repetir")')
        assert page.input_value('#walkTime')=='11' and page.is_disabled('#save')
        page.screenshot(path=root/'build/editor-recorrido.png')
        for generator,start_seed,end_seed in (('script',SCRIPT_SEED,[3622033064,2340757027]),
                                              ('legacy',LEGACY_SEED,2540484517)):
            page.click('#crossing')
            assert page.is_hidden('#walkTools') and page.is_disabled('#lowerPass')
            if generator=='legacy':
                page.select_option('#crossGenerator','legacy')
            assert page.input_value('#crossGenerator')==generator
            assert page.is_visible('#crossSeed')==(generator=='legacy')
            for selector in ('#crossSeedFirst','#crossSeedSecond'):
                assert page.is_visible(selector)==(generator=='script')
            box=page.locator('#map').bounding_box()
            page.mouse.click(*screen(600,110))
            with page.expect_response('**/preview-path') as crossing:
                page.click('#lowerPass')
            assert crossing.value.ok,crossing.value.text()
            result=crossing.value.json()
            assert crossing.value.request.post_data_json['seed']==start_seed
            assert result['initialSeed']==start_seed and result['nextTarget']==906
            assert result['nextPair']==[1,12] and result['seed']==end_seed
            assert result['frames'][-1]==[315,110,0,238,0,120,False]
            assert [f[4] for f in result['frames'][-121:]]==[x for x in range(312,-1,-8) for _ in range(3)]+[0]
            page.wait_for_selector('#walkPlay:text("Repetir")')
            assert page.inner_text('#cameraReadout')=='Cámara 0 · Oeste 1 · Este 12'
            page.focus('#walkTime')
            for _ in range(61):page.keyboard.press('ArrowLeft')
            assert page.inner_text('#cameraReadout')=='Cámara 160 · Oeste 1 · Este 11'
            assert page.is_disabled('#continueCross')
            if generator=='script':page.screenshot(path=root/'build/editor-cruce.png')
            page.keyboard.press('End')
            page.click('#continueCross')
            assert page.evaluate('paths.points')==[[315,110]] and page.is_disabled('#save')
            assert page.input_value('#pair')=='1-12' and page.input_value('#crossGenerator')==generator
            if generator=='script':
                assert [int(page.input_value(key)) for key in ('#crossSeedFirst','#crossSeedSecond')]==end_seed
                page.select_option('#pair','1-11')
            else:
                assert int(page.input_value('#crossSeed'))==end_seed
        payload=crossing.value.request.post_data_json
        default=post('/preview-path',{key:value for key,value in payload.items() if key!='seed'})
        assert default.ok and default.json()['initialSeed']==SCRIPT_SEED
        zero=post('/preview-path',dict(payload,seed=0))
        assert zero.ok and zero.json()['initialSeed']==0
        for invalid in (-1,4294967296,True,None,[],[1],[1,2,3],[True,1],[1,False],[0,1],[1,0],
                        [2147483648,1],[1,2147483648],[-1,2],[1,4294967296]):
            assert post('/preview-path',dict(payload,seed=invalid)).status==400
        assert post('/preview-path',dict(payload,points=[[43,114],[320,117]])).status==400
        assert post('/preview-path',dict(payload,pair=None)).status==400
        assert json.loads(source.read_bytes())==expected
        page.select_option('#pair','1-11')
        assert page.is_hidden('#cameraPreview')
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
        assert page.is_hidden('#walkTools') and page.evaluate('walkPreview.frames===null')
        page.click('#layersTab')
        # Cada lado del grupo 0 necesita al menos dos alternativas para el sorteo.
        original=source.read_bytes()
        edit=dict(room='0039',revision=request['revision'],layoutRevision=request['layoutRevision'],
                  piece=11,group=1,action='group')
        assert post('/save-piece',edit).status==400
        assert source.read_bytes()==original
        def piece_action(pair,number,group,action):
            page.select_option('#pair',pair)
            page.locator('#layers button').filter(has_text=f' {number} ·').first.click()
            page.select_option('#pieceGroup',str(group))
            with page.expect_response('**/save-piece') as event:
                page.click('#clonePiece' if action=='clone' else '#applyGroup')
            response=event.value
            assert response.ok,response.text()
            payload=response.request.post_data_json
            assert (payload['piece'],payload['group'],payload['action'])==(number,group,action)
            assert post('/save-piece',payload).status==409
            data=response.json()
            assert json.loads(source.read_bytes())==data['layouts']
            assert data['layouts'][:18]==expected
            assert data['pairs']==laberinto.combinations(data['layouts'])
            page.wait_for_function('n=>document.querySelector("#pair").options.length===n',arg=len(data['pairs'])+1)
            return data
        west=piece_action('1-11',1,0,'clone')
        assert west['piece']==19 and west['layouts'][18]==dict(expected[0],east=False)
        east=piece_action('1-11',11,0,'clone')
        assert east['piece']==20 and east['layouts'][19]==dict(expected[10],east=True)
        assert [19,20] in east['pairs'] and len(east['pairs'])==36
        west=piece_action('19-20',19,1,'group')
        assert [19,20] not in west['pairs'] and [19,13] in west['pairs']
        east=piece_action('1-20',20,1,'group')
        assert east['layouts'][18:]==[dict(expected[0],east=False,group=1),dict(expected[10],east=True,group=1)]
        assert [19,20] in east['pairs'] and [4,20] in east['pairs'] and len(east['pairs'])==40
        original=source.read_bytes()
        for action in ('clone','group'):
            for group in (-1,3,True,'0'):
                rejected=dict(edit,piece=19,group=group,action=action,layoutRevision=east['revision'])
                assert post('/save-piece',rejected).status==400
                assert source.read_bytes()==original
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        open_layers()
        page.select_option('#pair','19-20')
        for label in ('Oeste 19','Este 20'):
            page.locator('#layers button').filter(has_text=label).first.click()
            assert page.input_value('#pieceGroup')=='1'
        page.locator('#layers button').filter(has_text='Oeste 19 · Puerta 509').click()
        for x in (138,137):
            page.fill('#layerX',str(x))
            assert page.is_disabled('#clonePiece')
            with page.expect_response('**/save-layer') as moved:
                page.click('#save')
            assert moved.value.ok,moved.value.text()
            page.wait_for_selector('#status:text("Guardado.")')
            current=json.loads(source.read_bytes())
            assert current[:18]==expected and current[18]['layers'][7][1]==x
        page.click('#pathsTab')
        page.click('#preview')
        box=page.locator('#map').bounding_box()
        page.mouse.click(*screen(43,114))
        with page.expect_response('**/preview-path') as copied:
            page.mouse.click(*screen(120,120))
        assert copied.value.request.post_data_json['pair']==[19,20]
        assert copied.value.json()['areas']==[0,3,5]
        for invalid in ([20,19],[19,11],[1,20]):
            assert post('/preview-path',dict(copied.value.request.post_data_json,pair=invalid)).status==400
        assert json.loads((rooms/'0039.json').read_bytes())==scene
        page.click('#layersTab')
        # Editar las capas de una copia y comprobar las otras combinaciones.
        page.select_option('#pair','1-11')
        before=json.loads(source.read_bytes())
        assert page.locator('#newLayer option').count()==49
        page.select_option('#newLayer','517')
        assert page.is_enabled('#save') and page.is_disabled('#clonePiece')
        page.fill('#layerX','8')
        page.click('#undo')
        assert page.input_value('#newLayer')=='' and page.is_disabled('#save')
        assert json.loads(source.read_bytes())==before
        page.select_option('#newLayer','517')
        page.fill('#layerX','8')
        with page.expect_response('**/save-piece') as added:
            page.click('#save')
        assert added.value.ok,added.value.text()
        page.wait_for_selector('#status:text("Capa añadida")')
        assert json.loads(source.read_bytes())[0]['layers']==before[0]['layers']+[[517,8,0]]
        assert post('/save-piece',added.value.request.post_data_json).status==409
        page.once('dialog',lambda dialog:dialog.accept())
        with page.expect_response('**/save-piece') as removed:
            page.click('#removeLayer')
        assert removed.value.ok
        page.wait_for_selector('#status:text("Capa retirada")')
        assert json.loads(source.read_bytes())==before
        payload=dict(added.value.request.post_data_json,layoutRevision=removed.value.json()['revision'])
        for bad in [dict(object=507),dict(object=529),dict(object=999),dict(position=[640,0]),
                    dict(action='remove',slot=7),dict(action='remove',slot=-1),
                    dict(action='areas',areas=[True]),dict(action='areas',areas=[5,5]),
                    dict(action='areas',areas=[1,5]),dict(action='areas',areas=[60]),
                    dict(action='areas',areas=before[0]['areas']+[19]),
                    dict(action='areas',piece=11,areas=[i for i in before[10]['areas'] if i!=60])]:
            assert post('/save-piece',dict(payload,**bad)).status==400,bad
        assert json.loads(source.read_bytes())==before
        page.locator('#layers button').nth(7).click()
        assert page.is_disabled('#removeLayer')
        page.click('#areaSummary')
        def zone(n):return page.locator(f'#pieceAreas [data-area="{n}"]')
        zone(12).click()
        assert page.is_disabled('#layerX') and page.is_disabled('#newLayer')
        with page.expect_response('**/save-piece') as cut:
            page.click('#save')
        assert cut.value.status==400 and json.loads(source.read_bytes())==before
        page.click('#undo')
        zone(32).click()
        with page.expect_response('**/save-piece') as zones:
            page.keyboard.press('Control+s')
        assert zones.value.ok,zones.value.text()
        page.wait_for_selector('#status:text("Zonas guardadas")')
        changed=deepcopy(before)
        changed[0]['areas'].append(32)
        assert json.loads(source.read_bytes())==changed
        assert page.evaluate('maze.enabled.has(32)')
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        open_layers()
        page.click('#areaSummary')
        assert zone(32).get_attribute('aria-pressed')=='true'
        page.select_option('#pair','4-13')
        page.locator('#layers button').filter(has_text='Este 13').first.click()
        zone(41).click()
        with page.expect_response('**/save-piece') as isolated:
            page.click('#save')
        assert isolated.value.status==400 and '6 y 13' in isolated.value.json()['error']
        page.click('#undo')
        assert json.loads(source.read_bytes())==changed
        assert json.loads((rooms/'0039.json').read_bytes())==scene
        assert not errors,errors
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
        (dest/'cross-expected.txt').write_bytes(reference(rooms,True))
        (dest/'guide-expected.txt').write_bytes(reference(rooms,True,True))
    print('OK 30 combinaciones originales, 40 tras clonar y cambiar grupos, orden de capas, zonas, puertas, cámara y cambio de pieza con ambos generadores')
