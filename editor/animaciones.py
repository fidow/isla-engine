"""Lectura de trajes y edición de una pista y sus celdas compartidas."""
import hashlib
import json

if __package__:
    from .caminos import require
else:
    from caminos import require

def exists(assets,name):
    if not isinstance(name,str) or len(name)!=4 or not name.isascii() or not name.isdigit():
        return False
    files=(assets/'animations'/(name+'.json'),assets/'sprites'/(name+'.png'))
    return all(not p.is_symlink() and p.is_file() for p in files)

def catalog(assets):
    return sorted(p.stem for p in (assets/'animations').glob('*.json') if exists(assets,p.stem))

def read(assets,name):
    require(exists(assets,name),'Traje desconocido.')
    path=assets/'animations'/(name+'.json')
    raw=path.read_bytes()
    return path,raw,hashlib.sha256(raw).hexdigest(),json.loads(raw)

def edit(data,request):
    action,layer=request.get('action'),request.get('layer')
    require(isinstance(action,str) and isinstance(layer,str),'Selecciona una acción y una capa.')
    track=data['actions'].get(action,{}).get(layer)
    require(track is not None,'Selecciona una pista existente y activa.')
    frames,loop,offsets=request.get('frames'),request.get('loop'),request.get('offsets')
    require(type(loop) is bool,'Indica si la pista se repite.')
    require(isinstance(frames,list) and 1<=len(frames)<=512,'La pista debe tener de 1 a 512 pasos.')
    cells=data['frames']
    def reference(value):
        return type(value) is int and 0<=value<len(cells)
    require(all(reference(f) or isinstance(f,str) for f in frames),'Fotograma fuera del atlas.')
    # Las pausas, contadores y controles pueden desplazarse al insertar imágenes.
    def commands(sequence):
        return [f for f in sequence if isinstance(f,str)]
    require(commands(frames)==commands(track['frames']),'Conserva los comandos de la pista en su orden original.')
    require(isinstance(offsets,list) and len(offsets)<=len(cells),'Revisa los desplazamientos de las celdas.')
    changed=set()
    for item in offsets:
        require(isinstance(item,dict) and set(item)=={'frame','x','y'},'Indica la celda y sus dos coordenadas.')
        frame=item['frame']
        require(reference(frame) and frame not in changed,'Celda desconocida o repetida.')
        require(all(type(item[k]) is int and -1024<=item[k]<=1024 for k in ('x','y')),
                'Los desplazamientos deben ser enteros de −1024 a 1024.')
        changed.add(frame)
    track.update(frames=frames,loop=loop)
    for item in offsets:
        cells[item['frame']].update(x=item['x'],y=item['y'])
