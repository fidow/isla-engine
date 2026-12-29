"""SC 57. Comprueba en Chromium el primer plano y la vuelta a la puerta del gimnasio."""
from color_vga import vga_bytes
from pathlib import Path
import io,json
from PIL import Image
from playwright.sync_api import sync_playwright
from tipografia import speech_pattern

root=Path(__file__).resolve().parents[1]
assets=root/'assets'
lines=json.loads((root/'game/dialogues/gimnasio.json').read_bytes())
palette=[tuple(vga_bytes(c)) for c in json.loads((assets/'palettes/0076.json').read_bytes())]
def tile(image,box):
    with Image.open(assets/image) as source:
        return [palette[index] for index in source.crop(box).getdata()]

# El humo pasa a la izquierda de la cara. La franja derecha distingue las tres expresiones.
region=(206,36,246,92)
neutral=tile('backgrounds/0076.png',region)
laugh,story=[tile(f'objects/0076-{n:04}.png',(38,4,78,60)) for n in (796,797)]
assert neutral!=laugh and laugh!=story and story!=neutral

with sync_playwright() as pw:
    browser=pw.chromium.launch()
    page=browser.new_page(viewport={'width':800,'height':700})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_function("!document.querySelector('#save').disabled")
    canvas=page.locator('canvas')
    page.add_style_tag(content="main,canvas{width:640px!important} canvas{height:400px!important}")
    canvas.evaluate("c=>{c.parentElement.style.width='640px';c.parentElement.style.height='400px'}")
    def key(k,delay=160):
        page.keyboard.press(k)
        page.wait_for_timeout(delay)
    def click(x=70,y=90,delay=140):
        box=canvas.bounding_box()
        canvas.click(position={'x':(x+.5)*box['width']/320,'y':(y+.5)*box['height']/200})
        page.wait_for_timeout(delay)
    def frame(name):
        pixels=canvas.screenshot(path=root/'build'/('gym-'+name+'.png'))
        return Image.open(io.BytesIO(pixels)).convert('RGB').resize((320,200), Image.Resampling.NEAREST)
    def check(name,expected):
        image=frame(name)
        assert list(image.crop(region).getdata())==expected,name
        if name in ('portrait','guts','skipped'):
            cue='better' if name=='portrait' else 'guts'
            pattern=speech_pattern(lines[cue][0],180,10)
            assert all(image.getpixel(p)==palette[10 if value==1 else 0] for p,value in pattern.items()),name
        return image
    key('v',600)
    page.click('#save')
    state=page.evaluate("localStorage.getItem('isla.coast.save')").split()
    assert state[:3]==['ISLA','23','38']
    state[2:5]=['43','136','89']
    state[7]='1'
    state[-60]='1'
    state[-10]='3'
    state[-6]='1'
    def visit():
        page.evaluate("record=>localStorage.setItem('isla.coast.save',record)",' '.join(state)+'\n')
        page.click('#load')
        page.wait_for_timeout(1700)
        key('o')
        click(135,73,2800)
        key('Escape')
        key('1')
        # Sin conocer a Carla hay tres intervenciones antes del primer plano.
        click(delay=320);click();click(delay=250)
        check('portrait',neutral)
    visit()
    click(delay=550)
    check('you',neutral)
    click(delay=330)
    check('laugh',laugh)
    click();click();click(delay=200)
    check('story',story)
    click();click();click(delay=650)
    check('digress',neutral)
    click()
    last=check('guts',neutral)
    click()
    exterior=frame('outside')
    assert list(exterior.crop(region).getdata())!=neutral
    key('Escape')
    visit()
    key('Escape')
    skipped=check('skipped',neutral)
    # Aislar el texto verde del humo animado que pasa por detrás.
    def letters(image):
        return {i for i,(r,g,b) in enumerate(image.crop((75,8,290,21)).getdata())
                if g>r+50 and g>b+50}
    assert letters(last) and letters(skipped)==letters(last)
    click()
    assert frame('return').crop((0,144,320,200)).tobytes()==exterior.crop((0,144,320,200)).tobytes()
    assert not errors,errors
    browser.close()
    print('OK primer plano, tres expresiones, omisión y regreso al gimnasio')
