"""Composición y conexiones de las dos mitades de la sala 39."""
import hashlib
import json
from collections import deque
from copy import deepcopy
if __package__:
    from .caminos import gate,require,nearest,valid_point,preview,route_from,walk_frames,PathError
else:
    from caminos import gate,require,nearest,valid_point,preview,route_from,walk_frames,PathError

def read_layouts(folder):
    path=folder/'laberinto.json'
    raw=path.read_bytes()
    return path,raw,hashlib.sha256(raw).hexdigest(),json.loads(raw)

def east(layouts,number):
    return layouts[number-1].get('east',11<=number<=18)

def combinations(layouts):
    west,right=[],[]
    for number in range(1,len(layouts)+1):
        (right if east(layouts,number) else west).append(number)
    return [[a,b] for a in west for b in right if layouts[a-1]['group']==layouts[b-1]['group']]

def available_areas(room,layouts,number):
    require(type(number) is int and 1<=number<=len(layouts),'Pieza desconocida.')
    # La sala 39 comparte 0, 1 y 3. La 2 pertenece al este y la 29 se usa
    # en ambos lados del cruce. Las copias heredan la mitad de su original.
    count=len(room['areas'])
    if east(layouts,number):
        return [i for i in range(count) if i in (2,29) or i>=36]
    return list(range(4,min(36,count)))

def _connections(room,layouts,pair):
    # rebuild cambia las banderas y las rutas. No modificar la sala del editor.
    scene={'areas':[a.copy() for a in room['areas']]}
    rebuild(scene,layouts,pair)
    return scene['areas'],{i:{i}|{row[0] for row in scene['routes'][i]}
                           for i,a in enumerate(scene['areas']) if not a['flags']&128}

def edit_areas(room,layouts,number,areas):
    allowed=set(available_areas(room,layouts,number))
    require(isinstance(areas,list) and areas and all(type(i) is int and i in allowed for i in areas),
            'Elige al menos una zona de esta mitad sin incluir zonas comunes.')
    require(len(areas)==len(set(areas)),'No repitas zonas en la pieza.')
    candidate=layouts.copy()
    candidate[number-1]=dict(layouts[number-1],areas=areas.copy())
    pairs=[p for p in combinations(layouts) if number in p]
    require(pairs,'La pieza no tiene ninguna pareja compatible.')
    approaches={o['id']:o['approach'] for o in room['objects'] if 507<=o['id']<=510 or o['id']==538}
    for pair in pairs:
        before,old=_connections(room,layouts,pair)
        after,new=_connections(room,candidate,pair)
        kept=old.keys() & new.keys()
        context=f'en las piezas {pair[0]} y {pair[1]}.'
        for i in kept:
            lost=(old[i] & kept)-new[i]
            require(not lost,f'La zona {i} pierde conexiones {context}')
        for i in new.keys()-old.keys():
            require(new[i] & kept,f'La zona {i} queda aislada {context}')
        # Una puerta puede quedar cerca del suelo pero pasar a otro camino.
        doors=[(538,0,0)]
        for n in pair:
            doors.extend(layer for layer in layouts[n-1]['layers'] if 507<=layer[0]<=510)
        for obj,x,y in doors:
            dx,dy=approaches[obj]
            goal=[x+dx,y+dy]
            source,_=nearest(before,goal)
            target,point=nearest(after,goal)
            require(sum((p-q)**2 for p,q in zip(point,goal))<=64,
                    f'La puerta {obj} queda fuera del camino {context}')
            require(old[source] & kept <= new[target],
                    f'La puerta {obj} pierde su conexión {context}')
    layouts[number-1]['areas']=candidate[number-1]['areas']
    return number

