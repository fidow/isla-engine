"""Sonda sin escrituras de memoria para la copia VGA del usuario y js-dos local."""
import argparse
from pathlib import Path
import base64
import contextlib
import io
import json
import re
import threading
import time
import zipfile
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from playwright.sync_api import sync_playwright

from analizar import unpack

ROOT = Path(__file__).resolve().parents[1]


def payload(source, vendor, js):
    files = sorted(f for f in source.iterdir() if f.is_file())
    exe, = [f for f in files if f.suffix.lower() == '.exe']
    image, _ = unpack(exe.read_bytes())
    ds = int.from_bytes(image[0x14b86:0x14b88], 'little') * 16
    if len(image) < 0x14b88 or not ds or not any(f.suffix.lower() == '.lec' for f in files):
        raise ValueError('Se requiere la edición VGA estudiada')
    sig = {'sig': list(image[0xe64:0xe64+23]), 'pc': 0xe64, 'ds': ds}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, 'w', compression=zipfile.ZIP_DEFLATED) as z:
        for f in files:
            if f == exe or f.suffix.lower() in ('.lec', '.lfl'):
                z.write(f,f.name.upper())
    html = '''<html><meta charset=utf-8><style>body{margin:0}canvas{image-rendering:pixelated}</style>
    <canvas id="game" tabindex="0"></canvas><script src="/vendor/js-dos.js"></script>
    <script src="/probe.js"></script></html>'''
    data = {'/': ('text/html',html.encode()), '/probe.js': ('text/javascript',js.encode()),
            '/disk.zip': ('application/zip',buf.getvalue())}
    for name in ('js-dos.js','wdosbox.js','wdosbox.wasm.js'):
        data['/vendor/'+name] = ('application/wasm' if 'wasm' in name else 'text/javascript',
                               (vendor/name).read_bytes())
    return data, dict(sig,exe=exe.name.upper())


@contextlib.contextmanager
def serve(data):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self,*args):
            pass

        def do_GET(self):
            path = self.path.partition('?')[0]
            if path not in data:
                self.send_error(404)
                return
            mime, raw = data[path]
            self.send_response(200)
            self.send_header('Content-Type',mime)
            self.send_header('Content-Length',str(len(raw)))
            self.send_header('Cache-Control','no-store')
            self.end_headers()
            self.wfile.write(raw)
    with ThreadingHTTPServer(('127.0.0.1',0),Handler) as server:
        thread = threading.Thread(target=server.serve_forever)
        thread.start()
        try:
            yield 'http://127.0.0.1:'+str(server.server_port)+'/'
        finally:
            server.shutdown()
            thread.join()


@contextlib.contextmanager
def launch(data):
    with serve(data) as url, sync_playwright() as pw:
        browser = pw.chromium.launch()
        try:
            page = browser.new_page(viewport={'width':960,'height':650},service_workers='block')
            page.route('**/*',lambda route:route.continue_() if route.request.url.startswith(url) else route.abort())
            errors = []
            page.on('pageerror', lambda error: errors.append(error))
            page.goto(url)
            yield page
            if errors:
                raise errors[0]
        finally:
            browser.close()


