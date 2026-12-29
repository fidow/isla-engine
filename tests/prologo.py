"""Prólogo de SC 149 sobre la distribución web servida en el puerto 8138."""
from color_vga import vga_bytes
from reloj_vga import instalar_reloj
from io import BytesIO
from pathlib import Path
import json
from PIL import Image
from playwright.sync_api import sync_playwright

root = Path(__file__).resolve().parents[1]
palette = json.loads((root/'assets/palettes/0010.json').read_bytes())
with Image.open(root/'assets/backgrounds/0010.png') as sheet:
    sheet.putpalette(vga_bytes(''.join(palette)))
    logo = sheet.convert('RGB').crop((320, 0, 640, 200))
with Image.open(root/'assets/objects/0010-0113.png') as sheet:
    sheet.putpalette(vga_bytes(''.join(palette)))
    title = sheet.convert('RGB')

with sync_playwright() as pw:
    browser = pw.chromium.launch()
    page = browser.new_page(viewport={'width': 950, 'height': 780}, reduced_motion='reduce')
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    instalar_reloj(page)
    page.add_init_script("""
        const attach = AudioNode.prototype.connect;
        AudioNode.prototype.connect = function(target,...args) {
            if (target === this.context.destination && !window.prologueAudio) {
                window.prologueAudio = this.context.createAnalyser();
                attach.call(this,window.prologueAudio);
            }
            return attach.call(this,target,...args);
        };
        window.peak = () => {
            if (!window.prologueAudio) return -1;
            const data = new Float32Array(window.prologueAudio.fftSize);
            window.prologueAudio.getFloatTimeDomainData(data);
            return Math.max(...data.map(Math.abs));
        };
    """)
    page.goto('http://127.0.0.1:8138/')
    page.wait_for_selector('#prologue:enabled', timeout=60000)
    page.add_style_tag(content='canvas {width:640px!important;height:400px!important}')
    page.keyboard.press('v')
    page.wait_for_timeout(500)

    def save():
        page.evaluate("localStorage.removeItem('isla.coast.save')")
        page.click('#save')
        page.wait_for_function("localStorage.getItem('isla.coast.save')!==null",timeout=5000)
        return page.evaluate("localStorage.getItem('isla.coast.save')")

    def snapshot(name):
        with Image.open(BytesIO(page.locator('canvas').screenshot())) as raw:
            frame = raw.convert('RGB').resize((320,200), Image.Resampling.NEAREST)
        frame.save(root/'build'/('prologo-'+name+'.png'))
        return frame

    assert page.locator('#historical, #historicalKeys').count()==0
    assert page.evaluate("typeof Module._historical_toggle==='undefined'")
    page.keyboard.press('F3')
    assert not page.evaluate('Module._prologue_active()')
    # Comparar la partida en el mismo paso de SC 156 a ambos lados de SC 149.
    page.evaluate("holdClock()")
    before = save()
    assert before.split()[2]=='38'
    page.click('#prologue')
    page.wait_for_selector('#save:disabled')
    assert snapshot('negro').getbbox() is None
    # El audio debe seguir el reloj real. Detener SDL justo cuando acaba
    # la presentación para que el mirador no consuma otro sorteo antes del F5.
    page.evaluate("""() => {
        if (!Module._prologue_active()) throw Error("Falta SC 149");
        window.finPortada = new Promise(resolve => {
            const comprobar = () => {
                if (Module._prologue_active()) requestAnimationFrame(comprobar);
                else resolve(holdClock());
            };
            requestAnimationFrame(comprobar);
        });
        releaseClock();
    }""")
    page.wait_for_timeout(4600)
    assert snapshot('logo').tobytes()==logo.tobytes()
    peaks = [page.evaluate('window.peak()')]
    page.wait_for_timeout(7500)
    island = snapshot('isla')
    assert island.crop((0,160,320,181)).getbbox()
    peaks.append(page.evaluate('window.peak()'))
    assert max(peaks)>0.001,peaks
    page.wait_for_timeout(10000)
    screen = snapshot('titulo')
    # Las nubes solo pueden modificar los píxeles fuera de la máscara de OC 113.
    with Image.open(root/'assets/object-masks/0010-0113-1.png') as mask:
        actual = screen.crop((48,24,264,144))
        assert mask.getbbox() and actual.tobytes()!=title.tobytes()
        assert Image.composite(actual,title,mask).tobytes()==title.tobytes()
    page.wait_for_timeout(4400)
    credits = snapshot('creditos')
    assert credits.crop((0,150,320,200)).tobytes()!=screen.crop((0,150,320,200)).tobytes()
    page.wait_for_selector('#save:enabled',timeout=90000)
    page.evaluate('window.finPortada')
    assert save()==before
    page.keyboard.press('F6')
    page.wait_for_selector('#save:disabled')
    page.keyboard.press('Escape')
    page.wait_for_selector('#save:enabled')
    assert save()==before and not errors,errors
    browser.close()
    print('OK tema 110, logo, isla, título, créditos, retorno y Esc')
