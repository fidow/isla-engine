"""Mide los dos canales que SDL envía al navegador en el bar y al volver al mirador."""
import argparse
import base64
from pathlib import Path
import wave
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit

from playwright.sync_api import sync_playwright


def check_recording(page):
    # Comparar la forma de onda a la salida de SDL, incluso si el navegador
    # remuestrea. Buscar el fragmento evita depender del retardo del dispositivo.
    path = Path(__file__).resolve().parents[1] / 'assets/hd/taberna.wav'
    with wave.open(str(path), 'rb') as wav:
        reference = base64.b64encode(wav.readframes(44100 * 5)).decode('ascii')
    match = page.evaluate("""encoded => {
        const bytes=Uint8Array.from(atob(encoded), c=>c.charCodeAt(0));
        const source=new Int16Array(bytes.buffer);
        const ratio=44100/stereo[0].context.sampleRate;
        const [l,r]=window.loudest;
        const offsets=[];
        let power=0, best=0;
        for(let i=0;i<l.length;i+=13){
            offsets.push(2*Math.round(i*ratio));
            power+=l[i]**2+r[i]**2;
        }
        const stop=source.length-offsets[offsets.length-1];
        for(let start=0;start<stop;start+=2){
            let dot=0, norm=0;
            for(let j=0;j<offsets.length;j++){
                const k=start+offsets[j], left=source[k], right=source[k+1];
                dot+=left*l[j*13]+right*r[j*13];
                norm+=left*left+right*right;
            }
            if(norm>0)best=Math.max(best,dot/Math.sqrt(power*norm));
        }
        return best;
    }""", reference)
    print(f'Correlación estéreo con taberna.wav {match:.5f}', flush=True)
    assert match > .94, 'El navegador no reproduce la grabación del bar'


def run(browser, url):
    page = browser.new_page(viewport={'width': 1400, 'height': 970})
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.add_init_script("""
        const direct=AudioNode.prototype.connect;
        AudioNode.prototype.connect=function(destination,...args){
            if(destination===this.context.destination && !window.stereo){
                const split=this.context.createChannelSplitter(2);
                window.stereo=[this.context.createAnalyser(),this.context.createAnalyser()];
                direct.call(this,split);
                for(let i=0;i<2;++i){
                    stereo[i].fftSize=2048;
                    direct.call(split,stereo[i],i,0);
                }
            }
            return direct.call(this,destination,...args);
        };
        window.levels=async()=>{
            const l=new Float32Array(2048), r=new Float32Array(2048);
            let peak=0, mid=0, side=0;
            for(let i=0;i<24;i++){
                stereo[0].getFloatTimeDomainData(l);
                stereo[1].getFloatTimeDomainData(r);
                const previous=peak;
                for(let j=0;j<l.length;++j){
                    peak=Math.max(peak,Math.abs(l[j]),Math.abs(r[j]));
                    mid+=(l[j]+r[j])**2;
                    side+=(l[j]-r[j])**2;
                }
                if(peak>previous)window.loudest=[l.slice(),r.slice()];
                await new Promise(resolve=>setTimeout(resolve,30));
            }
            return [peak,Math.sqrt(mid/(4*24*2048)),Math.sqrt(side/(4*24*2048))];
        };
    """)
    parts = urlsplit(url)
    query = dict(parse_qsl(parts.query))
    query['hd'] = '1'
    page.goto(urlunsplit(parts._replace(query=urlencode(query))))
    page.wait_for_selector('#hd[aria-pressed=true]:enabled', timeout=60000)
    page.locator('#canvas').focus()

    def measure(label, status, spatial=False):
        page.wait_for_function(
            "s=>window.stereo && document.querySelector('#audio').textContent===s", arg=status, timeout=10000)
        page.wait_for_timeout(500)
        peak, mid, side = page.evaluate('levels()')
        print(f'{label} pico {peak:.5f}, centro {mid:.5f}, lateral {side:.5f}', flush=True)
        if status != 'Música en curso':
            assert peak == 0
        else:
            assert .01 < peak < 1 and mid > .005
            if spatial:
                assert .02 < side/mid < .6, (label, mid, side)
            else:
                assert side < .000001
        assert not errors, errors

    page.keyboard.press('v')
    page.wait_for_timeout(400)
    page.keyboard.press('F8')
    page.keyboard.press('3')
    measure('Bar HD', 'Música en curso', True)
    check_recording(page)
    page.click('#hd')
    page.wait_for_selector('#hd[aria-pressed=false]')
    measure('Bar clásico', 'Música en curso')
    page.click('#hd')
    page.wait_for_selector('#hd[aria-pressed=true]')
    measure('Bar HD de nuevo', 'Música en curso', True)
    page.click('#music')
    measure('Silencio', 'Audio silenciado')
    page.click('#music')
    measure('Reanudar', 'Música en curso', True)
    page.keyboard.press('Space')
    measure('Pausa', 'Música en pausa')
    page.keyboard.press('Space')
    measure('Continuar', 'Música en curso', True)
    page.keyboard.press('F9')
    measure('Mirador', 'Sin música en esta escena')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url')
    with sync_playwright() as pw:
        browser = pw.chromium.launch(args=['--enable-unsafe-swiftshader'])
        try:
            run(browser, parser.parse_args().url)
        finally:
            browser.close()
