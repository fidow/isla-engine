"""Prueba del paquete distribuible en X11 sin mostrar una ventana en el escritorio."""
from pathlib import Path
import tempfile,tarfile,os,subprocess,hashlib
root=Path(__file__).resolve().parents[1]
archive=max((root/'dist/nativo/x86_64').glob('Isla-*-Linux-x86_64.tar.gz'),key=lambda f:f.stat().st_mtime_ns)
with tempfile.TemporaryDirectory() as folder,tarfile.open(archive) as package:
    files={Path(m.name).name:m for m in package.getmembers() if m.isfile()}
    assert set(files)=={'isla','SDL3.txt'} and files['isla'].mode&0o111
    binary=Path(folder)/'isla'
    binary.write_bytes(package.extractfile(files['isla']).read())
    binary.chmod(0o700)
    header=binary.read_bytes()[:20]
    assert header[:6]==b'\x7fELF\x02\x01' and header[18:20]==b'\x3e\x00'
    env=dict(os.environ,SDL_VIDEO_DRIVER='x11',SDL_RENDER_DRIVER='software',HOME=folder)
    for name in ('LD_LIBRARY_PATH','LD_PRELOAD','PYTHONPATH'):env.pop(name,None)
    dyn=subprocess.check_output(['readelf','-d',binary],text=True,env=env)
    assert 'RPATH' not in dyn and 'RUNPATH' not in dyn and 'libSDL' not in dyn,dyn
    subprocess.run(['xvfb-run','-a',str(binary),'--smoke-test'],env=env,cwd=folder,timeout=30,check=True)
    print(archive.name,'X11 OK',hashlib.sha256(binary.read_bytes()).hexdigest())
