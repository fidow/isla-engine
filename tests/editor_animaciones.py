"""Editor de animaciones. Prueba de escritorio y móvil con dos trajes temporales."""
from copy import deepcopy
import json
from pathlib import Path
import shutil
import sys
import tempfile
import threading

from PIL import Image
from playwright.sync_api import expect, sync_playwright

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server

def model(sheet,cell):
    """Píxeles visibles del atlas a escala 1, con el actor en (160,120)."""
    pixels=[]
    for j in range(cell['h']):
        for i in range(cell['w']):
            r,g,b,a=sheet.getpixel((cell['u']+i,cell['v']+j))
            x,y=160+cell['x']+i,120+cell['y']+j
            if a==255 and x!=160 and y!=120:
                pixels.append([4*(320*y+x),r,g,b])
    assert len(pixels)>100
    return pixels

def preview(page,data,*frames):
    models=[model(sheet,data['frames'][n]) for n in frames]
    page.wait_for_function("""models=>{
        const canvas=document.querySelector('#stage');
        if(canvas.width!==320 || canvas.height!==200)return false;
        const rgba=canvas.getContext('2d').getImageData(0,0,320,200).data;
        return models.some(points=>points.every(([k,r,g,b])=>
            rgba[k]===r && rgba[k+1]===g && rgba[k+2]===b && rgba[k+3]===255));
    }""",arg=models)

def open_walk(page,count):
    page.wait_for_selector('#animationEditor:not([inert])')
    expect(page.locator('#costume')).to_have_value('0001')
    # La acción 9 también existe en el primer traje. Esperar a que cambie el atlas.
    with page.expect_response('**/animation/0075') as loaded:
        page.select_option('#costume','0075')
    assert loaded.value.ok
    page.wait_for_selector('#animationEditor:not([inert])')
    expect(page.locator('#cells button[data-frame]')).to_have_count(len(original['frames']))
    page.select_option('#action','9')
    page.select_option('#layer','0')
    timeline=page.locator('#timeline button')
    expect(timeline).to_have_count(count)
    timeline.first.click()
    preview(page,original,7)
    return timeline

def offsets(page,cell):
    expect(page.locator('#offsetX')).to_have_value(str(cell['x']))
    expect(page.locator('#offsetY')).to_have_value(str(cell['y']))

