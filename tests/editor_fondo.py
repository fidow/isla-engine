"""Prueba fondos RGB y planos de personajes y prepara tres salas para prueba_fondo.cpp."""
import base64,hashlib,io,shutil,subprocess,sys,tempfile,threading
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server,read_room

def encode(image,fmt='PNG',**opts):
    buffer=io.BytesIO()
    image.save(buffer,format=fmt,**opts)
    return buffer.getvalue()

def b64(data):
    return base64.b64encode(data).decode('ascii')

# El bit alto de x distingue los píxeles de las columnas 256 a 319.
image=Image.new('RGB',(320,144))
image.putdata([(x&255,y,(x+3*y+(x>>8))&255) for y in range(144) for x in range(320)])
assert image.getcolors(256) is None
png=encode(image)
digest=hashlib.sha256(png).hexdigest()
url='/room-background/'+digest+'.png'

with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    for folder in ('assets','game','editor'):
        shutil.copytree(root/folder,temp/folder)
    (temp/'tools').mkdir()
    for module in ('ramas.py','recursos.py','validar_inicio.py'):
        shutil.copyfile(root/'tools'/module,temp/'tools'/module)
    rooms=temp/'game/rooms'
    backgrounds=temp/'assets/backgrounds'
    custom=backgrounds/'custom'
    stored=custom/(digest+'.png')
    source,original,revision,_=read_room(rooms,'0038')
    template=backgrounds/'0038.png'
    old=template.read_bytes()
    with Image.open(template) as raw:
        reference=raw.convert('RGB')
    with server(0,temp/'game/dialogues',temp/'copies') as http:
        threading.Thread(target=http.serve_forever,daemon=True).start()
        browser=pw.chromium.launch()
        page=browser.new_page(viewport={'width':1220,'height':870})
        errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)))
        page.set_default_timeout(10000)
        def create(title):
            page.click('#newRoomButton')
            page.fill('#roomTitle',title)
            with page.expect_response('**/create-room') as created:
                page.click('#confirmRoom')
            assert created.value.ok,created.value.text()
            number=created.value.json()['id']
            page.wait_for_selector(f'#path:text("{number}.json")')
            assert page.is_visible('#backgroundTools')
            return read_room(rooms,number)
        def show(number):
            page.select_option('#room',number)
            page.wait_for_selector(f'#path:text("{number}.json")')
        def pixels(expected):
            # Franja superior sin las marcas de entrada ni las áreas transitables.
            actual=page.evaluate("Array.from(ctx.getImageData(0,0,320,16).data)")
            assert bytes(actual)==expected.crop((0,0,320,16)).convert('RGBA').tobytes()
        def post(data,status,origin=http.origin,endpoint='/room-background'):
            response=page.request.post(http.origin+endpoint,headers={'Origin':origin},data=data)
            assert response.status==status,(response.status,response.text())
            return response
        def masks(data,status):
            return post(data,status,endpoint='/room-masks')
        page.goto(http.origin+'/salas')
        page.wait_for_selector('#path:text("0038.json")')
        assert page.is_hidden('#backgroundTools')
        first,before,initial,data=create('Fondo RGB')
        assert data['background']=='0038' and 'customBackground' not in data
        depths=[area['depth'] for area in data['areas']]
        request=dict(room=first.stem,revision=initial,masks=[[[0,1]],[]],depths=depths)
        masks(request,400)
        masks(dict(request,room='0038',revision=revision),400)
        assert first.read_bytes()==before
        pixels(reference)
        assert page.is_disabled('#restoreBackground')
        payload=dict(room=first.stem,revision=initial,png=b64(png))
        post(payload,403,origin='https://example.org')
        post(dict(payload,room='0038',revision=revision),400)
        alpha=image.convert('RGBA')
        alpha.putpixel((319,143),(0,0,0,254))
        animated=encode(image,save_all=True,append_images=[Image.new('RGB',image.size)])
        previous=set(custom.glob('*.png'))
        for invalid in (False,'%%%','data:image/png;base64,'+b64(png),b64(b'no PNG'),
                        b64(encode(image,'JPEG')),b64(encode(image.crop((0,0,319,144)))),
                        b64(encode(alpha)),b64(animated),b64(png[:-1]),b64(png[:len(png)//2])):
            post(dict(payload,png=invalid),400)
            assert first.read_bytes()==before and set(custom.glob('*.png'))==previous
        with page.expect_response('**/room-background') as uploaded:
            page.set_input_files('#backgroundFile',dict(name='fondo.png',mimeType='image/png',buffer=png))
        response=uploaded.value
        assert response.ok,response.text()
        assert response.request.post_data_json==payload
        page.wait_for_selector('#backgroundStatus:text("Fondo guardado.")')
        assert page.is_enabled('#restoreBackground') and '320 × 144' in page.inner_text('#backgroundInfo')
        _,saved,updated,room=read_room(rooms,first.stem)
        assert updated!=initial and page.evaluate('revision')==updated
        assert room==dict(data,customBackground=digest) and stored.read_bytes()==png
        fetched=page.request.get(http.origin+url)
        assert fetched.ok and fetched.headers['content-type'].startswith('image/png') and fetched.body()==png
        assert page.request.get(http.origin+'/room-background/'+'0'*64+'.png').status==404
        pixels(image)
        post(dict(payload,png=None),409)
        assert first.read_bytes()==saved
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        show(first.stem)
        pixels(image)
        page.fill('#coord4','175')
        assert page.is_disabled('#backgroundFile') and page.is_disabled('#restoreBackground')
        assert page.is_disabled('#editMasks')
        page.click('#undo')
        assert page.is_enabled('#backgroundFile') and page.is_enabled('#restoreBackground')
        # Cada plano contiene rangos lineales disjuntos, ordenados y ya fusionados.
        request['revision']=updated
        for invalid in (None,[],[[]],[[],[],[]],[None,[]],[[[0]],[]],[[[1,2,3]],[]],
                        [[[-1,1]],[]],[[],[[46079,46081]]],[[[0,0]],[]],[[[2,1]],[]],
                        [[[False,1]],[]],[[[0,1.5]],[]],[[[0,4],[3,7]],[]],
                        [[[0,1],[1,2]],[]],[[],[[4,5],[0,2]]]):
            masks(dict(request,masks=invalid),400)
        wrong_values=[depths[:-1]+[x] for x in (-1,3,True,'1',1.5)]
        for invalid in (None,depths[:-1],depths+[1],*wrong_values):
            masks(dict(request,depths=invalid),400)
        assert first.read_bytes()==saved
        page.click('#editMasks')
        page.wait_for_selector('#maskDialog')
        assert page.input_value('#maskPlane')=='1' and page.input_value('#maskSize')=='1'
        assert page.is_disabled('#maskSave')
        page.select_option('#maskZoom','2')
        canvas=page.locator('#maskCanvas')
        canvas.scroll_into_view_if_needed()
        box=canvas.bounding_box()
        def point(x,y):
            return box['x']+(x+.5)*box['width']/320,box['y']+(y+.5)*box['height']/144
        page.click('#maskBrush')
        page.mouse.move(*point(10,20))
        page.mouse.down()
        page.mouse.move(*point(14,20))
        page.mouse.up()
        page.click('#maskErase')
        page.mouse.click(*point(12,20))
        page.select_option('#maskPlane','2')
        page.click('#maskBrush')
        page.mouse.click(*point(11,20))
        page.mouse.click(*point(15,20))
        page.click('#maskUndo')
        page.select_option('#maskArea','1')
        assert page.input_value('#maskDepth')==str(depths[1])
        page.select_option('#maskDepth','2')
        edited=depths.copy()
        edited[1]=2
        strokes=[[[6410,6412],[6413,6415]],[[6411,6412]]]
        with page.expect_response('**/room-masks') as painted:
            page.click('#maskSave')
        assert painted.value.ok,painted.value.text()
        assert painted.value.request.post_data_json==dict(request,masks=strokes,depths=edited)
        page.wait_for_selector('#backgroundStatus:text("Máscaras guardadas.")')
        assert page.is_hidden('#maskDialog')
        _,painted_raw,painted_revision,with_masks=read_room(rooms,first.stem)
        def masked(planes,values):
            return dict(room,customMasks=planes,areas=[
                dict(area,customDepth=value) for area,value in zip(data['areas'],values)])
        assert with_masks==masked(strokes,edited)
        assert any(p.read_bytes()==saved for p in (temp/'copies').glob(f'*-{updated}.json'))
        masks(request,409)
        assert first.read_bytes()==painted_raw
        page.click('#editMasks')
        page.select_option('#maskArea','1')
        assert page.input_value('#maskDepth')=='2'
        page.click('#maskErase')
        box=canvas.bounding_box()
        page.mouse.click(*point(10,20))
        assert page.is_enabled('#maskSave')
        # Un PNG distinto invalida los dos planos y las profundidades propias.
        alternate=encode(image.transpose(Image.Transpose.FLIP_LEFT_RIGHT))
        post(dict(payload,revision=painted_revision,png=b64(alternate)),200)
        _,other_raw,other_revision,other=read_room(rooms,first.stem)
        assert other==dict(data,customBackground=hashlib.sha256(alternate).hexdigest())
        # La pestaña antigua no debe sobrescribir el cambio de fondo.
        with page.expect_response('**/room-masks') as stale:
            page.click('#maskSave')
        assert stale.value.status==409 and page.is_visible('#maskDialog')
        page.once('dialog',lambda dialog:dialog.accept())
        page.click('#maskCancel')
        assert page.is_hidden('#maskDialog') and first.read_bytes()==other_raw
        post(dict(payload,revision=other_revision),200)
        # El plano 1 cubre la sala completa con un único rango que atraviesa todas las filas.
        planes=[[[0,46080]],[[0,1]]]
        # Comparar la composición con el mapa sin actor en los tres niveles.
        def check_walk(depth):
            page.click('#pathsTab')
            page.click('#preview')
            box=page.locator('#map').bounding_box()
            for x in (160,244):
                page.mouse.click(box['x']+(x+.5)*box['width']/320,box['y']+106.5*box['height']/144)
            page.wait_for_selector('#walkTools:visible')
            steps=page.evaluate('paths.result.depths')
            if depth is None:
                assert steps==[1]*10+[2]*13,steps
            else:
                assert all(d==depth for d in steps)
            assert page.evaluate('walkPreview.frames.length>1')
            covered=page.evaluate('''() => {
                walkPreview.pause()
                return walkPreview.frames.map((_,i)=>{
                    walkPreview.show(i)
                    return map.toDataURL()===walkPreview.backdrop.toDataURL()
                })
            }''')
            assert covered==[d==1 for d in steps],(steps,covered)
            if depth==2:
                # Comparar la capa transparente con el barrido de prueba_fondo.cpp.
                sweep='''x=>{
                    const preview=walkPreview,original=preview.frames
                    const layer=preview.actorLayer.getContext('2d')
                    // La segunda pasada reproduce el plano 2 de Reparto.
                    const stencil=preview.stencils[1].getContext('2d')
                    if(x===220)stencil.fillRect(220,0,100,144)
                    let hash=2166136261
                    for(let side=0;side<4;side++)for(let scale=1;scale<=255;scale++){
                        preview.frames=[[x,106,side,scale,0,scale,!!(scale%2)]]
                        preview.show(0)
                        const pixels=layer.getImageData(0,0,320,144).data
                        for(let p=0;p<320*144;p++)if(pixels[p*4+3])
                            hash=Math.imul(hash^p,16777619)
                        hash=Math.imul(hash^65535,16777619)
                    }
                    if(x===220)stencil.clearRect(220,0,100,144)
                    preview.frames=original
                    preview.show(0)
                    return (hash>>>0).toString(16)
                }'''
                # Barrido idéntico al de tests/escalado.cpp, con las firmas de la copia DOS.
                edges=page.evaluate("""()=>{
                    const cell={u:0,v:0,w:10,h:11,x:-5,y:-8}
                    const origins=[[-2,72],[0,72],[1,72],[3,72],[5,72],[315,72],[316,72],
                        [318,72],[319,72],[320,72],[321,72],[160,-1],[160,0],[160,2],
                        [160,7],[160,143],[160,144],[160,146],[2,2],[318,142]]
                    const pixels=new Uint8Array(320*144),result=[]
                    for(const flip of [false,true])for(const mask of [false,true])for(const text of [false,true]){
                        let hash=2166136261
                        for(const [x,y] of origins)for(const scale of [1,40,70,119,150,170,198,219,254,255]){
                            pixels.fill(0)
                            rasterPose([cell],x,y,flip,scale,320,144,(sx,sy,u,v)=>{
                                if(mask&&(sx+3*sy)%7===0||text&&(sx+5*sy)%11===0)return
                                const color=(7*u+3*v)%16
                                if(color)pixels[sy*320+sx]=color
                            })
                            for(let i=0;i<pixels.length;i++)if(pixels[i]){
                                hash=Math.imul(hash^i,16777619)
                                hash=Math.imul(hash^pixels[i],16777619)
                            }
                            hash=Math.imul(hash^scale,16777619)
                        }
                        result.push((hash>>>0).toString(16))
                    }
                    return result
                }""")
                assert edges==['677b273d','163bd8f9','ea46583d','706fda41',
                               '6b7b49ab','3287fe77','c07b0285','3ca32f76'],edges
                scales=[page.evaluate(sweep,x) for x in (160,220)]
                assert scales==['c327520b','323d0c46'],scales
            page.click('#objectsTab')
        for level in (1,0,2):
            masks(dict(request,revision=read_room(rooms,first.stem)[2],
                       masks=planes,depths=[level]*len(depths)),200)
            page.reload()
            page.wait_for_selector('#path:text("0038.json")')
            show(first.stem)
            check_walk(level)
        levels=[1,0,2,1,1]
        result=masks(dict(request,revision=read_room(rooms,first.stem)[2],masks=planes,depths=levels),200)
        _,saved,final_revision,final_room=read_room(rooms,first.stem)
        assert result.json()['revision']==final_revision and final_room==masked(planes,levels)
        page.reload()
        page.wait_for_selector('#path:text("0038.json")')
        show(first.stem)
        check_walk(None)
        # La copia comparte el PNG. Restaurar su plantilla no debe borrar el original.
        second,_,inherited,clone=create('Fondo plantilla')
        assert clone==dict(final_room,name='Fondo plantilla')
        pixels(image)
        page.once('dialog',lambda dialog:dialog.accept())
        with page.expect_response('**/room-background') as restored:
            page.click('#restoreBackground')
        response=restored.value
        assert response.ok,response.text()
        assert response.request.post_data_json==dict(room=second.stem,revision=inherited,png=None)
        page.wait_for_selector('#backgroundStatus:text("Fondo de plantilla restaurado.")')
        _,clean,current,restored_room=read_room(rooms,second.stem)
        assert current!=inherited and page.evaluate('revision')==current
        assert restored_room==dict(data,name='Fondo plantilla')
        pixels(reference)
        assert page.is_disabled('#restoreBackground')
        post(dict(payload,room=second.stem,revision=inherited),409)
        assert second.read_bytes()==clean and first.read_bytes()==saved and stored.read_bytes()==png
        show(first.stem)
        pixels(image)
        third,_,cast_revision,cast_room=create('Reparto')
        assert cast_room==dict(final_room,name='Reparto')
        show(second.stem)
        pixels(reference)
        # La sala debe seguir accesible aunque el PNG se haya movido fuera del proyecto.
        stored.unlink()
        show(first.stem)
        page.wait_for_selector('#backgroundStatus:text("No se pudo leer el PNG")')
        pixels(reference)
        assert page.is_enabled('#restoreBackground')
        stored.write_bytes(png)
        assert source.read_bytes()==original and template.read_bytes()==old and not errors,errors
        page.goto(http.origin+'/animaciones')
        if not page.locator('#placements').evaluate('d=>d.open'):
            page.click('#placements summary')
        page.select_option('#actorRoom',first.stem)
        page.wait_for_selector('#scene:visible')
        page.wait_for_function('''()=>{const c=document.querySelector('#scene')
            return c.width===320 && c.height===144 &&
                c.getContext('2d').getImageData(10,10,1,1).data[3]===255}''')
        actor_pixels=page.eval_on_selector('#scene',"c=>Array.from(c.getContext('2d').getImageData(0,0,320,144).data)")
        assert bytes(actor_pixels)==image.convert('RGBA').tobytes() and not errors,errors
        assert page.is_hidden('#actorDepth')
        def actor_room(target):
            page.select_option('#actorRoom',target.stem)
            page.wait_for_function('key=>cast.key===key&&!cast.loading',arg=target.stem)
        def person(x,name,greeting,depth):
            choices=[dict(question='¿Dónde estás?',answer='En el mirador.')]
            return dict(costume='0001',action='5',x=x,y=106,depth=depth,
                        dialogue=dict(name=name,greeting=greeting,choices=choices))
        actors=[person(110,'Inés','Aquí detrás.',1),person(220,'Leo','Aquí delante.',2)]
        plain=[{key:v for key,v in a.items() if key!='depth'} for a in actors]
        def save_cast(expected):
            with page.expect_response('**/save-actors') as sent:
                page.click('#saveActors')
            assert sent.value.ok,sent.value.text()
            page.wait_for_function('()=>!cast.loading&&!cast.changed()')
            assert read_room(rooms,third.stem)[3]==dict(cast_room,actors=expected)
        def visible(x,expected,left=-30,right=30):
            # La cruz de selección ocupa cuatro píxeles por encima de los pies.
            actual=bytes(page.eval_on_selector('#scene',"""(c,[x,w])=>Array.from(
                c.getContext('2d').getImageData(x,20,w,82).data)""",[x+left,right-left]))
            base=image.crop((x+left,20,x+right,102)).convert('RGBA').tobytes()
            different=sum(actual[i:i+4]!=base[i:i+4] for i in range(0,len(base),4))
            assert (different>100 if expected else different==0),(x,left,right,different)
        actor_room(second)
        page.select_option('#action','5')
        page.click('#addActor')
        assert page.is_hidden('#actorDepth')
        page.click('#resetActors')
        post(dict(room=second.stem,revision=current,actors=actors),400,endpoint='/save-actors')
        actor_room(third)
        assert page.is_hidden('#actorDepth')
        for actor in actors:
            page.click('#addActor')
            page.fill('#actorX',str(actor['x']))
            page.fill('#actorY',str(actor['y']))
            assert page.input_value('#actorDepth')=='0'
            visible(actor['x'],True)
            page.select_option('#actorDepth',str(actor['depth']))
            visible(actor['x'],actor['depth']==2)
            page.check('#actorTalk')
            dialogue=actor['dialogue']
            page.fill('#actorName',dialogue['name'])
            page.fill('#actorGreeting',dialogue['greeting'])
            page.click('#addChoice')
            for key,value in dialogue['choices'][0].items():
                page.fill('#actorChoices .'+key,value)
        save_cast(actors)
        post(dict(room=third.stem,revision=cast_revision,actors=plain),409,endpoint='/save-actors')
        _,raw,rev,_=read_room(rooms,third.stem)
        for invalid in (-1,3,True,'2',None,1.5):
            post(dict(room=third.stem,revision=rev,actors=[dict(actors[0],depth=invalid)]),
                 400,endpoint='/save-actors')
            assert third.read_bytes()==raw
        actor_room(first)
        actor_room(third)
        for i,actor in enumerate(actors):
            page.select_option('#actorList',str(i))
            assert page.input_value('#actorDepth')==str(actor['depth'])
            assert page.input_value('#actorName')==actor['dialogue']['name']
            visible(actor['x'],i==1)
            page.select_option('#actorDepth','0')
            visible(actor['x'],True)
        save_cast(plain)
        for i,actor in enumerate(actors):
            page.select_option('#actorList',str(i))
            page.select_option('#actorDepth',str(actor['depth']))
        save_cast(actors)
        # Cambiar el fondo retira los planos de los actores y conserva sus diálogos.
        def cast_post(values,endpoint='/room-background',status=200):
            return post(dict(room=third.stem,revision=read_room(rooms,third.stem)[2],**values),
                        status,endpoint=endpoint)
        cast_post(dict(png=b64(alternate)))
        assert read_room(rooms,third.stem)[3]['actors']==plain
        cast_post(dict(actors=actors),'/save-actors',400)
        cast_post(dict(png=b64(png)))
        cast_post(dict(masks=planes,depths=levels),'/room-masks')
        cast_post(dict(actors=actors),'/save-actors')
        # En la tercera sala el plano 2 tapa solo la parte derecha de Leo.
        curtain=[planes[0],[[y*320+220,(y+1)*320] for y in range(144)]]
        cast_post(dict(masks=curtain,depths=levels),'/room-masks')
        assert read_room(rooms,third.stem)[3]==dict(cast_room,actors=actors,customMasks=curtain)
        actor_room(first)
        actor_room(third)
        visible(110,False)
        visible(220,True,right=0)
        visible(220,False,left=0)
        # Mismo mapa FNV-1a que prueba_fondo.cpp, antes y después del recorte.
        def silhouette():
            return page.evaluate("""()=>{
                let hash=2166136261, left=null, right=null
                for(let y=0;y<144;y++)for(let x=0;x<320;x++){
                    const n=cast.actorAt(x,y)
                    if(n===0)throw Error('Inés debería estar oculta')
                    hash=Math.imul(hash^(n===1),16777619)
                    if(n===1&&y<95){
                        if(x<220)left=[x,y]
                        else right=[x,y]
                    }
                }
                return [(hash>>>0).toString(16),left,right]
            }""")
        page.select_option('#actorList','1')
        page.select_option('#actorDepth','0')
        full,left,right=silhouette()
        assert full=='377e3be8' and left and right,(full,left,right)
        page.select_option('#actorDepth','2')
        page.select_option('#actorList','0')
        clipped,shown,hidden=silhouette()
        assert clipped=='b398b54c' and shown==left and hidden is None,(clipped,shown,hidden)
        scene=page.locator('#scene')
        scene.scroll_into_view_if_needed()
        box=scene.bounding_box()
        def point(x,y):
            return box['x']+(x+.5)*box['width']/320,box['y']+(y+.5)*box['height']/144
        page.mouse.click(*point(*right))
        assert page.input_value('#actorName')=='Inés'
        page.mouse.move(*point(*left))
        page.mouse.down()
        page.mouse.move(*point(left[0]-12,left[1]+4),steps=3)
        page.mouse.up()
        assert page.input_value('#actorName')=='Leo'
        assert page.input_value('#actorX')=='208' and page.input_value('#actorY')=='110'
        page.click('#resetActors')
        # La mitad tapada deja seleccionar al personaje que se ve por detrás.
        page.select_option('#actorList','0')
        page.fill('#actorX','220')
        page.select_option('#actorDepth','0')
        scene.scroll_into_view_if_needed()
        box=scene.bounding_box()
        page.mouse.click(*point(*left))
        assert page.input_value('#actorName')=='Leo'
        page.mouse.click(*point(*right))
        assert page.input_value('#actorName')=='Inés'
        page.click('#resetActors')
        # La pose oeste refleja cada capa alrededor de la coordenada del pie.
        assert page.evaluate('''()=>{
            const a=cast.actors[1],look=cast.images.get(a.costume)
            a.action='4'
            delete a.depth
            const c=document.createElement('canvas')
            c.width=320;c.height=144
            const ctx=c.getContext('2d')
            // Las acciones 5 y 4 del traje 0001 usan las mismas imágenes.
            renderPose(ctx,look.data,look.sheet,'5',cast.step,a.x,a.y)
            const east=ctx.getImageData(0,0,320,144).data
            ctx.clearRect(0,0,320,144)
            renderPose(ctx,look.data,look.sheet,a.action,cast.step,a.x,a.y)
            const rgba=ctx.getImageData(0,0,320,144).data
            let count=0
            for(let i=0;i<320*144;i++){
                const source=2*a.x-i%320
                for(let channel=0;channel<4;channel++){
                    const k=4*(i-i%320+source)+channel
                    if(rgba[4*i+channel]!==((source>=0&&source<320)?east[k]:0))return false
                }
                const opaque=rgba[i*4+3]>0
                if(opaque!==(cast.actorAt(i%320,Math.floor(i/320))===1))return false
                if(opaque)count++
            }
            cast.reset()
            return count>100
        }''')
        assert first.read_bytes()==saved and second.read_bytes()==clean and not errors,errors
        browser.close()
        http.shutdown()
    subprocess.run([sys.executable,'tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    if '--cxx' in sys.argv:
        dest=root/'build/prueba-fondo'
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(temp/'recursos.hpp',dest/'recursos.hpp')
    print('OK fondo RGB, máscaras, profundidad de actores, revisión, copia, restauración y generación de C++')
