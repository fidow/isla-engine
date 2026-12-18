"""Vista previa del mapa base. Sigue engine/navigation/path.hpp, sin guiones de sala."""
from math import floor, ceil

class PathError(ValueError):
    pass

def require(test, message):
    if not test:
        raise PathError(message)

def valid_point(p):
    return isinstance(p,list) and len(p)==2 and all(type(n) is int for n in p)

def cross(a,b,p):
    return (b[0]-a[0])*(p[1]-a[1])-(b[1]-a[1])*(p[0]-a[0])

def rounded(x):
    return floor(x+.5) if x>=0 else ceil(x-.5)

def project(corners, p):
    pos=neg=False
    best=float('inf')
    for a,b in zip(corners,corners[1:]+corners[:1]):
        side=cross(a,b,p)
        pos |= side>0
        neg |= side<0
        dx,dy=b[0]-a[0],b[1]-a[1]
        f=((p[0]-a[0])*dx+(p[1]-a[1])*dy)/max(1,dx*dx+dy*dy)
        f=min(1,max(0,f))
        q=[a[0]+rounded(f*dx),a[1]+rounded(f*dy)]
        d=(p[0]-q[0])**2+(p[1]-q[1])**2
        if d<best:
            best,point=d,q
    return (0,p,True) if pos!=neg else (best,point,False)

def nearest(areas,p):
    best=float('inf')
    result=None
    for i,area in enumerate(areas):
        if area['flags']&128:continue
        d,q,inside=project(area['corners'],p)
        if inside:return i,q
        if d<best:
            best,result=d,(i,q)
    require(result is not None,'No hay zonas activas en este mapa base.')
    return result

def gate(a,b):
    candidates=[project(b,p) for p in a]+[project(a,p) for p in b]
    return min(candidates,key=lambda v:v[0])

def preview(room,points):
    require(isinstance(points,list) and len(points)==2 and all(valid_point(p) and
            0<=p[0]<room['width'] and 0<=p[1]<room['height'] for p in points),'Marca dos puntos en el fondo.')
    areas=room['areas']
    _,start=nearest(areas,points[0])
    return route_from(room,start,points[1])

def route_from(room,start,goal):
    # Un clic inicial parte de una posición ajustada. Al cambiar una orden a
    # mitad del recorrido, Actor::walk conserva el píxel exacto del actor.
    areas=room['areas']
    current,_=nearest(areas,start)
    target,end=nearest(areas,goal)
    path=[start]
    visited=[current]
    while current!=target:
        require(current<len(room['routes']),'Faltan rutas para esta zona.')
        step=-1
        for first,last,n in room['routes'][current]:
            if first<=target<=last:step=n
        require(0<=step<len(areas) and step not in visited and not areas[step]['flags']&128,
                'No hay paso entre estos puntos en el mapa base.')
        _,q,_=gate(areas[current]['corners'],areas[step]['corners'])
        if q!=path[-1]:path.append(q)
        current=step
        visited.append(current)
    if path[-1]!=end:path.append(end)
    return dict(path=path,areas=visited)

def walk_frames(room,path,speed_x=8,speed_y=2,*,limit=None):
    """Un cuadro por paso de Actor::advance sobre la ruta ya proyectada."""
    require(all(type(s) is int and s>0 for s in (speed_x,speed_y)),'La velocidad debe ser un entero positivo.')
    if not path:return []
    require(all(len(p)==2 and all(type(n) is int for n in p) for p in path),'La ruta necesita coordenadas enteras.')
    areas=room['areas']
    def frame(x,y,facing):
        index,_=nearest(areas,[x,y])
        scale=areas[index]['scale']
        if scale&32768:
            a,low,b,high=room['scaling'][scale&32767]
            # DD67–DD97 conserva la palabra baja y divide hacia cero.
            def word(value):return (value+32768)%65536-32768
            delta=word((y-low)*(b-a))
            scale=a if low==high else max(0,min(255,word(a+int(delta/(high-low)))))
        return [x,y,facing,scale]

    x,y=path[0]
    frames=[frame(x,y,1)]
    for tx,ty in path[1:]:
        while (x,y)!=(tx,ty):
            dx,dy=tx-x,ty-y
            facing=(0 if dx<0 else 1) if abs(dx)>=abs(dy) else (3 if dy<0 else 2)
            steps=max(1,ceil(abs(dx)/speed_x),ceil(abs(dy)/speed_y))
            x+=rounded(dx/steps)
            y+=rounded(dy/steps)
            frames.append(frame(x,y,facing))
            if limit is not None and len(frames)>limit:break
        if limit is not None and len(frames)>limit:break
    # La ruta no contiene la orientación anterior del actor.
    if len(frames)>1:frames[0][2]=frames[1][2]
    return frames

