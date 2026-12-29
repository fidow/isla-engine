"""Compara el lienzo de la cámara con tests/camara_laberinto.cpp sobre los recursos del juego."""
from color_vga import vga_bytes
import subprocess
import sys
import threading
from pathlib import Path
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import server

def frames(page):
    return page.evaluate("""() => {
        const view=document.querySelector('#cameraView').getContext('2d')
        const hashes=[]
        for(let i=1;i<walkPreview.frames.length;i++){
            walkPreview.show(i)
            const data=view.getImageData(0,0,320,144).data
            let hash=2166136261
            for(let j=0;j<data.length;j+=4){
                const rgb=(data[j+3]<<24)|(data[j]<<16)|(data[j+1]<<8)|data[j+2]
                hash=Math.imul(hash^rgb,16777619)
            }
            hashes.push(hash>>>0)
        }
        return hashes
    }""")

expected=subprocess.check_output([sys.argv[1]],text=True).splitlines()
actual=[]
with server(0) as http,sync_playwright() as pw:
    threading.Thread(target=http.serve_forever,daemon=True).start()
    browser=pw.chromium.launch()
    page=browser.new_page(reduced_motion='reduce')
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(http.origin+'/salas')
    page.wait_for_selector('#path:text("0038.json")')
    page.select_option('#room','0039')
    page.wait_for_selector('#path:text("0039.json")')
    page.click('#layersTab')
    page.select_option('#pair','3-11')
    page.click('#pathsTab')
    page.click('#crossing')
    for guided in (0,1):
        page.set_checked('#guideHead',bool(guided))
        for east,(x,y) in enumerate(((43,114),(600,110))):
            page.locator('#map').scroll_into_view_if_needed()
            box=page.locator('#map').bounding_box()
            page.mouse.click(box['x']+(x+.5)*box['width']/640,box['y']+(y+.5)*box['height']/144)
            with page.expect_response('**/preview-path') as route:
                page.click('#lowerPass')
            assert route.value.ok,route.value.text()[:140]
            page.wait_for_selector('#cameraPreview:visible',timeout=8000)
            assert bool(page.inner_text('#guideDirection'))==bool(guided)
            hashes=frames(page)
            assert hashes
            actual.extend(f'{guided} {east} {i} {h}' for i,h in enumerate(hashes,1))
            # Verifica los dos ciclos aunque las imágenes reales no usen esos índices.
            samples=page.evaluate('''() => {
                const art=structuredClone(paths.result.art)
                const raw=atob(art.before.image)
                art.before.image=btoa(String.fromCharCode(3,2,10,1,9,11)+raw.slice(6))
                const paint=caveCamera(art,walkPreview.data)
                return Array.from({length:19},(_,i)=>{
                    const rgba=paint(i,false,[100,100,1,255,0,0,false],null,i!==18).data
                    return Array.from({length:6},(_,n)=>Array.from(rgba.slice(n*4,n*4+3)))
                })
            }''')
            palette=route.value.json()['art']['palette']
            slow=[[12,12,6],[6,12,12],[12,6,12]]
            fast=[[4,4,12],[12,4,4],[4,12,4]]
            for i,sample in enumerate(samples):
                ids=slow[i//6]+fast[(i//3)%3] if i<18 else [3,2,10,1,9,11]
                assert sample==[list(vga_bytes(palette[n])) for n in ids]
            page.uncheck('#caveLight')
            assert page.locator('#lightSwatches i').first.get_attribute('title').endswith('#'+palette[3])
            page.check('#caveLight')
            if guided and east:
                page.screenshot(path=root/'build/editor-navegante.png')
                result=route.value.json()
                page.click('#continueCross')
                assert page.evaluate('paths.guideTarget')==result['nextTarget']
                assert [int(page.input_value('#crossSeed'+key)) for key in ('First','Second')]==result['seed']
                page.select_option('#entryDoor','508')
                assert page.evaluate('paths.guideTarget') is None
    # Al salir por el oeste se retira la mitad oriental, y viceversa.
    for x,y,entry,remaining in [(600,110,538,0),(43,114,509,0),(600,110,507,507),(43,114,508,508)]:
        page.click('#layersTab')
        page.select_option('#pair','3-11')
        page.click('#pathsTab')
        page.click('#crossing')
        page.set_checked('#guideHead',True)
        page.select_option('#entryDoor',str(entry))
        page.locator('#map').scroll_into_view_if_needed()
        box=page.locator('#map').bounding_box()
        page.mouse.click(box['x']+(x+.5)*box['width']/640,box['y']+(y+.5)*box['height']/144)
        with page.expect_response('**/preview-path') as route:
            page.click('#lowerPass')
        assert route.value.ok,route.value.text()[:150]
        assert route.value.json()['nextEntry']==remaining
        page.wait_for_selector('#cameraPreview:visible',timeout=8000)
        page.focus('#walkTime')
        page.keyboard.press('End')
        page.click('#continueCross',timeout=4000)
        assert page.input_value('#entryDoor')==str(remaining)
    assert not errors,errors
    browser.close()
    http.shutdown()
assert len(actual)==len(expected) and len(actual)>0,(len(actual),len(expected))
for a,b in zip(actual,expected):
    assert a==b,(a,b)
print('OK',len(actual),'fotogramas de 320 × 144 con la paleta, las máscaras y ambos trajes.')