def edit_piece(room,layouts,request):
    number,group,action=request['piece'],request['group'],request['action']
    require(type(number) is int and 1<=number<=len(layouts),'Pieza desconocida.')
    require(type(group) is int and group in range(3),'Grupo desconocido.')
    require(action in ('clone','group'),'Acción desconocida.')
    side=east(layouts,number)
    piece=layouts[number-1]
    if action=='clone':
        piece=deepcopy(piece)
        piece['east']=side
        layouts.append(piece)
        number=len(layouts)
    else:
        original=piece['group']
        require(group!=original,'La pieza ya pertenece a este grupo.')
        count=sum(p['group']==original and east(layouts,i)==side for i,p in enumerate(layouts,1))
        require(count>2,'Se necesitan al menos dos piezas por lado en cada grupo para alternarlas.')
    piece['group']=group
    # El cambio combina puertas y caminos que antes no se usaban juntos.
    partners={n for pair in combinations(layouts) if number in pair for n in pair}
    for i in partners:
        for obj,x,y in layouts[i-1]['layers']:
            if 507<=obj<=510:check_door(room,layouts,i,obj,[x,y])
    return number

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

def _doors(room,layouts,pair,side):
    objects={o['id']:o for o in room['objects']}
    for piece in pair:
        for number,x,y in layouts[piece-1]['layers']:
            if 507<=number<=510:
                obj=objects[number]
                dx,dy=obj['approach']
                if (x+dx>=320)==side:
                    yield dict(obj,x=x,y=y,approach=[x+dx,y+dy])
    if (objects[538]['approach'][0]>=320)==side:yield objects[538]
    for number in (905,906):yield objects[number]

def _destination(room,obj,side):
    x,y=obj['approach']
    if obj['id'] in (905,906):x=304 if side else 336
    return nearest(room['areas'],[x,y])[1]

def _reachable(room,obj,side,pos):
    x,y=obj['approach']
    goal=_destination(room,obj,side)
    if obj['id'] in (905,906):
        _,seam=nearest(room['areas'],[x,y])
        if seam[0]!=320 or abs(seam[1]-y)>14:return False
        if goal[0]==320 or (goal[0]>320)==side or abs(goal[1]-y)>14:return False
    elif (goal[0]-x)**2+(goal[1]-y)**2>64:return False
    try:
        return route_from(room,pos,goal)['path'][-1]==goal
    except PathError:
        return False

SCRIPT_SEED=(0xa943de35,0x37a9ed27)

def _advance(word,steps):
    # engine/core/random.hpp: cada registro se desplaza a su propio ritmo.
    for _ in range(steps):
        bit=((word>>29)^(word>>30))&1
        word=((word<<1)|bit)&0xffffffff
    return word

def _pick(seed,choices):
    if isinstance(seed,list):
        first=_advance(seed[0],8)
        second=_advance(seed[1],13)
        sample=(first+second)&0xffff
        return [first,second],choices[(sample*len(choices))>>16]
    # Compatibilidad con los recorridos de una sola semilla.
    seed=(seed*1664525+1013904223)&0xffffffff
    return seed,choices[(seed>>8)%len(choices)]

def _guide(room,doors,side,pos,entry,seed):
    available={obj['id']:obj for obj in doors}
    # LS 206 sortea con reemplazo. Incluso una puerta ausente o ya probada
    # consume un sorteo antes de pasar a las franjas centrales.
    for choices in ((509,510,507,508,538),(905,906)):
        seen=set()
        while len(seen)<len(choices):
            seed,number=_pick(seed,choices)
            if number in seen:continue
            seen.add(number)
            if number==entry and 507<=number<=510:continue
            obj=available.get(number)
            if obj and _reachable(room,obj,side,pos):return seed,obj
    fallback=available.get(entry)
    if fallback and _reachable(room,fallback,side,pos):return seed,fallback
    return seed,None

def _direction(room,obj,side,pos):
    if obj is None:return 4
    goal=_destination(room,obj,side)
    if 507<=obj['id']<=510 and max(abs(goal[0]-pos[0]),abs(goal[1]-pos[1]))<=25:return 3
    # LS 207 deja caminar al actor auxiliar tres pasos antes de mirar hacia él.
    try:
        path=route_from(room,pos,goal)['path']
    except PathError:
        path=[pos]
    x,y=walk_frames(room,path,8,2,limit=3)[-1][:2]
    dx=x-pos[0]
    if abs(dx)<12:return 3 if y<pos[1] else 2
    return 0 if dx<0 else 1

