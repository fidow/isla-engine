"""Composición y conexiones de las dos mitades de la sala 39."""
import hashlib
import json
from collections import deque
if __package__:
    from .caminos import gate,require,nearest,valid_point
else:
    from caminos import gate,require,nearest,valid_point

def read_layouts(folder):
    path=folder/'laberinto.json'
    raw=path.read_bytes()
    return path,raw,hashlib.sha256(raw).hexdigest(),json.loads(raw)

def combinations(layouts):
    return [[left,right] for left in range(1,11) for right in range(11,19)
            if layouts[left-1]['group']==layouts[right-1]['group']]

def active(room,layouts,pair):
    require(isinstance(pair,list) and all(type(v) is int for v in pair) and pair in combinations(layouts),
            'Las dos piezas del laberinto deben pertenecer al mismo grupo.')
    result={i for i in (0,1,3) if not room['areas'][i]['flags']&128}
    for piece in pair:
        result.update(layouts[piece-1]['areas'])
    return result

def rebuild(room,layouts,pair):
    enabled=active(room,layouts,pair)
    areas=room['areas']
    edges=[[] for _ in areas]
    for i,area in enumerate(areas):
        if i not in enabled:
            area['flags']|=128
            continue
        area['flags']&=~128
        for j in range(i):
            if j in enabled and gate(area['corners'],areas[j]['corners'])[0]<=1:
                edges[i].append(j)
                edges[j].append(i)
    room['routes']=[[] for _ in areas]
    for start in enabled:
        queue=deque([start])
        via={start:start}
        while queue:
            node=queue.popleft()
            for other in edges[node]:
                if other in via:continue
                via[other]=other if node==start else via[node]
                queue.append(other)
                room['routes'][start].append([other,other,via[other]])

def protect_connections(before,after,layouts,touched):
    # Una edición del mapa base afecta también a las parejas que no se ven en pantalla.
    checked=set()
    for pair in combinations(layouts):
        enabled=active(before,layouts,pair)
        for i in enabled.intersection(touched):
            for j in enabled:
                if i==j or (i,j) in checked:continue
                checked.add((i,j))
                def distance(scene):
                    return gate(scene['areas'][i]['corners'],scene['areas'][j]['corners'])[0]
                require(distance(before)>1 or distance(after)<=1,
                        f'El cambio desconecta las zonas {i} y {j} en las piezas {pair[0]} y {pair[1]}.')

    for index,piece in enumerate(layouts,1):
        for slot,(number,x,y) in enumerate(piece['layers']):
            if 507<=number<=510:
                check_door(after,layouts,index,number,[x,y])

def check_door(room,layouts,piece,number,pos):
    dx,dy=next(o['approach'] for o in room['objects'] if o['id']==number)
    goal=[pos[0]+dx,pos[1]+dy]
    require((goal[0]>=320)==(piece>10),'La puerta debe permanecer en su mitad.')
    for pair in combinations(layouts):
        if piece not in pair:continue
        mask=active(room,layouts,pair)
        areas=[dict(a,flags=0 if i in mask else 128) for i,a in enumerate(room['areas'])]
        _,point=nearest(areas,goal)
        require(sum((p-q)**2 for p,q in zip(point,goal))<=64,
                f'La puerta queda fuera del camino para las piezas {pair[0]} y {pair[1]}.')

def move_layer(room,layouts,request,size):
    piece,slot=request['piece'],request['slot']
    require(type(piece) is int and 1<=piece<=18,'Pieza desconocida.')
    layers=layouts[piece-1]['layers']
    require(type(slot) is int and 0<=slot<len(layers),'Capa desconocida.')
    number,x,y=layers[slot]
    pos=request['position']
    require(valid_point(pos),'Introduce dos coordenadas enteras.')
    width,height=size(number)
    require(0<=pos[0]<=room['width']-width and 0<=pos[1]<=room['height']-height,
            'La capa debe quedar dentro de la sala.')
    if 507<=number<=510:
        check_door(room,layouts,piece,number,pos)
    layers[slot]=[number,*pos]
