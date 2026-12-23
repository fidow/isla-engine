"""Editor de colores en Chromium, con datos aislados y una muestra de los índices del bosque."""
from base64 import b64decode
from io import BytesIO
import json
from pathlib import Path
import shutil
import sys
from tempfile import TemporaryDirectory
from threading import Thread

from PIL import Image
from playwright.sync_api import expect, sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server


def check_editor(browser,http,target):
    errors=[]
    expected=json.loads(target.read_bytes())

    def open_editor(mobile=False):
        size={'width':375,'height':740} if mobile else {'width':1280,'height':850}
        page=browser.new_page(viewport=size,has_touch=mobile,is_mobile=mobile)
        page.on('pageerror',lambda error:errors.append(str(error)))
        page.goto(http.origin+'/colores#0090')
        ready(page,'0090')
        return page

    def ready(page,room):
        expect(page.locator('#room')).to_have_value(room)
        expect(page.locator('.bar button')).to_have_text(['VGA','Modo 4'])
        expect(page.locator('.bar [aria-pressed=true]')).to_have_count(1)
        expect(page.locator('#dac')).to_be_visible()
        expect(page.locator('#targets button')).to_have_count(16)
        expect(page.locator('#sources button')).to_have_count(16)
        expect(page.locator('#targets button').first).to_be_enabled()
        expect(page.locator('#save')).to_be_disabled()

    def pixels(page,room,indices,dac=False):
        palette=json.loads((http.assets/f'palettes/{room}.json').read_bytes())
        rgba=[v for i in indices for v in (*bytes.fromhex(palette[i]),255)]
        if dac:rgba=[round((v>>2)*255/63) for v in rgba]
        actual=page.locator('#preview').evaluate("""(canvas,count)=>
            Array.from(canvas.getContext('2d').getImageData(0,0,count,1).data)""",len(indices))
        assert actual==rgba,(room,indices,actual,rgba)

    def save(page,room,pairs,mobile=False):
        expect(page.locator('#save')).to_be_enabled()
        with page.expect_response('**/save-colors') as response:
            button=page.locator('#save')
            if mobile:button.tap()
            else:button.click()
        assert response.value.ok,response.value.text()
        payload=response.value.request.post_data_json
        assert payload['id']==room and payload['pairs']==pairs,payload
        expect(page.locator('#save')).to_be_disabled()
        expect(page.locator('#status')).to_have_text('Cambios guardados')
        expected[room]=pairs
        assert json.loads(target.read_bytes())==expected

    page=open_editor()
    page.check('#dac')
    pixels(page,'0090',[3],dac=True)
    expect(page.locator('#save')).to_be_disabled()
    page.click('#vga')
    pixels(page,'0090',[1],dac=True)
    page.click('#targets button[data-index="1"]')
    expect(page.locator('#sample')).to_contain_text('DAC 0, 0, 42')
    # Dibujar la rampa completa, incluidos los colores ausentes del PNG.
    for path in sorted((http.assets/'palettes').glob('*.json')):
        palette=json.loads(path.read_bytes())
        original,converted=page.evaluate('''async id=>{
            await load(id)
            if(room.id!==id)throw Error(id)
            if(canvas.width!==room.width||canvas.height!==room.height)throw Error('Tamaño '+id)
            pixels=String.fromCharCode(...Array.from({length:256},(_,i)=>i))
            return [false,true].map(dac=>{
                $('dac').checked=dac
                draw()
                return Array.from(ctx.getImageData(0,0,256,1).data)
            })
        }''',path.stem)
        expected_rgb=[v for color in palette for v in (*bytes.fromhex(color),255)]
        assert original==expected_rgb,path
        assert converted==[round((v//4)*255/63) for v in expected_rgb],path
    page.evaluate("()=>load('0090')")
    page.uncheck('#dac')
    page.click('#vga')
    pixels(page,'0090',[1])
    page.click('#mode4')
    pixels(page,'0090',[3])
    page.click('#targets button[data-index="1"]')
    page.click('#sources button[data-index="6"]')
    pixels(page,'0090',[6])
    page.click('#vga')
    pixels(page,'0090',[1])
    page.click('#mode4')
    pixels(page,'0090',[6])
    page.check('#dac')
    pixels(page,'0090',[6],dac=True)
    expect(page.locator('#sample')).to_contain_text('Tinta 6')
    save(page,'0090',[[5,8],[6,1]])
    page.reload()
    ready(page,'0090')
    page.click('#mode4')
    pixels(page,'0090',[6])
    page.click('#targets button[data-index="1"]')
    page.click('#remove')
    pixels(page,'0090',[1])
    save(page,'0090',[[5,8]])
    page.close()

    mobile=open_editor(True)
    mobile.select_option('#room','0215')
    ready(mobile,'0215')
    assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth')
    mobile.tap('#vga')
    pixels(mobile,'0058',[4,8,14,176,177])
    expect(mobile.locator('#vga')).to_have_attribute('aria-pressed','true')
    assert mobile.evaluate('canvas.width===room.width&&canvas.height===room.height')
    mobile.tap('#dac')
    pixels(mobile,'0058',[4,8,14,176,177],dac=True)
    mobile.locator('#preview').evaluate('''c=>{
        c.onclick({offsetX:3.5*c.clientWidth/c.width,offsetY:0})
    }''')
    expect(mobile.locator('#sample')).to_contain_text('Índice 196 · Tinta 196')
    expect(mobile.locator('#save')).to_be_disabled()
    assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth')
    mobile.tap('#dac')
    expect(mobile.locator('#sample')).to_contain_text('Índice 196')
    mobile.tap('#mode4')
    expect(mobile.locator('#mode4')).to_have_attribute('aria-pressed','true')
    pixels(mobile,'0058',[15,15,15,176,177])
    # Al quitar la sustitución propia de 0215 reaparece el color heredado de 0058.
    mobile.tap('#targets button[data-index="4"]')
    mobile.tap('#remove')
    expect(mobile.locator('#mapping')).to_contain_text('heredado de 0058')
    expect(mobile.locator('#remove')).to_be_disabled()
    pixels(mobile,'0058',[5,15,15,176,177])
    mobile.tap('#sources button[data-index="3"]')
    pixels(mobile,'0058',[3,15,15,176,177])
    save(mobile,'0215',[[3,4]],mobile=True)
    mobile.reload()
    ready(mobile,'0215')
    mobile.tap('#mode4')
    pixels(mobile,'0058',[3,15,15,176,177])
    mobile.select_option('#room','0058')
    ready(mobile,'0058')
    mobile.tap('#mode4')
    pixels(mobile,'0058',[5,15,15,196,197])
    mobile.close()
    assert not errors,errors


with TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    folder=temp/'game/dialogues'
    folder.mkdir(parents=True)
    target=folder.parent/'colores_modo4.json'
    colors=json.loads((root/'game'/target.name).read_bytes())
    colors.update({'0090':[[5,8],[3,1]],'0058':[[15,8],[15,14],[5,4]],'0215':[[15,4]]})
    target.write_text(json.dumps(colors),encoding='utf8')
    for subdir in ('backgrounds','palettes'):
        shutil.copytree(root/'assets'/subdir,temp/'assets'/subdir)
    # Las paletas sin fondo también se prueban con una imagen índice temporal.
    for key in ('0088','0094'):
        blank=temp/f'assets/backgrounds/{key}.png'
        if not blank.exists():
            strip=Image.new('P',(256,2))
            strip.putpalette(bytes.fromhex(''.join(json.loads((temp/f'assets/palettes/{key}.json').read_bytes()))))
            strip.save(blank)
    # El fondo original de 0058 solo contiene el índice 0.
    path=temp/'assets/backgrounds/0058.png'
    with Image.open(path) as source:
        forest=source.copy()
    for x,index in enumerate((4,8,14,196,197)):
        forest.putpixel((x,0),index)
    forest.save(path)
    with server(0,folder,temp/'backups') as http:
        thread=Thread(target=http.serve_forever)
        thread.start()
        try:
            browser=pw.chromium.launch()
            check_editor(browser,http,target)
            # La composición del claro existe cuando el proyecto incluye el bosque.
            (temp/'game/rooms').mkdir(exist_ok=True)
            shutil.copyfile(root/'game/rooms/bosque.json',temp/'game/rooms/bosque.json')
            shutil.copytree(root/'assets/objects',temp/'assets/objects')
            page=browser.new_page()
            page.goto(http.origin+'/colores#0215')
            expect(page.locator('#targets button').first).to_be_enabled()
            layers=json.loads((http.rooms/'bosque.json').read_bytes())['215']['layers']
            for layer in layers:
                with Image.open(http.assets/f"objects/0058-{layer['object']:04}.png") as tile:
                    forest.paste(tile,(layer['x'],layer['y']))
            palette=json.loads((http.assets/'palettes/0058.json').read_bytes())
            palette[196:198]=palette[176:178]
            assert sum(forest.histogram()[196:198])==162
            pairs=json.loads(target.read_bytes())
            for button in ('vga','mode4'):
                page.click('#'+button)
                indices=list(range(256))
                if button=='mode4':
                    for source,index in pairs['0058']+pairs['0215']:
                        indices[index]=source
                forest.putpalette(bytes.fromhex(''.join(palette[i] for i in indices)))
                png=page.locator('#preview').evaluate("c=>c.toDataURL().split(',')[1]")
                with Image.open(BytesIO(b64decode(png))) as actual:
                    assert actual.size==forest.size
                    assert actual.convert('RGBA').tobytes()==forest.convert('RGBA').tobytes(),button
            page.close()
            browser.close()
        finally:
            http.shutdown()
            thread.join()
    print('OK colores en Chromium, VGA, modo 4, recarga y herencia en móvil')
