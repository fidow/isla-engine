"""Comprueba los planos de objetos emitidos por el compilador del juego."""
import json,sys
from collections import Counter
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'tools'))
import recursos

# Observar una compilación completa, incluidas las llamadas recursivas a bitmap.
original=recursos.bitmap
images={}
declarations={}
offsets={}
def collect(line):
    if line.startswith('inline constexpr const Byte* '):
        key,offset=line.split('Byte* ')[1].split('=::isla::art::store.pixels+')
        offsets[key]=int(offset.rstrip(';'))
    if line.startswith('inline constexpr Bitmap '):
        key,fields=line.split('Bitmap ')[1].split('{',1)
        declarations[key]=fields.rstrip('};').split(',')
def record(name,path,*args,**kwargs):
    original(name,path,*args,**kwargs)
    # Comprobar cada imagen, incluidas las máscaras y las referencias repetidas.
    with Image.open(root/'assets'/path) as source:
        expected=bytes(source.getdata())
        assert tuple(map(int,declarations[name][:2]))==source.size,path
    start=offsets[declarations[name][2]]
    assert recursos.pixels[start:start+len(expected)]==expected,path
    if not path.startswith('objects/'):return
    key=Path(path).stem
    with Image.open(root/'assets'/path) as img:size=img.size
    count=len(json.loads((root/'game/rooms'/f'{key[:4]}.json').read_bytes())['masks'])
    data=declarations[name]
    link=data[5]
    for depth in range(1,count+1):
        assert link.startswith('&'),(path,depth)
        plane=declarations[link[1:]]
        assert tuple(map(int,plane[:2]))==size and plane[5]=='nullptr'
        assert plane[2]==f'{name}Mask{depth}Data'
        link=plane[4]
    assert link=='nullptr'
    images[key]=count
recursos.bitmap=record
recursos.emit=collect
recursos.export()
counts=Counter(images.values())
# Las 18 imágenes de la antigua sala 90 no forman parte del juego.
assert all(not key.startswith('0090-') for key in images)
assert {'0007-0091','0007-0904','0045-0967','0053-0996','0072-0759'} <= images.keys()
assert counts=={0:73,1:416,2:79},counts
print(len(images),'imágenes distintas,',sum(images.values()),'planos de objeto,',counts)
