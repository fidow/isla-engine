"""Editor de colores en Chromium, con datos aislados y una muestra de los índices del bosque."""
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
    tables=json.loads((http.assets/'ega.json').read_bytes())
    inks='000000 0000aa 00aa00 00aaaa aa0000 aa00aa aa5500 aaaaaa 555555 5555ff 55ff55 55ffff ff5555 ff55ff ffff55 ffffff'.split()
    # Dibujar la rampa completa, incluidos los colores ausentes del PNG.
    for path in sorted((http.assets/'palettes').glob('*.json')):
        palette=json.loads(path.read_bytes())
        actual=page.evaluate('''async id=>{
            await load(id)
            if(room.id!==id)throw Error(id)
            pixels=String.fromCharCode(...Array.from({length:256},(_,i)=>i))
            draw()
            return Array.from(ctx.getImageData(0,0,256,1).data)
        }''',path.stem)
        expected_rgb=[round((v//4)*255/63) for color in palette for v in (*bytes.fromhex(color),255)]
        assert actual==expected_rgb,path
        dots=page.evaluate('''()=>{
            const ramp=String.fromCharCode(...Array.from({length:256},(_,i)=>i))
            pixels=ramp.padEnd(room.width,'\\0')+ramp
            $('ega').click()
            const result=Array.from(ctx.getImageData(0,0,512,2).data)
            $('vga').click()
            return result
        }''')
        table=bytes.fromhex(tables[path.stem])
        expected_dots=[v for order in [(4,0),(0,4)] for pair in table for shift in order
                       for v in (*bytes.fromhex(inks[(pair>>shift)&15]),255)]
        assert dots==expected_dots,path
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
    mobile.tap('#ega')
    expect(mobile.locator('#dac')).to_be_hidden()
    expect(mobile.locator('#targets button').first).to_be_disabled()
    assert mobile.evaluate('canvas.width===2*room.width&&document.documentElement.scrollWidth<=innerWidth')
    mobile.locator('#preview').evaluate('''c=>{
        c.onclick({offsetX:3.5*c.clientWidth/room.width,offsetY:0})
    }''')
    expect(mobile.locator('#sample')).to_contain_text('Índice 196 · Fila par 0 / 14')
    expect(mobile.locator('#save')).to_be_disabled()
    mobile.tap('#vga')
    mobile.tap('#dac')
    pixels(mobile,'0058',[4,8,14,176,177],dac=True)
    mobile.locator('#preview').evaluate('''c=>{
        c.onclick({offsetX:3.5*c.clientWidth/c.width,offsetY:0})
    }''')
    expect(mobile.locator('#sample')).to_contain_text('Índice 196 · Tinta 196')
    assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth')
    mobile.tap('#dac')
    expect(mobile.locator('#sample')).to_contain_text('Índice 196')
    mobile.tap('#mode4')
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
    (temp/'assets').mkdir()
    shutil.copyfile(root/'assets/ega.json',temp/'assets/ega.json')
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
            page.click('#ega')
            result=page.evaluate("""()=>{
                const result=[]
                for(let p=0;p<pixels.length;p++){
                    const i=pixels.charCodeAt(p)
                    if(i!==196&&i!==197)continue
                    const x=p%320,y=Math.floor(p/320)
                    const dots=Array.from(ctx.getImageData(2*x,y,2,1).data)
                    result.push([i,y%2,dots])
                }
                return result
            }""")
            assert len(result)==162
            for index,odd,dots in result:
                pair=[[0,0,0,255],[255,255,85,255]] if index==196 else [[170,85,0,255]]*2
                assert dots==pair[odd]+pair[1-odd],(index,odd,dots)
            page.close()
            browser.close()
        finally:
            http.shutdown()
            thread.join()
    print('OK colores en Chromium, VGA, modo 4, recarga y herencia en móvil')
