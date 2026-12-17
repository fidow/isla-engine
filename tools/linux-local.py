"""Compila en Ubuntu 24.04 x64 sin instalar paquetes en el sistema."""
import concurrent.futures,hashlib,os,shlex,shutil,subprocess,sys
from pathlib import Path
from urllib.request import urlopen
root=Path(__file__).resolve().parents[1]
cache=Path.home()/'.cache/isla/ubuntu-24.04'
cache.mkdir(parents=True,exist_ok=True)
sysroot=cache/'sdk'
packages="""g++ python3-pil libx11-dev libxext-dev libxrandr-dev libxcursor-dev libxi-dev
libxfixes-dev libxss-dev libxtst-dev libasound2-dev pkg-config""".split()
def uris(*args):
    out=subprocess.check_output(['apt-get','--print-uris',*args],text=True)
    return [shlex.split(line) for line in out.splitlines() if line.startswith("'")]
missing=uris('--download-only','--no-install-recommends','-y','install',*packages)
names=[row[1].split('_')[0] for row in missing]
deps=uris('download',*names) if names else []
def download(row):
    url,name,size,digest=row
    algo,expected=digest.split(':')
    assert algo in ('SHA512','SHA256') and Path(name).name==name
    path=cache/name
    def valid(content):return len(content)==int(size) and hashlib.new(algo.lower(),content).hexdigest()==expected
    if path.exists() and valid(path.read_bytes()):return path
    rel=url.split('/ubuntu/',1)[1]
    for base in ('https://archive.ubuntu.com/ubuntu/','https://mirrors.edge.kernel.org/ubuntu/','https://security.ubuntu.com/ubuntu/'):
        try:
            with urlopen(base+rel.replace('%2b','+'),timeout=50) as f: content=f.read()
            if valid(content):
                path.write_bytes(content)
                return path
        except OSError as err: last=err
    # Si el espejo ha retirado una revisión, usa el paquete base del índice firmado.
    package=name.split('_')[0]
    for entry in subprocess.check_output(['apt-cache','madison',package],text=True).splitlines():
        if ' noble/' not in entry:continue
        version=entry.split('|')[1].strip()
        fallback=uris('download',package+'='+version)[0]
        if fallback[1]!=name:return download(fallback)
    raise RuntimeError((name,locals().get('last','hash mismatch')))
with concurrent.futures.ThreadPoolExecutor(5) as pool:
    for path in pool.map(download,deps):
        print(path.name,flush=True)
        marker=sysroot/(path.name+'.ok')
        if not marker.exists():
            subprocess.run(['dpkg-deb','-x',path,sysroot],check=True)
            marker.touch()

import tempfile
triplet='x86_64-linux-gnu'
lib=sysroot/'usr/lib'/triplet
for target in [Path('/lib64/ld-linux-x86-64.so.2'),*Path('/usr/lib',triplet).glob('*.so*')]:
    dest=sysroot/'lib64'/target.name if target.parent==Path('/lib64') else lib/target.name
    dest.parent.mkdir(parents=True,exist_ok=True)
    if not os.path.lexists(dest) and target.is_file():dest.symlink_to(target.resolve())
if not os.path.lexists(sysroot/'lib'):(sysroot/'lib').symlink_to('usr/lib')
env=dict(os.environ,PATH=f"{sysroot}/usr/bin:{Path.home()}/.local/bin:"+os.environ['PATH'],
         LD_LIBRARY_PATH=str(lib),PYTHONPATH=str(sysroot/'usr/lib/python3/dist-packages'),
         PKG_CONFIG_LIBDIR=f'{lib}/pkgconfig:{sysroot}/usr/share/pkgconfig',
         PKG_CONFIG_SYSROOT_DIR=str(sysroot),CMAKE_GENERATOR='Ninja',
         CC='gcc',CXX='g++')
with tempfile.TemporaryDirectory(prefix='build-',dir=cache) as folder:
    project=Path(folder)
    for subdir in ('game','engine','assets'):
        shutil.copytree(root/subdir,project/subdir)
    for pattern in ('tools/nativo.sh','tools/ramas.py','tools/recursos.py','CMakeLists.txt','tests/*.cpp','tests/ruta_*.hpp','build/SDL3-3.2.20.zip'):
        for source in root.glob(pattern):
            output=project/source.relative_to(root)
            output.parent.mkdir(exist_ok=True,parents=True)
            shutil.copyfile(source,output)
    env['ISLA_SYSROOT']=str(sysroot)
    subprocess.run(['bash','tools/nativo.sh'],cwd=project,env=env,check=True)
    shutil.copytree(project/'dist/nativo/x86_64',root/'dist/nativo/x86_64',dirs_exist_ok=True)
