"""Fondos indexados y sustituciones de color del modo 4."""
from base64 import b64encode
import hashlib
import json
import re

if __package__:
    from .caminos import require
else:
    from caminos import require


def source(name):
    return '0058' if name=='0215' else name


def exists(assets,name):
    if not isinstance(name,str) or not re.fullmatch('[0-9]{4}',name):
        return False
    key=source(name)
    paths=(assets/f'backgrounds/{key}.png',assets/f'palettes/{key}.json')
    return all(not p.is_symlink() and p.is_file() for p in paths)


def title(rooms,name):
    if name=='0215':
        return 'Claro de los pétalos'
    file=rooms/(name+'.json')
    if file.is_symlink() or not file.is_file():
        return name
    return json.loads(file.read_bytes()).get('name') or name


def catalog(rooms,assets):
    names={p.stem for p in (assets/'backgrounds').glob('*.png') if exists(assets,p.stem)}
    if '0058' in names:
        names.add('0215')
    return [dict(id=name,name=title(rooms,name)) for name in sorted(names)]


def read(rooms):
    path=rooms.parent/'colores_modo4.json'
    require(not path.is_symlink(),'El archivo de colores no puede ser un enlace.')
    raw=path.read_bytes()
    data=json.loads(raw)
    require(isinstance(data,dict),'Revisa el archivo de colores.')
    return path,raw,hashlib.sha256(raw).hexdigest(),data


def preview(rooms,assets,name):
    from PIL import Image
    require(exists(assets,name),'Fondo desconocido.')
    _,_,revision,data=read(rooms)
    key=source(name)
    palette=json.loads((assets/f'palettes/{key}.json').read_bytes())
    require(isinstance(palette,list) and len(palette)==256 and
            all(isinstance(s,str) and re.fullmatch('[a-fA-F0-9]{6}',s) for s in palette),
            'Se necesita una paleta de 256 colores hexadecimales.')
    if name=='0215':
        # La variante de bosque yellowFlowers usa dos colores propios.
        palette[196:198]=palette[176:178]
    with Image.open(assets/f'backgrounds/{key}.png') as image:
        require(image.mode=='P','Se necesita un fondo de color indexado.')
        # El fondo 58 se construye por capas. Solo 215 usa esta composición.
        forest=rooms/'bosque.json'
        if name=='0215' and forest.is_file():
            require(not forest.is_symlink(),'Revisa la ruta del bosque.')
            layers=json.loads(forest.read_bytes()).get('215',{}).get('layers')
            require(isinstance(layers,list),'Faltan las capas del claro.')
            for item in layers:
                require(isinstance(item,dict) and all(type(item.get(k)) is int for k in ('object','x','y')),
                        'Revisa la posición y el objeto de cada capa.')
                tile=assets/'objects'/f"0058-{item['object']:04}.png"
                require(not tile.is_symlink(),'Revisa la ruta de la capa.')
                with Image.open(tile) as part:
                    require(part.mode=='P','La capa debe conservar sus índices.')
                    image.paste(part,(item['x'],item['y']))
        pixels=b64encode(image.tobytes()).decode('ascii')
        width,height=image.size
    ega=assets/'ega.json'
    table=json.loads(ega.read_bytes()).get(key) if ega.is_file() else None
    require(table is None or isinstance(table,str) and re.fullmatch('[a-fA-F0-9]{512}',table),
            'La tabla EGA necesita 256 pares hexadecimales.')
    if name=='0215' and table:
        table=table.translate(str.maketrans('45','e6'))
    return dict(ega=table,id=name,name=title(rooms,name),revision=revision,palette=palette,
                width=width,height=height,pixels=pixels,pairs=data.get(name,[]),
                inherited=data.get('0058',[]) if name=='0215' else [])


def edit(rooms,assets,request):
    require(set(request)=={'id','revision','pairs'},'Indica sala, revisión y pares de colores.')
    name=request['id']
    require(exists(assets,name),'Fondo desconocido.')
    path,raw,revision,data=read(rooms)
    if request['revision']!=revision:
        raise FileExistsError
    pairs=request['pairs']
    require(isinstance(pairs,list) and len(pairs)<=16,'Se admiten hasta 16 pares de colores.')
    targets=set()
    for pair in pairs:
        require(isinstance(pair,list) and len(pair)==2 and
                all(type(i) is int and 0<=i<=15 for i in pair),
                'Cada par necesita origen y destino enteros entre 0 y 15.')
        require(pair[1] not in targets,'No repitas un índice de destino en la misma sala.')
        targets.add(pair[1])
    # 0058 y 0215 deben seguir presentes aunque se borren todas sus sustituciones.
    data[name]=pairs
    lines=[f'  {json.dumps(key)}: {json.dumps(data[key])}' for key in sorted(data)]
    updated=('{\n'+',\n'.join(lines)+'\n}\n').encode()
    return path,raw,revision,updated
