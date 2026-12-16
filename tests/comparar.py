"""Compara el contenido de los paquetes normales y aislados, sin fechas de ZIP."""
from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
import sys,os
root=Path(__file__).resolve().parents[1]
def hashes(path):
    with ZipFile(path) as z:
        assert not z.testzip()
        return {name.partition('/')[2]:sha256(z.read(name)).hexdigest() for name in z.namelist() if not name.endswith('/')}
for platform in sys.argv[1:] or ['web','Windows']:
    path=max((root/'dist/nativo').glob(f'Isla-*-{platform}-*.zip'),key=lambda p:p.stat().st_mtime_ns)
    local=hashes(path)
    fresh=hashes(root/'build'/os.environ.get('ISLA_VERIFY_DIR','verificacion')/path.name)
    assert local and local==fresh,(path,local,fresh)
    for name,digest in local.items():print(name,digest)
