"""Comprueba el editor en copias temporales. No altera los guiones del juego."""
import sys,json,shutil,tempfile,threading
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,books
with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    folder=Path(name)/"dialogues"
    folder.mkdir()
    for book in books:
        if book in ('duelos','creditos'):shutil.copy(root/f'game/{book}.json',folder.parent)
        else:shutil.copy(root/f'game/dialogues/{book}.json',folder)
    with server(0,folder,folder/'backups') as http:
        threading.Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1220,'height':870})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(5000)
        page.goto(http.origin)
        page.wait_for_selector('#p0')
        page.wait_for_function('document.querySelector("canvas").getContext("2d").getImageData(20,30,1,1).data[3]>0')
        page.screenshot(path=root/'build/editor.png')
        book=folder/'taberna.json'
        old=book.read_bytes()
        page.fill('#query','forastero')
        page.locator('#list button').first.click()
        page.fill('#p0','¡Hola, Mêlée!')
        page.locator('.page button').last.click()
        page.click('#add')
        assert page.is_disabled('#save')
        page.fill('#p1','Otra página.')
        page.click('#save')
        page.wait_for_selector('#status:text("Guardado.")')
        assert json.loads(book.read_bytes())['stranger']==['¡Hola, Mêlée!','Otra página.']
        assert next((folder/'backups').glob('taberna*.json')).read_bytes()==old
        page.reload()
        page.wait_for_selector('#p1')
        assert page.input_value('#p0')=='¡Hola, Mêlée!'
        for bookname in ['vigia','mirador','barco','escondrijo','vudu','meathook','stan','zarpar','camarote','sopa','playa','respuestas','callejon','astillero','boda','desenlace','creditos','grog','circo','vendedor','bosque','tienda','tesoro','puente','esgrima','duelos','carla','mansion','despacho','carcel','gobernadora','muelle','gimnasio']:
            page.select_option('#book',bookname)
            page.wait_for_selector(f'#path:text("{bookname}.json")')
            if bookname in ('zarpar','camarote'):
                scenes=[('welcome','0083'),('sailing','0087')] if bookname=='zarpar' else [('first','0019'),('lost','0007'),('flag','0017'),('wine','0008'),('sick','0009'),('cereal','0014'),('recipe','0084')]
                for key,room in scenes:
                    page.locator('#list').get_by_text(key,exact=True).click()
                    page.wait_for_function("room=>back.complete && back.naturalWidth>=320 && back.src.endsWith('/'+room+'.png')",arg=room,timeout=5000)
                if bookname=='camarote':
                    page.wait_for_function('canvas.height===200')
                    assert page.is_disabled('#add') and page.locator('#pages textarea').count()==16
                    assert 'Ración' in page.input_value('#p18')
                    import base64
                    png=page.locator('canvas').evaluate("c=>c.toDataURL().split(',')[1]")
                    (root/'build/editor-receta.png').write_bytes(base64.b64decode(png))
            if bookname=='respuestas':
                assert page.locator('#list button').count()==len(json.loads((folder/'respuestas.json').read_bytes()))
                for cue,scene in [('parrot','0037'),('reach','0020'),('open','0034')]:
                    page.get_by_text(cue,exact=True).first.click()
                    assert page.input_value('#scene')==scene
            if bookname=='callejon':
                assert page.is_disabled('#add')
                for entry,room in [('meet017A','0032'),('call00DD','0034')]:
                    page.locator('#list').get_by_text(entry,exact=True).click()
                    page.wait_for_function("room=>back.complete && back.naturalWidth>=320 && back.src.endsWith('/'+room+'.png')",arg=room)
            if bookname=='playa':
                page.locator('#list').get_by_text('mazeReactions',exact=True).click()
                assert page.is_disabled('#add') and page.locator('#pages textarea').count()==26
                assert page.locator('#pages button').last.is_disabled()
                page.fill('#p25','Otra respuesta final.')
                page.click('#save')
                page.wait_for_selector('#status:text("Guardado.")')
                assert json.loads((folder/'playa.json').read_bytes())['mazeReactions'][25]=='Otra respuesta final.'
                page.locator('#list').get_by_text('beachVisit0',exact=True).click()
                page.wait_for_function("back.complete && back.naturalWidth===640 && back.src.endsWith('/0020.png')")
                assert page.is_disabled('#add') and page.locator('#pages textarea').count()==5
                page.locator('#list').get_by_text('beachNotice',exact=True).click()
                assert page.locator('#pages textarea').count()==4
                page.locator('#list').get_by_text('crack256',exact=True).click()
                page.wait_for_function("back.complete && back.naturalWidth===320 && back.src.endsWith('/0018.png')")
                page.locator('#list').get_by_text('monkeyHappy',exact=True).click()
                page.wait_for_function("back.complete && back.naturalWidth===320 && back.src.endsWith('/0021.png')")
                for key,room in [('rubberTree','0011'),('terraceArt','0016'),('pondBody','0040'),('rockFirst','0015'),('bottleOpen','0001'),('crack842','0080'),('villageIntro1','0025'),('hutBoard','0027'),('plazaNose','0012'),('sanctuarySmall','0069'),('hallMushrooms','0065'),('mazeCave','0039'),('ghostIntro','0077'),('returnGhost0024','0070'),('returnRoot025B','0025'),('brig749','0071'),('captainRoom201','0072'),('ratCellar766','0074'),('crewJug','0073'),('hullHatch','0075'),('nav025B','0086'),('ghostShip','0070')]:
                    page.locator('#list').get_by_text(key,exact=True).click()
                    page.wait_for_function("room=>back.complete && back.naturalWidth>=320 && back.src.endsWith('/'+room+'.png')",arg=room)
            if bookname=='sopa':
                for key,room in [('barrels','0008'),('dirty','0014'),('faint','0087'),('land','0019')]:
                    page.locator('#list').get_by_text(key,exact=True).click()
                    page.wait_for_function("room=>back.complete && back.naturalWidth>=320 && back.src.endsWith('/'+room+'.png')",arg=room)
            if bookname=='bosque':
                page.wait_for_function("document.querySelector('#scene').value==='forest-220' && back.complete && back.src.startsWith('data:')")
                page.select_option('#scene','forest-215')
                page.wait_for_function("rendered.has('forest-215')")
                page.select_option('#scene','forest-209')
                page.wait_for_function("rendered.has('forest-209')")
            path=(folder.parent if bookname in ('duelos','creditos') else folder)/(bookname+'.json')
            if bookname in ('astillero','boda','desenlace','creditos'):
                scenes={'astillero':[('readCard','0059')],
                        'boda':[('pier003A','0083'),('guest0013','0035'),('away002C','0034'),('church004A','0078'),('altar003E','0045')],
                        'desenlace':[('duel0907','0045'),('yard0072','0059'),('air0056','0085'),('hermit016A','0020'),('end003C','0089')],
                        'creditos':[('1','0089'),('16','0089'),('2','0089')]}
                for entry,room in scenes[bookname]:
                    page.locator('#list').get_by_text(entry,exact=True).click()
                    page.wait_for_function("room=>back.complete && back.naturalWidth>=320 && back.src.endsWith('/'+room+'.png')",arg=room)
                if bookname!='astillero':
                    assert page.is_disabled('#add') and page.locator('.page button').first.is_disabled()
                if bookname=='creditos':
                    before=json.loads(path.read_bytes())
                    assert page.evaluate('canvas.height===200 && ctx.getImageData(0,0,320,200).data.some((v,i)=>i%4!==3 && v>0)')
                    page.locator('canvas').screenshot(path=root/'build/editor-creditos.png')
                    page.fill('#ticks','0')
                    assert page.is_disabled('#save')
                    page.fill('#ticks','180')
                    assert page.inner_text('#seconds')=='6 s'
                    page.fill('#creditY','200')
                    assert page.is_disabled('#save')
                    page.fill('#creditY','106')
                    page.select_option('#creditInk','14')
                    page.click('#undo')
                    assert page.input_value('#ticks')=='120' and page.input_value('#creditY')=='90'
                    assert page.input_value('#creditInk')=='13' and page.is_disabled('#save')
                    page.fill('#p0','Dos\nlíneas')
                    assert page.is_disabled('#save')
                    for invalid in [['Texto']*(len(before[1]['lines'])+1), ['Dos\nlíneas']*len(before[1]['lines'])]:
                        response=page.request.post(http.origin+'/save',headers={'Origin':http.origin},data={
                            'book':bookname,'key':'2','pages':invalid,'revision':page.evaluate('source.revision')})
                        assert response.status==400 and json.loads(path.read_bytes())==before
                    for ticks,layout in [(0,[[10,2]]),(1,[]),(20,[[200,2]]),(False,[[30,5]]),(60,[[30,256]])]:
                        response=page.request.post(http.origin+'/save',headers={'Origin':http.origin},data={
                            'book':bookname,'key':'2','pages':['Prueba'],'revision':page.evaluate('source.revision'),
                            'card':dict(ticks=ticks,layout=layout)})
                        assert response.status==400 and json.loads(path.read_bytes())==before
            if bookname=='esgrima':
                page.get_by_text('dare',exact=True).click()
                page.wait_for_function("back.complete && back.src.endsWith('/0062.png') && portrait.naturalWidth===88")
                assert page.input_value('#scene')=='0062'
                def face():
                    return page.evaluate("Array.from(ctx.getImageData(187,46,74,63).data)")
                before=face()
                page.get_by_text('denied',exact=True).click()
                assert face()!=before
                page.get_by_text('speak',exact=True).click()
                assert page.input_value('#scene')=='0044'
            if bookname=='vudu':
                assert page.input_value('#scene')=='0029'
                page.get_by_text('bothWays',exact=True).click()
                page.wait_for_function("back.complete && back.src.endsWith('/0048.png')")
                page.get_by_text('shoreCable1',exact=True).click()
                assert page.input_value('#scene')=='0048'
                page.get_by_text('streetClock2',exact=True).click()
                assert page.input_value('#scene')=='0035'
            if bookname=='zarpar':
                page.get_by_text('warranty',exact=True).click()
                page.wait_for_function("back.complete && back.src.endsWith('/0083.png') && back.naturalWidth>0")
                assert 'garantía' in page.input_value('#p0')
            if bookname=='stan':
                page.get_by_text('storeCredit',exact=True).click()
                page.wait_for_function("back.complete && back.src.endsWith('/0059.png') && back.naturalWidth>0")
                assert 'tendero' in page.input_value('#p0')
            if bookname=='meathook':
                assert page.input_value('#scene')=='0037'
            if bookname=='grog':
                assert page.input_value('#scene')=='0028'
                for key,room in [('barrel','0041'),('free','0031')]:
                    page.get_by_text(key,exact=True).click()
                    page.wait_for_function(f"back.complete && back.src.endsWith('/{room}.png')")
            if bookname=='escondrijo':
                assert page.input_value('#scene')=='0070'
                page.get_by_text('3',exact=True).first.click()
                page.wait_for_function("back.complete && back.src.endsWith('/0072.png')")
            if bookname=='muelle':
                assert page.input_value('#scene')=='0053'
                for key,room in [('air','0042'),('alive','0083'),('look586','0042')]:
                    page.get_by_text(key,exact=True).click()
                    page.wait_for_function(f"back.complete && back.src.endsWith('/{room}.png')")
            if bookname=='gobernadora':
                assert page.input_value('#scene')=='0053'
                page.get_by_text('sweet',exact=True).click()
                page.wait_for_function("smile.naturalWidth===96 && back.complete && back.src.endsWith('/0023.png')")
                eyes=page.evaluate("Array.from(ctx.getImageData(56,40,96,80).data)")
                page.get_by_text('museumEcho',exact=True).click()
                assert page.evaluate("Array.from(ctx.getImageData(56,40,96,80).data)")!=eyes
                page.get_by_text('regret',exact=True).click()
                assert page.input_value('#scene')=='0053'
            if bookname=='carcel':
                assert page.input_value('#scene')=='0031'
                page.get_by_text('shred',exact=True).click()
                assert page.input_value('#scene')=='0053' and page.is_disabled('#add')
                page.get_by_text('fresh',exact=True).click()
                assert page.input_value('#scene')=='0031'
            if bookname=='despacho':
                page.get_by_text('useTool',exact=True).click()
                assert page.input_value('#scene')=='0053' and page.is_disabled('#add')
                assert page.input_value('#p2')=='en tremendo y peligroso yak'
                page.wait_for_function("hole.naturalWidth===72 && back.complete && back.src.endsWith('/0053.png')")
                page.focus('#p0')
                first=page.evaluate("Array.from(ctx.getImageData(0,122,320,22).data)")
                page.focus('#p2')
                assert page.evaluate("Array.from(ctx.getImageData(0,122,320,22).data)")!=first
                assert page.locator('textarea').count()==3
            if bookname=='mansion':
                page.get_by_text('notice',exact=True).click()
                page.wait_for_function("notice.naturalWidth===192 && back.complete && back.src.endsWith('/0036.png')")
                assert page.is_disabled('#add')
                assert page.evaluate("ctx.getImageData(61,14,1,1).data[0]")>220
                page.get_by_text('vase',exact=True).click()
                assert page.input_value('#scene')=='0053'
            if bookname=='carla':
                assert page.input_value('#scene')=='0061'
                page.get_by_text('proof',exact=True).click()
                assert page.input_value('#scene')=='0044'
                page.wait_for_function("back.complete && back.src.endsWith('/0044.png') && back.naturalWidth===320")
            if bookname=='duelos':
                assert page.is_disabled('#add')
                assert page.locator('#list button').count()==58
                page.fill('#query','granjero')
                page.get_by_text('granjero · Respuesta',exact=True).click()
                assert 'vaca' in page.input_value('#p0')
            page.fill('#p0','Prueba de edición.\nSegunda línea.' if bookname=='gimnasio' else 'Prueba de edición.')
            page.keyboard.press('Control+s')
            page.wait_for_selector('#status:text("Guardado.")')
            assert 'Prueba de edición.' in path.read_text('utf8')
            if bookname=='creditos':
                before[1]['lines'][0][2]='Prueba de edición.'
                assert json.loads(path.read_bytes())==before
            if bookname=='duelos':
                group=json.loads(path.read_text('utf8'))['pairs']['granjero']
                assert group['reply']==['Prueba de edición.'] and 'granjero' in group['pirate'][0]
            if bookname=='gimnasio':
                assert json.loads(path.read_text('utf8'))['sign'][0].endswith('\nSegunda línea.')
        page.set_viewport_size({'width':390,'height':844})
        page.screenshot(path=root/'build/editor-movil.png')
        assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
        other=path.read_bytes()+b'\n'
        path.write_bytes(other)
        page.fill('#p0','Cambio simultáneo')
        page.click('#save')
        page.wait_for_selector('#status:text("El archivo cambió")')
        assert path.read_bytes()==other and not errors,errors
        browser.close()
        http.shutdown()
        print('OK editor')