def apply_geometry(room,shapes,removed=()):
    areas=room['areas']
    require(isinstance(shapes,list) and len(shapes)==len(areas),'La cantidad de zonas ha cambiado.')
    moves={}
    touched=set()
    for i,(area,shape) in enumerate(zip(areas,shapes)):
        require(isinstance(shape,list) and len(shape)==4 and all(valid_point(p) for p in shape),
                f'La zona {i} necesita cuatro pares de coordenadas enteras.')
        old=area['corners']
        for before,after in zip(old,shape):
            if before!=after:
                require(all(x==y or 0<=y<n for x,y,n in zip(before,after,(room['width'],room['height']))),
                        f'Hay un vértice fuera del fondo en la zona {i}.')
            require(moves.setdefault(tuple(before),after)==after,'No se pueden separar vértices compartidos.')
        if old==shape:continue
        touched.add(i)
        count=len(set(map(tuple,shape)))
        require(count==len(set(map(tuple,old))),f'No superpongas vértices en la zona {i}.')
        if count>=3:
            turns=[cross(shape[j-2],shape[j-1],shape[j]) for j in range(4)]
            require((min(turns)>=0 or max(turns)<=0) and sum(x!=0 for x in turns)>=count-2,
                    f'La zona {i} debe ser convexa y tener superficie.')
    for i,row in enumerate(room['routes']):
        for _,_,j in row:
            if i==j or not 0<=j<len(areas) or not ({i,j}&touched):continue
            if (min(i,j),max(i,j)) in removed:continue
            was=gate(areas[i]['corners'],areas[j]['corners'])[0]
            now=gate(shapes[i],shapes[j])[0]
            require(now<=was,f'El cambio separa las zonas {i} y {j}. Ajusta sus bordes antes de guardar.')
    for i in touched:
        areas[i]['corners']=shapes[i]
    return sorted(touched)

def direct_links(room):
    """Una ruta al vecino tiene como primer paso el propio vecino."""
    return {(i,j) for i,row in enumerate(room['routes']) for lo,hi,j in row
            if i<j and lo<=j<=hi}

def touching(shapes,a,b):
    return gate(shapes[a],shapes[b])[0]<=1

def connections(room,shapes):
    links=direct_links(room)
    return [[a,b,(a,b) in links] for a in range(len(shapes)) for b in range(a+1,len(shapes))
            if (a,b) in links or touching(shapes,a,b)]

def rebuild_routes(room,links):
    # Búsqueda desde cada destino. Conservar el primer paso anterior en los empates.
    count=len(room['areas'])
    adjacent=[set() for _ in range(count)]
    for a,b in links:
        adjacent[a].add(b)
        adjacent[b].add(a)
    rows=[[] for _ in range(count)]
    for target in range(count):
        distance={target:0}
        queue=[target]
        for current in queue:
            for neighbor in adjacent[current]:
                if neighbor not in distance:
                    distance[neighbor]=distance[current]+1
                    queue.append(neighbor)
        for origin in queue:
            step=origin
            if origin==target and not any(lo<=target<=hi for lo,hi,_ in room['routes'][origin]):
                continue
            if origin!=target:
                choices=[j for j in adjacent[origin] if distance[j]==distance[origin]-1]
                old=next((j for lo,hi,j in reversed(room['routes'][origin]) if lo<=target<=hi),None)
                step=old if old in choices else min(choices)
            row=rows[origin]
            if row and row[-1][1]==target-1 and row[-1][2]==step:
                row[-1][1]=target
            else:
                row.append([target,target,step])
    # En el río hay intervalos superpuestos. Como en C++, gana la última regla.
    def expand(row):
        return {target:step for lo,hi,step in row for target in range(lo,hi+1)}
    room['routes']=[old if expand(old)==expand(new) else new
                    for old,new in zip(room['routes'],rows,strict=True)]

def append_areas(room,shapes,templates):
    areas=room['areas']
    for corners,source in zip(shapes,templates,strict=True):
        i=len(areas)
        require(type(source) is int and 0<=source<i,'Selecciona una zona de referencia válida.')
        require(isinstance(corners,list) and len(corners)==4 and
                all(valid_point(p) and 0<=p[0]<room['width'] and 0<=p[1]<room['height'] for p in corners),
                f'La zona {i} necesita cuatro vértices dentro del fondo.')
        turns=[cross(corners[j-2],corners[j-1],corners[j]) for j in range(4)]
        require(min(turns)>0 or max(turns)<0,f'La zona {i} debe tener cuatro esquinas y ser convexa.')
        require(all(set(map(tuple,corners))!=set(map(tuple,a['corners'])) for a in areas),
                f'La zona {i} coincide con otra existente.')
        template=areas[source]
        area=dict(corners=corners,depth=template['depth'],scale=template['scale'],flags=0)
        if 'customDepth' in template:area['customDepth']=template['customDepth']
        areas.append(area)
        # El mástil solo tiene una zona y su tabla original está vacía.
        while len(room['routes'])<len(areas):
            n=len(room['routes'])
            room['routes'].append([[n,n,n]])

def apply_paths(room,shapes,edits,templates=()):
    base=len(room['areas'])
    require(isinstance(templates,(list,tuple)) and isinstance(shapes,list) and
            len(shapes)==base+len(templates),'La cantidad de zonas ha cambiado.')
    count=len(shapes)
    require(isinstance(edits,list) and len(edits)<=count*(count-1)//2,'Lista de pasos incorrecta.')
    original=direct_links(room)
    links=original.copy()
    seen=set()
    for change in edits:
        require(isinstance(change,list) and len(change)==3,'Paso incorrecto.')
        a,b,enabled=change
        require(type(a) is int and type(b) is int and type(enabled) is bool and
                0<=a<b<count and (a,b) not in seen,'Revisa las zonas de cada paso.')
        seen.add((a,b))
        if enabled:links.add((a,b))
        else:links.discard((a,b))
    changed=apply_geometry(room,shapes[:base],original-links)
    if templates:
        append_areas(room,shapes[base:],templates)
        changed.extend(range(base,count))
    if links!=original:
        for a,b in links-original:
            require(touching(shapes,a,b),f'Las zonas {a} y {b} no se tocan.')
        rebuild_routes(room,links)
        changed=sorted(set(changed)|{i for pair in links^original for i in pair})
    return changed