def crossing_preview(room,layouts,pair,points,seed,guide=False,entry=0,target=None):
    """Cruce de 905/906 en coordenadas globales, tras rebuild de la pareja."""
    if isinstance(seed,list):
        require(len(seed)==2 and all(type(n) is int and 0<=n<=0xffffffff and n&0x7fffffff for n in seed),
                'Usa dos registros de 1 a 4294967295, excepto 2147483648.')
    else:
        require(type(seed) is int and 0<=seed<=0xffffffff,'La semilla debe ser un entero de 0 a 4294967295.')
    require(type(guide) is bool,'Indica si el navegante está equipado.')
    require(type(entry) is int and entry in (0,507,508,509,510,538),'Entrada del laberinto desconocida.')
    require(target is None or type(target) is int and target in (0,507,508,509,510,538,905,906),
            'Destino del navegante desconocido.')
    active(room,layouts,pair)
    try:
        route=preview(room,points)['path']
    except PathError as exc:
        raise PathError('No se puede llegar a ese paso. Prueba otro origen o cambia de paso.') from exc
    side=int(route[0][0]>=320)
    x,y=points[1]
    require((x>=320)==side,'Pulsa el borde de la mitad en la que empieza el personaje.')
    # Las puertas preceden a las franjas, y las franjas a los adornos.
    doors=list(_doors(room,layouts,pair,side))
    hit=next((o['id'] for o in doors
              if o['x']<=x<o['x']+o['width'] and o['y']<=y<o['y']+o['height']),None)
    require(hit in (905,906),'Selecciona el paso central visible de esta mitad.')
    goal=None
    if target:
        goal=next((o for o in doors if o['id']==target),None)
        require(goal and _reachable(room,goal,side,route[0]),'El destino del navegante ya no es accesible.')
    elif guide and target is None:
        seed,goal=_guide(room,doors,side,route[0],entry,seed)
    initial_seed=seed
    frames=[]
    guide_frames=[]
    view_side=side
    path=[]
    visited=[]
    def append(scene,frame,camera,tick,moving):
        area,_=nearest(scene['areas'],frame[:2])
        if not visited or visited[-1]!=area:visited.append(area)
        frames.append(frame+[camera,tick,moving])
        if guide:
            guide_frames.append([goal['id'] if goal else 0,_direction(scene,goal,view_side,frame[:2])])
    def waypoint(pos):
        if not path or path[-1]!=pos:path.append(pos)

    # checkEdge se ejecuta tras el paso del actor. La nueva orden reinicia
    # su reloj en ese mismo cuadro, antes de que se desplace la cámara.
    approach=walk_frames(room,route)
    index=0
    for tick,frame in enumerate(approach):
        if index<len(route) and frame[:2]==route[index]:
            waypoint(route[index])
            index+=1
        if tick and (frame[0]<336 if side else frame[0]>304):break
        append(room,frame,side*320,tick,tick+1<len(approach))
    else:
        raise PathError('El personaje no llega a cruzar el borde desde este punto.')
    edge=frame[:2]
    waypoint(edge)
    # checkEdge cambia la mitad antes de mover la cámara. Hasta que termina
    # el desplazamiento se conserva la puerta elegida para la pareja original.
    view_side=1-side
    try:
        continuation=route_from(room,edge,[304 if side else 336,edge[1]])['path']
    except PathError:
        # Si la ruta queda vacía, advanceCamera continúa sus cuarenta ciclos.
        continuation=[edge]
    for pos in continuation[1:]:waypoint(pos)
    walking=walk_frames(room,continuation)
    # LS 202. La cámara ya avanza ocho píxeles en el ciclo de la orden.
    append(room,frame,312 if side else 8,0,len(walking)>1)
    duration=max(120,len(walking)-1)
    for tick in range(1,duration):
        frame=walking[tick] if tick<len(walking) else frame
        offset=min(40,1+tick//3)*8
        append(room,frame,320-offset if side else offset,tick,tick+1<len(walking))

    # Se reemplaza la mitad abandonada tras terminar ambos desplazamientos.
    choices=[i for i,p in enumerate(layouts,1) if east(layouts,i)==side and p['group']==layouts[pair[0]-1]['group']]
    require(len(choices)>1,'No hay otra pieza del mismo grupo para sustituir esta mitad.')
    next_pair=pair.copy()
    while next_pair[side]==pair[side]:
        seed,next_pair[side]=_pick(seed,choices)
    scene=dict(room,areas=[a.copy() for a in room['areas']])
    rebuild(scene,layouts,next_pair)
    _,final=nearest(scene['areas'],walking[-1][:2])
    last=walk_frames(scene,[final])[0]
    last[2]=walking[-1][2] if len(walking)>1 else frame[2]
    waypoint(final)
    # LS 200 y 201 retiran la entrada junto con su mitad del laberinto.
    if entry in ((507,509),(508,510,538))[side]:entry=0
    # advanceCamera actualiza la guía incluso si la cabeza no está equipada.
    seed,goal=_guide(scene,_doors(scene,layouts,next_pair,view_side),view_side,final,entry,seed)
    append(scene,last,(1-side)*320,duration,False)
    return dict(path=path,areas=visited,frames=frames,nextPair=next_pair,seed=seed,initialSeed=initial_seed,
                guideFrames=guide_frames,nextEntry=entry,nextTarget=goal['id'] if goal else 0)

def camera_art(assets,layouts,pair,next_pair,guide):
    """Conserva los índices de paleta incluso si dos colores coinciden."""
    from base64 import b64encode
    from PIL import Image

    def encode(data):
        return b64encode(data).decode('ascii')

    def raster(path):
        with Image.open(assets/path) as image:
            require(image.mode in ('1','P'),'El laberinto requiere PNG indexados y máscaras de un bit.')
            return Image.frombytes('L',image.size,bytes(image.getdata()))

    # En la sala 39 todas las zonas usan el único plano de profundidad.
    def compose(pieces):
        image=raster('backgrounds/0039.png')
        mask=raster('masks/0039-1.png')
        for piece in pieces:
            for number,x,y in layouts[piece-1]['layers']:
                image.paste(raster(f'objects/0039-{number:04}.png'),(x,y))
                mask.paste(raster(f'object-masks/0039-{number:04}-1.png'),(x,y))
        return dict(image=encode(image.tobytes()),mask=encode(mask.tobytes()))

    key='0092' if guide else '0001'
    atlas=raster(f'sprites/{key}.png')
    return dict(before=compose(pair),after=compose(next_pair),
                palette=json.loads((assets/'palettes/0039.json').read_bytes()),
                sprite=encode(atlas.tobytes()),stride=atlas.width)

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
    require((goal[0]>=320)==east(layouts,piece),'La puerta debe permanecer en su mitad.')
    for pair in combinations(layouts):
        if piece not in pair:continue
        mask=active(room,layouts,pair)
        areas=[dict(a,flags=0 if i in mask else 128) for i,a in enumerate(room['areas'])]
        _,point=nearest(areas,goal)
        require(sum((p-q)**2 for p,q in zip(point,goal))<=64,
                f'La puerta queda fuera del camino para las piezas {pair[0]} y {pair[1]}.')

def move_layer(room,layouts,request,size):
    piece,slot=request['piece'],request['slot']
    require(type(piece) is int and 1<=piece<=len(layouts),'Pieza desconocida.')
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
    target=request.get('target',slot)
    require(type(target) is int and 0<=target<len(layers),'Elige una posición dentro de la pieza.')
    layers.pop(slot)
    layers.insert(target,[number,*pos])
