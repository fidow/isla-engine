"""Sirve el último paquete completo en local, incluso durante un nuevo enlace."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from zipfile import ZipFile, BadZipFile
from hashlib import sha256
import argparse

folder=Path(__file__).resolve().parents[1]/'dist/nativo'
types={'index.html':'text/html; charset=utf-8','isla.js':'text/javascript','isla.wasm':'application/wasm'}
required=frozenset(types)
types['isla.hd']='application/octet-stream'

class Release:
    def __init__(self):
        self.files={}
        self.stamp=None
        self.refresh()

    def refresh(self):
        try:
            path=max(folder.glob('Isla-*-web-wasm32.zip'),key=lambda p:p.stat().st_mtime_ns)
            stamp=path,path.stat().st_mtime_ns
            if stamp==self.stamp:return
            with ZipFile(path) as z:
                files={Path(p).name:z.read(p) for p in z.namelist() if Path(p).name in types}
            if not required<=files.keys() or not files['isla.wasm'].startswith(b'\0asm'):
                raise ValueError('Paquete incompleto')
            self.files,self.stamp=files,stamp
            print(path.name,sha256(files['isla.wasm']).hexdigest(),flush=True)
        except (ValueError,OSError,BadZipFile):
            if not self.files:raise

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        name=self.path.partition('?')[0][1:] or 'index.html'
        if name not in self.server.release.files:
            self.send_error(404)
            return
        if name=='index.html':self.server.release.refresh()
        data=self.server.release.files[name]
        self.send_response(200)
        self.send_header('Content-Type',types[name])
        self.send_header('Content-Length',str(len(data)))
        self.send_header('Cache-Control','no-store')
        self.end_headers()
        self.wfile.write(data)

if __name__=='__main__':
    args=argparse.ArgumentParser(description=__doc__)
    args.add_argument('--port',type=int,default=8138)
    port=args.parse_args().port
    with ThreadingHTTPServer(('127.0.0.1',port),Handler) as server:
        server.release=Release()
        print(f'http://127.0.0.1:{port}/',flush=True)
        server.serve_forever()