class Session:
    def __init__(self, page, options, out):
        self.page, self.out = page, out
        self.t, self.state = 0, {}
        self.log = (out/'traza.jsonl').open('w',encoding='utf-8')
        try:
            page.evaluate('session.begin',options)
            self.advance(500)
        except Exception:
            self.log.close()
            raise

    def write(self, records):
        for row in records:
            data = row.pop('png',None)
            if data:
                (self.out/f"vga-{row['frame']:05d}.png").write_bytes(base64.b64decode(data))
            self.log.write(json.dumps(row,separators=(',',':'))+'\n')

    def advance(self, dt):
        goal = self.t + dt
        timeout = time.monotonic() + 50
        while self.t < goal:
            pack = self.page.evaluate('session.advance',goal)
            self.state = pack['state']
            self.t = self.state['ms']
            self.write(pack['records'])
            if not pack['ready']:
                self.page.wait_for_timeout(12)
            if time.monotonic() > timeout:
                raise TimeoutError(('reanudación del emulador',self.t,goal))
        return self.state

    def wait(self, test, limit=12000, interval=100):
        end = self.t + limit
        while not test(self.state):
            if self.t >= end:
                self.capture('limite')
                raise TimeoutError((self.t,self.state))
            self.advance(interval)
        return self.state

    def capture(self, name):
        s=self.state
        print(name,self.t,s['room'],s['actors'][0][2:8],s['cam'],s['cursor'],s['msg'],flush=True)
        self.write([dict(s,type='mark',name=name)])
        url = self.page.evaluate("document.getElementById('game').toDataURL('image/png')")
        png = base64.b64decode(url.split(',',1)[1])
        if png[16:24] != bytes.fromhex('00000140000000c8'):
            raise RuntimeError('El lienzo no es de 320 × 200')
        (self.out/(name+'.png')).write_bytes(png)
        self.log.flush()

    def event(self, **args):
        if self.state.get('room') != 90:
            self.write([dict(type='event',ms=self.t,frame=self.state.get('frame'),**args)])
        self.page.evaluate('session.event',args)

    def key(self, code, hold=120):
        self.event(key=code,down=True)
        self.advance(hold)
        self.event(key=code,down=False)
        self.advance(300)

    def move(self,x,y):
        if not (0 <= x < 320 and 0 <= y < 200):
            raise ValueError((x,y))
        for _ in range(3):
            if self.state['cursor'] == [x,y]:
                return
            self.event(x=x,y=y)
            self.advance(150)
        if self.state['cursor'] != [x,y]:
            raise ValueError(('cursor',x,y,self.state['cursor']))

    def click(self,x,y,right=False):
        self.move(x,y)
        self.event(button=2 if right else 0,down=True)
        self.advance(120)
        self.event(button=2 if right else 0,down=False)

    def presentation(self, greeting, fast):
        self.advance(11500)
        if self.state.get('room') != 90:
            raise RuntimeError('No se reconoce la pantalla inicial de esta copia')
        self.key(13)
        self.advance(2200)
        # El usuario introduce el saludo de su copia mediante el teclado del programa.
        for char in greeting:
            self.key(ord(char))
        self.wait(lambda s:s['room']==10,18000)
        self.advance(3500)
        self.capture('prologo')
        if fast:
            self.key(27)
        self.wait(lambda s:s['room']==38,125000,400)
        self.advance(880)
        self.capture('mirador')
        if fast:
            # La sala puede estar cargando todavía en el primer repintado.
            self.advance(800)
            self.key(27)
        self.wait(lambda s:s['room']==96,90000,300)
        self.advance(850)
        self.capture('cartela')
        if fast:
            self.key(27)
        self.wait(lambda s:s['room']==33,18000)
        self.advance(14500)
        self.capture('muelle')

    def bar(self):
        for i in range(4):
            self.click(250,128)
            self.advance(4800)
            self.capture(f'paseo-{i+1}')
        self.click(715-self.state['cam'],100,True)
        self.advance(3300)
        self.capture('puerta')
        self.click(715-self.state['cam'],100)
        self.advance(6000)
        self.capture('bar')
        if self.state['room'] != 28:
            raise RuntimeError('No se alcanzó la taberna')

    def pan(self):
        self.click(313,65)
        self.advance(5880)
        self.capture('barrido-6s')
        self.advance(3000)
        self.capture('barrido-fin')
        if self.position() != (28,330,137,320):
            raise RuntimeError('No se completó el barrido')

    def portrait(self):
        self.click(105,90,True)
        self.advance(4000)
        self.capture('retrato')
        self.advance(12500)
        self.capture('menu')
        self.key(52)
        self.wait(lambda s:s['room']==28 and s['effect']==129,30000)
        self.advance(3300)
        self.capture('regreso')

    def position(self):
        return self.state['room'], *self.state['actors'][0][2:4], self.state['cam']

    def save_load(self):
        # El disco temporal parte vacío de partidas. Solo se usa la interfaz F5.
        before = self.position()
        self.key(116)
        self.advance(1200)
        self.click(267,54)
        self.advance(1400)
        for char in 'VGA':
            self.key(ord(char))
        self.capture('nombre')
        self.click(267,68)
        self.advance(1400)
        self.click(267,68)
        self.advance(4700)
        self.capture('guardado')
        if before != (28,66,126,0) or before != self.position():
            raise RuntimeError('Estado inicial inesperado')
        self.pan()
        self.key(116)
        self.advance(1100)
        self.click(267,68)
        self.advance(1200)
        self.capture('cargar')
        self.click(267,68)
        self.advance(4700)
        self.capture('restaurado')
        if before != self.position() or self.state['userput'] != 1:
            raise RuntimeError('No se volvió al estado guardado')

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--datos', type=Path, required=True, help='Carpeta de la copia local')
    parser.add_argument('--vendor', type=Path, default=ROOT/'web/vendor')
    parser.add_argument('--ciclos', type=int, default=2000)
    parser.add_argument('--ruta', choices=['barrido','retrato','guardar'], default='barrido')
    parser.add_argument('--rapido', action='store_true', help='Saltar prólogo y cartela con Escape')
    parser.add_argument('--fotogramas', action='store_true', help='Guardar cada repintado como PNG')
    parser.add_argument('--saludo', help='Entrada de cuatro cifras aceptada por tu copia')
    parser.add_argument('--salida', help='Sufijo de la carpeta de resultados bajo build/')
    args = parser.parse_args()
    greeting = args.saludo or input('Introduce el saludo que acepta tu copia > ')
    if not re.fullmatch('[0-9]{4}',greeting):
        parser.error('El saludo debe contener cuatro cifras')
    name = args.salida or f'{args.ruta}-{args.ciclos}'
    if not re.fullmatch('[a-zA-Z0-9_-]{1,60}',name) or not 1500 <= args.ciclos <= 6000:
        parser.error('Revisa el sufijo de salida y la frecuencia de emulación')
    out = ROOT/'build'/('partida_web_'+name)
    out.mkdir(parents=True,exist_ok=True)
    js = Path(__file__).with_suffix('.js').read_text(encoding='utf-8')
    data, options = payload(args.datos,args.vendor,js)
    options.update(cycles=args.ciclos,frames=args.fotogramas,
                   vars=[1,2,3,4,11,12,13,14,19,20,21,25,33,44,45,46,47,49,81,101,114,181,193,195,294])
    meta = dict(route=args.ruta,cycles=args.ciclos,fast=args.rapido,frames=args.fotogramas)
    with launch(data) as page:
        session = Session(page,options,out)
        try:
            session.write([{'type':'start',**meta}])
            session.presentation(greeting,args.rapido)
            session.bar()
            if args.ruta == 'retrato':
                session.portrait()
            elif args.ruta == 'guardar':
                session.save_load()
            else:
                session.pan()
            session.write([{'type':'done','ms':session.t,'frame':session.state['frame']}])
        finally:
            session.log.close()


if __name__ == '__main__':
    main()
