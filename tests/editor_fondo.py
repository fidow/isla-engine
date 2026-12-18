"""Importa un fondo RGB y restaura la plantilla de una copia para prueba_fondo.cpp."""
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
        def post(data,status,origin=http.origin):
            response=page.request.post(http.origin+'/room-background',headers={'Origin':origin},data=data)
            assert response.status==status,(response.status,response.text())
        page.goto(http.origin+'/salas')
        page.wait_for_selector('#path:text("0038.json")')
        assert page.is_hidden('#backgroundTools')
        first,before,initial,data=create('Fondo RGB')
        assert data['background']=='0038' and 'customBackground' not in data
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
        page.click('#undo')
        assert page.is_enabled('#backgroundFile') and page.is_enabled('#restoreBackground')
        # La copia comparte el PNG. Restaurar su plantilla no debe borrar el original.
        second,_,inherited,clone=create('Fondo plantilla')
        assert clone==dict(room,name='Fondo plantilla')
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
        browser.close()
        http.shutdown()
    subprocess.run([sys.executable,'tools/recursos.py','recursos.hpp'],cwd=temp,check=True)
    if '--cxx' in sys.argv:
        dest=root/'build/prueba-fondo'
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(temp/'recursos.hpp',dest/'recursos.hpp')
    print('OK fondo RGB, revisión, copia, restauración de plantilla y generación de C++')
