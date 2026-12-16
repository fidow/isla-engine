"""Contrasta las mitades del laberinto con sus imágenes y cajas de paso."""
import json
import re
from itertools import product
from pathlib import Path
from PIL import Image

root=Path(__file__).resolve().parents[1]
room=json.loads((root/'game/rooms/0039.json').read_text('utf8'))
objects={o['id']:o for o in room['objects']}
groups=[(range(1,4),range(11,13)),(range(4,9),range(13,17)),(range(9,11),range(17,19))]

def half(script):
    path,=(root/'src/salas').glob(f'DISK_*/LE/LF_0039/RO/LS_{script:04}.sc')
    source=path.read_text('utf8')
    ranges=re.findall(r'getRandomNr\((\d+)\)> \+ (\d+)',source)
    for (limit,first),pair in zip(ranges,groups,strict=False):
        side=pair[script-200]
        assert int(limit)+1==len(side) and int(first)==side.start
    assert len(ranges)>=3
    variants={}
    for m in re.finditer(r'^(\w+): unless \(Local\[0\] == (\d+)\) goto (\w+);',source,re.M):
        label,index,end=m.groups()
        body=source[m.end():source.index('\n'+end+':',m.end())]
        layers=[]
        for row in re.findall(r'drawObject\((\d+),(\d+),(\d+)\)',body):
            obj,x,y=map(int,row)
            image=root/f'assets/objects/0039-{obj:04}.png'
            with Image.open(image) as pic:
                assert pic.size==(objects[obj]['width'],objects[obj]['height'])
                assert 8*x+pic.width<=room['width'] and 8*y+pic.height<=room['height'],row
            layers.append([obj,8*x,8*y])
        areas=[int(i) for i in re.findall(r'setBoxFlags\((\d+),0\)',body)]
        assert layers and areas and all(i<len(room['areas']) for i in areas)
        classes=[int(i) for i in re.findall(r'setClass\((\d+),\[138\]\)',body)]
        assert set(classes)<=set(o for o,x,y in layers)
        variants[int(index)]=dict(source=f'LS{script}/{label}',layers=layers,areas=areas,class138=classes)
    return variants

def catalogue():
    variants={**half(200),**half(201)}
    assert sorted(variants)==list(range(1,19))
    pairs=[list(product(*g)) for g in groups]
    assert list(map(len,pairs))==[6,20,4]
    for group in pairs:
        for l,r in group:
            assert max(x+objects[i]['width'] for i,x,y in variants[l]['layers'])<=320
            assert min(x for i,x,y in variants[r]['layers'])>=320
    # LS204 repite la entrada mediante SC106 si no existe ninguna cueva móvil.
    reload=[]
    starts={}
    for l,r in (p for group in pairs for p in group):
        placed={i:(x,y) for part in (l,r) for i,x,y in variants[part]['layers']}
        choices=[i for i in (510,509,507,508) if i in placed]
        if not choices:
            reload.append([l,r])
            continue
        coords={}
        for i in choices:
            x,y=placed[i]
            dx,dy=objects[i]['approach']
            coords[i]=[x+dx,y+dy]
        coords[538]=objects[538]['approach']
        starts[f'{l}-{r}']=coords
    assert len(starts)+len(reload)==30 and len(reload)==6
    return dict(variants=variants,pairs=pairs,reload=reload,starts=starts)

if __name__=='__main__':
    data=catalogue()
    path=root/'research/laberinto.json'
    path.write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n','utf8')
    print(len(data['variants']),'mitades,',sum(map(len,data['pairs'])),'combinaciones')
