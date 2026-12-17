"""Compila una copia mínima en un directorio nuevo. Sólo usa el SDK y SDL externos."""
import os,shutil,subprocess,tempfile,zipfile,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
env=dict(os.environ,EMSDK=str(root/'build/emsdk'))
out=root/'build'/os.environ.get('ISLA_VERIFY_DIR','verificacion')
out.mkdir(parents=True,exist_ok=True)
with tempfile.TemporaryDirectory(prefix='isla-') as name:
    project=Path(name)
    if source_zip:=env.get('ISLA_SOURCE_ZIP'):
        source_zip=Path(source_zip)
        with zipfile.ZipFile(source_zip) as source:
            assert source.namelist() and not source.testzip()
            assert all(path.startswith(source_zip.stem+'/') and '..' not in Path(path).parts for path in source.namelist())
            source.extractall(project)
        project=project/source_zip.stem
        patterns=[]
    else:
        for folder in ('engine','game','assets'):
            shutil.copytree(root/folder,project/folder)
        patterns=['CMakeLists.txt','tools/ramas.py','tools/recursos.py','tools/validar_inicio.py','tools/motor.ps1','tests/*.cpp','tests/ruta_*.hpp']
    for pattern in [*patterns,'build/SDL3-3.2.20.zip']:
        for source in root.glob(pattern):
            dest=project/source.relative_to(root)
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(source,dest)
    assert not list(project.rglob('*.exe'))
    print('Proyecto aislado',project,flush=True)
    for platform in sys.argv[1:] or ['web','windows']:
        with (out/(platform+'.log')).open('w',encoding='utf8') as log:
            subprocess.run(['pwsh','-NoProfile','-File','tools/motor.ps1',platform,'-Package'],
                       env=env,cwd=project,stdout=log,stderr=subprocess.STDOUT,check=True)
        for archive in (project/'dist/nativo').glob('*.zip'):
            with zipfile.ZipFile(archive) as z:
                assert not z.testzip()
                files={Path(p).name for p in z.namelist() if not p.endswith('/')}
                print(archive.name,sorted(files),flush=True)
                assert files in ({'isla.exe','SDL3.txt'},{'isla.wasm','isla.js','index.html','SDL3.txt'})
                if 'isla.wasm' in files:
                    wasm=z.read(next(p for p in z.namelist() if p.endswith('isla.wasm')))
                    assert wasm[:4]==b'\0asm'
            shutil.copyfile(archive,out/archive.name)
    assert len(list((project/'dist/nativo').glob('*.zip')))==len(sys.argv[1:] or ['web','windows'])
