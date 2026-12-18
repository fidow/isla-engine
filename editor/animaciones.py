"""Lectura de trajes y edición de una pista y sus celdas compartidas."""
import hashlib
import re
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

def identifier(value,low,high):
    return (isinstance(value,str) and 1<=len(value)<=len(str(high)) and value.isascii()
            and value.isdigit() and str(int(value))==value and low<=int(value)<=high)

def reference(data,value):
    return type(value) is int and 0<=value<len(data['frames'])

def create_track(data,request):
    action,layer,frame=request.get('action'),request.get('layer'),request.get('frame')
    require(identifier(action,4,1023),'Elige una acción entre 4 y 1023.')
    require(identifier(layer,0,15),'Elige una capa entre 0 y 15.')
    require(reference(data,frame),'Fotograma fuera del atlas.')
    require(layer not in data['actions'].get(action,{}),'La capa ya existe en esta acción.')
    data['actions'].setdefault(action,{})[layer]=dict(frames=[frame],loop=True)

def validate_dialogue(dialogue):
    def text(value,label,limit):
        require(isinstance(value,str) and value.strip() and value.isprintable() and len(value)<=limit,
                f'{label} debe ocupar una sola línea de 1 a {limit} caracteres.')

    require(isinstance(dialogue,dict) and set(dialogue)=={'name','greeting','choices'},
            'Indica el nombre, el saludo y la lista de preguntas.')
    text(dialogue['name'],'El nombre',30)
    text(dialogue['greeting'],'El saludo',240)
    choices=dialogue['choices']
    require(isinstance(choices,list) and len(choices)<=24,'El diálogo admite hasta 24 preguntas.')
    topics={}
    for number,choice in enumerate(choices,1):
        require(isinstance(choice,dict) and set(choice)-{'rule','topic','nextTopic','give'}=={'question','answer'},
                'Cada pregunta necesita su respuesta.')
        text(choice['question'],'La pregunta',42)
        text(choice['answer'],'La respuesta',240)
        topic=choice.get('topic','inicio')
        target=choice.get('nextTopic','')
        pattern=r'[a-z][a-z0-9_]{0,23}'
        require(isinstance(topic,str) and re.fullmatch(pattern,topic) and topic!='fin',
                f'Pregunta {number}. Elige un tema válido distinto de fin.')
        require(isinstance(target,str) and (not target or re.fullmatch(pattern,target)),
                f'Pregunta {number}. Revisa el tema de destino.')
        links=topics.setdefault(topic,set())
        if target and target!='fin':links.add(target)
        if 'rule' in choice:
            if __package__:
                from tools.ramas import validate_rule
            else:
                from ramas import validate_rule
            try:validate_rule(choice['rule'],dialogue=True)
            except ValueError as e:require(False,str(e))
        if 'give' in choice:
            name=choice['give']
            require(isinstance(name,str) and re.fullmatch(pattern,name),
                    f'Pregunta {number}. Indica una variable válida para el objeto.')
            require(name!=choice.get('rule',{}).get('change'),
                    f'Pregunta {number}. El objeto entregado no puede ser también la variable a cambiar.')

    if not topics:return
    require('inicio' in topics,'Añade una pregunta al tema inicio.')
    for topic,links in topics.items():
        missing=links-topics.keys()
        if missing:require(False,f'En {topic} falta definir el tema {min(missing)}.')
    # Las variables pueden cambiar en otra sala. Solo se comprueba la estructura.
    pending=['inicio']
    seen=set()
    while pending:
        topic=pending.pop()
        if topic in seen:continue
        seen.add(topic)
        pending.extend(topics[topic]-seen)
    unreachable=topics.keys()-seen
    if unreachable:require(False,f'No hay un camino desde inicio hasta {min(unreachable)}.')

def validate_gesture(data):
    for action in ('40','41'):
        layers=data['actions'].get(action,{})
        require(any(reference(data,f) for track in layers.values() if track for f in track['frames']),
                'Para recibir un objeto el traje necesita las acciones 40 y 41 con imágenes.')

def validate_actors(assets,room,actors):
    require(isinstance(actors,list) and len(actors)<=32,'La sala admite hasta 32 actores.')
    costumes={}
    for actor in actors:
        require(isinstance(actor,dict) and set(actor)-{'dialogue','depth'}=={'costume','action','x','y'},
                'Indica el traje, la acción y las coordenadas del actor.')
        if 'depth' in actor:
            require(room.get('customBackground') and room.get('customMasks'),
                    'Guarda las máscaras del fondo personalizado antes de asignar profundidad al actor.')
            require(type(actor['depth']) is int and 0<=actor['depth']<=2,
                    'La profundidad del actor debe ser 0, 1 o 2.')
        if 'dialogue' in actor:
            validate_dialogue(actor['dialogue'])
        name,action=actor['costume'],actor['action']
        require(isinstance(name,str),'Traje desconocido.')
        require(identifier(action,4,1023),'Acción desconocida.')
        require(all(type(actor[k]) is int and 0<=actor[k]<room[dimension]
                    for k,dimension in (('x','width'),('y','height'))),
                'La posición del actor debe estar dentro del fondo.')
        if name not in costumes:
            costumes[name]=read(assets,name)[3]
        data=costumes[name]
        if any('give' in c for c in actor.get('dialogue',{}).get('choices',[])):
            validate_gesture(data)
        layers=data['actions'].get(action,{})
        require(any(reference(data,f) for track in layers.values() if track for f in track['frames']),
                'Elige una acción del traje que contenga imágenes.')

def edit(data,request):
    action,layer=request.get('action'),request.get('layer')
    require(isinstance(action,str) and isinstance(layer,str),'Selecciona una acción y una capa.')
    track=data['actions'].get(action,{}).get(layer)
    require(track is not None,'Selecciona una pista existente y activa.')
    frames,loop,offsets=request.get('frames'),request.get('loop'),request.get('offsets')
    require(type(loop) is bool,'Indica si la pista se repite.')
    require(isinstance(frames,list) and 1<=len(frames)<=512,'La pista debe tener de 1 a 512 pasos.')
    cells=data['frames']
    require(all(reference(data,f) or isinstance(f,str) for f in frames),'Fotograma fuera del atlas.')
    # Las pausas, contadores y controles pueden desplazarse al insertar imágenes.
    def commands(sequence):
        return [f for f in sequence if isinstance(f,str)]
    require(commands(frames)==commands(track['frames']),'Conserva los comandos de la pista en su orden original.')
    require(isinstance(offsets,list) and len(offsets)<=len(cells),'Revisa los desplazamientos de las celdas.')
    changed=set()
    for item in offsets:
        require(isinstance(item,dict) and set(item)=={'frame','x','y'},'Indica la celda y sus dos coordenadas.')
        frame=item['frame']
        require(reference(data,frame) and frame not in changed,'Celda desconocida o repetida.')
        require(all(type(item[k]) is int and -1024<=item[k]<=1024 for k in ('x','y')),
                'Los desplazamientos deben ser enteros de −1024 a 1024.')
        changed.add(frame)
    track.update(frames=frames,loop=loop)
    for item in offsets:
        cells[item['frame']].update(x=item['x'],y=item['y'])
