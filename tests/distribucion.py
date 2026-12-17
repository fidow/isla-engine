"""Verifica paquetes de desarrollo y, opcionalmente, macOS y el servidor de pruebas."""
from hashlib import sha256
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile
import tarfile,sys,json,re,plistlib

root=Path(__file__).resolve().parents[1]
folder=root/'dist/nativo'
version=re.search(r'set\(CPACK_PACKAGE_VERSION ([\d.]+)\)',(root/'CMakeLists.txt').read_text('utf8'))[1]
prefix='Isla-'+version+'-'
report={'version':version,'archives':{}}
def digest(data):
    return sha256(data).hexdigest()

def inspect(path):
    name=path.name.removesuffix('.tar.gz').removesuffix('.zip')
    if path.suffix=='.zip':
        with ZipFile(path) as archive:
            members=[i for i in archive.infolist() if not i.is_dir()]
            files={i.filename:archive.read(i) for i in members}
    else:
        with tarfile.open(path) as archive:
            members=[m for m in archive if not m.isdir()]
            assert all(m.isfile() for m in members)
            files={m.name:archive.extractfile(m).read() for m in members}
    assert len(files)==len(members)>0
    assert all(p.startswith(name+'/') and '..' not in p.split('/') for p in files)
    report['archives'][path.relative_to(folder).as_posix()]={
        'sha256':digest(path.read_bytes()),'files':len(files)}
    return {p.partition('/')[2]:data for p,data in files.items()}

sources=inspect(folder/(prefix+'fuentes.zip'))
required={'CMakeLists.txt','engine/platform/main.cpp','tools/ramas.py','tools/recursos.py','tools/validar_inicio.py','tools/fuentes.py',
          'editor/servidor.py','editor/salas.js','game/web/index.html','game/partida.hpp'}
required.update({'tests/recorrido.cpp','tests/recorrido_web.py'})
required.update(p.relative_to(root).as_posix() for p in (root/'tests').glob('ruta_*.hpp'))
assert required<=sources.keys(),required-sources.keys()
for filename,data in sources.items():
    p=Path(filename)
    assert p.suffix.lower() not in {'.lec','.lfl','.sc','.exe','.wasm','.dll','.com','.bat'},p
    assert p.parts[0] in ('assets','game','engine','docs','editor','tools','tests','CMakeLists.txt','README.md')
    if filename!='README.md':assert (root/p).read_bytes()==data,filename
for tree in ('engine','game','assets'):
    for path in (root/tree).rglob('*'):
        if path.suffix in ('.hpp','.cpp','.json','.png','.mid','.html'):
            assert path.relative_to(root).as_posix() in sources,path

# Verificar el inventario real de audio, incluidas las versiones alternativas.
def ids(directory,suffix):
    return {int(Path(f).stem) for f in sources if Path(f).parent.as_posix()==directory and f.endswith(suffix)}
effects=ids('assets/sounds','.json')
ad=ids('assets/music','.json')
ro=ids('assets/music/roland','.json')
assert len(effects)==70 and {2,3}<=effects
assert ad==ids('assets/music','.mid')=={53,*range(100,119)}
assert ro==ids('assets/music/roland','.mid')==set(range(150,169))
assert len(effects|ad|ro)==109
report['editable_audio']={'ad_effects':len(effects),'ad_scores':len(ad),'ro_scores':len(ro)}
win=inspect(folder/(prefix+'Windows-x64.zip'))
linux=inspect(folder/'x86_64'/(prefix+'Linux-x86_64.tar.gz'))
web=inspect(folder/(prefix+'web-wasm32.zip'))
license_file='licenses/SDL3.txt'
assert set(win)=={license_file,'isla.exe'}
assert set(linux)=={license_file,'isla'}
assert set(web)=={license_file,'isla.js','index.html','isla.wasm'}
assert win[license_file]==web[license_file]==linux[license_file]
assert linux['isla'][:6]==b'\x7fELF\x02\x01' and linux['isla'][18:20]==b'\x3e\x00'
assert win['isla.exe'].startswith(b'MZ')
assert web['isla.wasm'].startswith(b'\0asm')
report['binaries']={name:digest(files[name]) for files,name in
                    [(win,'isla.exe'),(linux,'isla'),(web,'isla.wasm')]}
if '--macos' in sys.argv:
    for cpu,cputype in [('arm64',0x0100000c),('x86_64',0x01000007)]:
        mac=inspect(folder/cpu/(prefix+f'macOS-{cpu}.zip'))
        bundle='isla.app/Contents/'
        assert mac[license_file]==win[license_file]
        assert all(name==license_file or name.startswith(bundle) for name in mac)
        info=plistlib.loads(mac[bundle+'Info.plist'])
        assert info['CFBundleExecutable']=='isla' and info['CFBundlePackageType']=='APPL'
        assert info['CFBundleIdentifier']=='local.isla.costa'
        binary=mac[bundle+'MacOS/isla']
        # Mach-O de 64 bits, arquitectura anunciada y tipo MH_EXECUTE.
        assert binary[:4]==bytes.fromhex('cf fa ed fe')
        assert int.from_bytes(binary[4:8],'little')==cputype,cpu
        assert int.from_bytes(binary[12:16],'little')==2
        report['binaries']['macOS-'+cpu]=digest(binary)
if '--compilacion' in sys.argv:
    assert (root/'build/isla-windows-x64/Release/isla.exe').read_bytes()==win['isla.exe']
    for name in ('isla.js','isla.wasm'):
        assert (root/'build/isla-web/web'/name).read_bytes()==web[name],name
    assert (root/'game/web/index.html').read_bytes()==web['index.html']
    report['local_build_verified']=['Windows','web']
if '--servidor' in sys.argv:
    for name in ('index.html','isla.js','isla.wasm'):
        with urlopen('http://127.0.0.1:8138/'+name,timeout=10) as response:
            assert response.read()==web[name],name
    report['served_web_verified']=True
output=folder/(prefix+'verificacion.json')
output.write_text(json.dumps(report,indent=2)+'\n','utf8')
print(output)