with tempfile.TemporaryDirectory() as name,sync_playwright() as pw:
    temp=Path(name)
    (temp/'game/dialogues').mkdir(parents=True)
    for group,ext in [('animations','json'),('sprites','png')]:
        target=temp/'assets'/group
        target.mkdir(parents=True)
        for code in ('0001','0075'):
            shutil.copyfile(root/'assets'/group/f'{code}.{ext}',target/f'{code}.{ext}')
    source=temp/'assets/animations/0075.json'
    before=source.read_bytes()
    original=json.loads(before)
    with Image.open(temp/'assets/sprites/0075.png') as image:
        sheet=image.convert('RGBA')
    expected=deepcopy(original)
    track=expected['actions']['9']['0']
    assert track=={'loop':True,'frames':[7,8,9,10,11,12]}
    track['frames'].insert(1,12)
    track['loop']=False
    shared=expected['frames'][12]
    shared['x']+=8
    shared['y']-=6

    with server(0,temp/'game/dialogues',temp/'copies') as http:
        thread=threading.Thread(target=http.serve_forever,daemon=True)
        thread.start()
        errors=[]
        browser=pw.chromium.launch()
        def editor(width,height,mobile=False):
            page=browser.new_page(viewport={'width':width,'height':height},
                                  is_mobile=mobile,has_touch=mobile)
            page.set_default_timeout(7000)
            page.on('pageerror',lambda error:errors.append(str(error)))
            page.on('response',lambda r:errors.append((r.status,r.url)) if r.status>=400 else None)
            page.goto(http.origin+'/animaciones')
            return page
        try:
            page=editor(1280,900)
            timeline=open_walk(page,6)
            assert page.is_checked('#loop') and page.is_disabled('#save')
            offsets(page,original['frames'][7])
            page.click('#play')
            expect(page.locator('#play')).to_have_attribute('aria-pressed','true')
            preview(page,original,8,9,10,11,12)
            page.click('#play')
            expect(page.locator('#play')).to_have_attribute('aria-pressed','false')
            page.wait_for_timeout(100)
            paused=page.locator('#stage').evaluate('c=>c.toDataURL()')
            page.wait_for_timeout(400)
            assert page.locator('#stage').evaluate('c=>c.toDataURL()')==paused

            # La copia se selecciona automáticamente. Reemplazarla y comprobar
            # que el original queda en el primer paso al mover y borrar la copia.
            def duplicate():
                timeline.first.click()
                page.click('#duplicate')
                expect(timeline).to_have_count(7)
                page.click('#cells button[data-frame="12"]')
                preview(page,original,12)
            duplicate()
            page.click('#forward')
            timeline.nth(1).click()
            preview(page,original,8)
            timeline.nth(2).click()
            preview(page,original,12)
            page.click('#back')
            timeline.nth(1).click()
            preview(page,original,12)
            page.click('#delete')
            expect(timeline).to_have_count(6)
            timeline.first.click()
            preview(page,original,7)
            timeline.nth(1).click()
            preview(page,original,8)

            duplicate()
            page.fill('#offsetX',str(shared['x']))
            page.fill('#offsetY',str(shared['y']))
            page.uncheck('#loop')
            preview(page,expected,12)
            timeline.last.click()
            offsets(page,shared)
            preview(page,expected,12)
            assert source.read_bytes()==before
            with page.expect_response('**/save-animation') as saved:
                page.click('#save')
            assert saved.value.ok,saved.value.status
            expect(page.locator('#save')).to_be_disabled()
            assert json.loads(source.read_bytes())==expected
            assert any(p.read_bytes()==before for p in (temp/'copies').rglob('*.json'))

            page.reload()
            timeline=open_walk(page,7)
            assert not page.is_checked('#loop')
            timeline.nth(1).click()
            offsets(page,shared)
            preview(page,expected,12)
            page.check('#loop')
            page.fill('#offsetX','25')
            page.click('#duplicate')
            expect(timeline).to_have_count(8)
            page.click('#undo')
            expect(timeline).to_have_count(7)
            expect(page.locator('#save')).to_be_disabled()
            assert not page.is_checked('#loop')
            timeline.last.click()
            offsets(page,shared)
            preview(page,expected,12)

            # El primer píxel fuente está en el pie más o menos el desplazamiento.
            # Al oeste es el último píxel del rectángulo seleccionado.
            for direction,sign in [('9',1),('8',-1)]:
                page.select_option('#action',direction)
                page.locator('#timeline button').first.click()
                cell=original['frames'][7]
                page.locator('#stage').scroll_into_view_if_needed()
                box=page.locator('#stage').bounding_box()
                first=160+sign*cell['x']
                marker=page.locator('#selection').bounding_box()
                left=(marker['x']-box['x'])*320/box['width']
                assert abs(left-(first if sign==1 else first-cell['w']+1))<.1,(direction,left)
                x=box['x']+(first+.5)*box['width']/320
                y=box['y']+(120+cell['y']+cell['h']/2)*box['height']/200
                page.mouse.move(x,y)
                page.mouse.down()
                page.mouse.move(x+6*box['width']/320,y+3*box['height']/200)
                page.mouse.up()
                offsets(page,dict(x=cell['x']+sign*6,y=cell['y']+3))
                page.click('#undo')
                offsets(page,cell)
            mobile=editor(390,844,True)
            steps=open_walk(mobile,7)
            steps.nth(1).tap()
            preview(mobile,expected,12)
            offsets(mobile,shared)
            assert mobile.evaluate('document.documentElement.scrollWidth<=innerWidth && innerWidth<=391')
            bounds=mobile.locator('#stage').bounding_box()
            assert bounds and bounds['x']>=-1 and bounds['x']+bounds['width']<=391,bounds
            assert json.loads(source.read_bytes())==expected
            assert (temp/'assets/animations/0001.json').read_bytes()==(root/'assets/animations/0001.json').read_bytes()
            assert not errors,errors
            print('OK reproducción, edición, celda compartida, guardado, restauración y móvil')
        finally:
            browser.close()
            http.shutdown()
            thread.join()
