"""Editor local de texto. Ejecutar python editor/servidor.py."""
from pathlib import Path
from copy import deepcopy
from struct import unpack
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from threading import Lock
import base64,hashlib,json,os,re,tempfile,webbrowser,sys

base=Path(__file__).resolve().parent
root=base.parent
sys.path.insert(0,str(root/'tools'))
if __package__:
    from . import animaciones,laberinto,capas,colores
    from .caminos import PathError,apply_paths,connections,preview,nearest,walk_frames
else:
    import animaciones,laberinto,capas,colores
    from caminos import PathError,apply_paths,connections,preview,nearest,walk_frames
from ramas import validate_rule, validate, GraphError, FLAGS, TOPICS
from validar_inicio import validate_prologue, validate_sala90
books=('prologo','sala90','taberna','vigia','mirador','barco','circo','vendedor','bosque','tienda','tesoro','puente','gimnasio','esgrima','duelos','carla','mansion','despacho','carcel','gobernadora','muelle','escondrijo','grog','vudu','meathook','stan','zarpar','camarote','sopa','playa','herman','respuestas','callejon','astillero','boda','desenlace','creditos')
static={f'/{p}':base/p for p in ['editor.js','inicio.js','estilo.css']}
static['/']=base/'index.html'
static['/ramas']=base/'ramas.html'
static['/ramas.js']=base/'ramas.js'
static['/ramas.css']=base/'ramas.css'
static['/salas']=base/'salas.html'
static['/salas.js']=base/'salas.js'
static['/mascaras.js']=base/'mascaras.js'
static['/pose.js']=base/'pose.js'
static['/camara.js']=base/'camara.js'
static['/recorrido.js']=base/'recorrido.js'
static['/caminos.js']=base/'caminos.js'
static['/laberinto.js']=base/'laberinto.js'
static['/animaciones']=base/'animaciones.html'
static['/animaciones.js']=base/'animaciones.js'
static['/animaciones.css']=base/'animaciones.css'
static['/colores']=base/'colores.html'
static['/colores.js']=base/'colores.js'
static['/colores.css']=base/'colores.css'
for tile in (root/'assets/objects').glob('0039-*.png'):
    static['/'+tile.name]=tile

def tile_size(number):
    with static[f'/0039-{number:04}.png'].open('rb') as image:
        return unpack('>II',image.read(24)[16:24])

room_ids={'0078':(819,820),'0034':(440,441,442,443,446,447),'0032':(433,434,953),'0038':(494,496,498),'0007':(81,82,83,85,87,88,89,90,165),'0008':(93,95,96,97,98,106,107),
          '0009':(109,110,111,112),'0014':(181,182,183,184,969),'0017':(250,251),'0019':(261,262,266,267)}
room_ids.update({'0039': (538,905,906), '0070': (745,746,747,748), '0077': (801,803,804,805,806,818,995), '0071':(512,522,527,749,750), '0072':(301,754,755,756,757,758,759), '0074':tuple(range(766,772)), '0073':tuple(range(760,766)), '0075':(*range(776,783),784), '0065': (731,732), '0012': (62,138,139,141,142,143,144,149,157,158,159,160,958), '0069': tuple(range(733,745)), '0025': (300,303,308,309,957,959,960,961,962,963,975), '0027': (294,*range(313,322)), '0001': (17, 18, 46, 71, 72, 293, 296), '0011': (122, 123), '0015': (163, 185, 186, 190, 194, 295), '0016': (246, 247, 248, 249, 291), '0040': (297, 572, 575, 582, 583, 584), '0080': (842, 843, 847), '0018': (253, 256, 257), '0020': (269, 270, 271, 272, 273, 276, 278, 290), '0021': (279, 280)})
static['/font.png']=root/'assets/fonts/1.png'
static['/font.json']=root/'assets/fonts/1.json'
for code in ('0010','0090'):
    static[f'/{code}.png']=root/f'assets/backgrounds/{code}.png'
    static[f'/palettes/{code}.json']=root/f'assets/palettes/{code}.json'
for image in ('0010-0113','0090-0976','0090-0985'):
    static[f'/{image}.png']=root/f'assets/objects/{image}.png'
for number in (2,4):
    for extension in ('png','json'):
        static[f'/fonts/{number}.{extension}']=root/f'assets/fonts/{number}.{extension}'
static['/0033.png']=root/'assets/backgrounds/0033.png'
for code in ('0032','0034','0045','0078','0089','0085','0071','0074','0073','0075','0077','0086','0039','0065','0012','0069','0025','0027','0001','0011','0015','0016','0040','0080','0018','0021','0020','0008','0009','0014','0017','0084','0007','0019','0087','0028','0038','0070','0072','0079','0081','0082','0051','0035','0063','0064','0030','0043','0057','0060','0049','0061','0044','0062','0036','0053','0031','0023','0083','0042','0041','0029','0037','0048','0059'):
    static[f'/{code}.png']=root/f'assets/backgrounds/{code}.png'

static['/0023-0943.png']=root/'assets/objects/0023-0943.png'
static['/0053-0885.png']=root/'assets/objects/0053-0885.png'
static['/0036-0476.png']=root/'assets/objects/0036-0476.png'
static['/0062-0723.png']=root/'assets/objects/0062-0723.png'
static['/bosque-palette.json']=root/'assets/palettes/0058.json'
static['/bosque.json']=root/'game/rooms/bosque.json'
for tile in (root/'assets/objects').glob('0058-*.png'):
    static['/'+tile.name]=tile

def read_book(folder,name):
    if name not in books:raise ValueError
    path=(folder.parent if name in ('duelos','creditos') else folder)/(name+'.json')
    raw=path.read_bytes()
    version=hashlib.sha256(raw).hexdigest()
    data=json.loads(raw)
    return path,raw,version,data

def entries(data):
    if isinstance(data,dict) and 'cards' in data:
        return {card['offset']:card['variants'] for card in data['cards']}
    if isinstance(data,dict) and 'spaces' in data and 'reply' in data:
        return {key:pages for key,pages in data.items() if key!='spaces'}
    if isinstance(data,list) and data and isinstance(data[0],dict) and 'ticks' in data[0] and 'lines' in data[0]:
        return {str(i):[line[2] for line in card['lines']] for i,card in enumerate(data,1)}
    if isinstance(data,dict) and 'pairs' in data:
        flat={}
        for name,group in data['pairs'].items():
            for kind,label in [('pirate','Pirata'),('master','Maestra'),('reply','Respuesta')]:
                flat[name+' · '+label]=group[kind]
        for kind in ('defaultAttacks','defaultReplies'):
            for index,page in enumerate(data[kind],1):
                flat[f'{kind} {index}']=page
        for key in ('unresolvedMaster','yieldAttack','yieldReply'):
            flat[key]=data[key]
        return flat
    if isinstance(data,dict):return data
    return {str(i+1):part['pages'] if isinstance(part,dict) else part for i,part in enumerate(data)}

def save(folder,backups,request):
    name=request['book']
    path,raw,revision,data=read_book(folder,name)
    if revision!=request['revision']:raise FileExistsError
    key=request['key']
    old=entries(data)[key]
    pages=request['pages']
    if not isinstance(pages,list) or not 1<=len(pages)<=100:raise ValueError
    recipe=name=='camarote' and key=='recipe'
    if name=='herman':
        # Los espacios de SC 92 borran la frase anterior.
        if len(pages)!=len(old) or any(p==' ' and pages[i]!=p for i,p in enumerate(old)):raise ValueError
    if name=='respuestas' and key in ('coinsOne','coinsMany','streetSquawk') and len(pages)!=1:raise ValueError
    if name=='playa' and key=='beachVisit0' and len(pages)!=5:raise ValueError
    if name=='playa' and key=='mazeReactions' and len(pages)!=26:raise ValueError
    if recipe and (len(pages)!=19 or any(pages[i]!=' ' for i in (1,4,16))):raise ValueError
    if recipe and any(not isinstance(s,str) or not s.isprintable() for s in pages):raise ValueError
    for i,s in enumerate(pages):
        if name=='herman' and old[i]==' ':continue
        if not isinstance(s,str) or len(s)>600 or not all((line.strip() or ((recipe or name=='prologo') and line==' ')) and line.isprintable() for line in s.split('\n')):raise ValueError
    if name in ('prologo','sala90','despacho','carcel','callejon','boda','desenlace','creditos') and len(pages)!=len(old):raise ValueError
    if name=='prologo':
        card=next(card for card in data['cards'] if card['offset']==key)
        validate_prologue(card,pages,json.loads(static[f'/fonts/{card["font"]}.json'].read_bytes()))
    if name=='sala90':
        validate_sala90(key,pages,json.loads(static['/fonts/4.json'].read_bytes()))
    if (name=='duelos' or (name=='mansion' and key not in ('vase','books','dogPainting','hatPainting'))) and len(pages)!=1:raise ValueError
    for marker in ('{apellido}','{pago}','{saldo}','{victorias}','{graznido}'):
        if ''.join(old).count(marker)!=''.join(pages).count(marker):raise ValueError
    if name=='creditos':
        if any('\n' in text for text in pages):raise ValueError
        card=data[int(key)-1]
        if 'card' in request:
            changes=request['card']
            if not isinstance(changes,dict):raise ValueError
            ticks,layout=changes['ticks'],changes['layout']
            if type(ticks)!=int or not 1<=ticks<=2147483632:raise ValueError
            if not isinstance(layout,list) or len(layout)!=len(pages):raise ValueError
            for pair in layout:
                if not isinstance(pair,list) or len(pair)!=2 or any(type(n)!=int for n in pair):raise ValueError
                if not 0<=pair[0]<200 or not 0<=pair[1]<256:raise ValueError
            card['ticks']=ticks
            card['lines']=[[y,ink,text] for (y,ink),text in zip(layout,pages,strict=True)]
        else:
            for line,text in zip(card['lines'],pages,strict=True):line[2]=text
    else:old[:]=pages
    if name=='playa' and (folder/'favor.json').exists():
        validate(json.loads((folder/'favor.json').read_bytes()),data)
    return commit(folder,backups,path,name,raw,revision,data)

def custom_id(name):
    return isinstance(name,str) and len(name)==4 and name.isascii() and name.isdigit() and name[0]!='0'

def custom_list(folder):
    result=[]
    for path in sorted(folder.glob('[1-9][0-9][0-9][0-9].json')):
        if path.is_symlink():continue
        data=json.loads(path.read_bytes())
        if data.get('background') in room_ids:
            result.append(dict(id=path.stem,name=data['name']))
    return result

def editable_objects(name,data):
    if custom_id(name):return data['objects']
    return [o for o in data['objects'] if o['id'] in room_ids[name]]

def create_room(folder,request):
    source=request['room']
    if source=='0039':raise PathError('El laberinto se genera por piezas. Elige otra plantilla.')
    _,_,revision,data=read_room(folder,source)
    if revision!=request['revision']:raise FileExistsError
    title=request['title']
    if not isinstance(title,str) or not 1<=len(title.strip())<=32 or not title.isprintable():
        raise PathError('Escribe un nombre de 1 a 32 caracteres.')
    data['name']=title.strip()
    data['background']=data.get('background',source)
    data['objects']=editable_objects(source,data)
    for obj in data['objects']:obj.pop('rule',None)
    data['transitions']=[]
    data['actors']=[]
    if not custom_id(source):
        from_point=[data['width']//2,data['height']*3//4]
        _,point=nearest(data['areas'],from_point)
        x,y=point
        data['objects'].insert(0,dict(id=0,name='Entrada',x=max(0,min(data['width']-8,x-4)),
            y=max(0,min(data['height']-8,y-4)),width=8,height=8,approach=point,facing=1,parent=0,verbs=[]))
    for number in range(1000,10000):
        target=folder/f'{number}.json'
        try:
            with target.open('x',encoding='utf8',newline='\n') as out:
                json.dump(data,out,ensure_ascii=False,indent=2)
                out.write('\n')
        except FileExistsError:continue
        return dict(id=str(number),name=data['name'])
    raise PathError('No quedan identificadores de sala disponibles.')

def read_room(folder,name):
    if name not in room_ids and not custom_id(name):raise ValueError
    path=folder/(name+'.json')
    if path.is_symlink():raise ValueError
    raw=path.read_bytes()
    return path,raw,hashlib.sha256(raw).hexdigest(),json.loads(raw)

background_limit=4*1024*1024

def check_folder_entry(path):
    # La carpeta del proyecto puede estar bajo un alias del sistema, como /tmp en macOS.
    if path.is_symlink() or path.resolve()!=path.parent.resolve()/path.name:
        raise PathError('No se permiten enlaces en los fondos personalizados.')

def background_path(assets,filename):
    if not re.fullmatch(r'[0-9a-f]{64}\.png',filename):
        raise PathError('Nombre de fondo no válido.')
    folder=assets/'backgrounds'/'custom'
    path=folder/filename
    for item in (assets,folder.parent,folder,path):
        check_folder_entry(item)
    return path

def read_custom_background(path):
    if not path.is_file():raise PathError('Fondo no encontrado.')
    with path.open('rb') as image:
        raw=image.read(background_limit+1)
    if (len(raw)>background_limit or not raw.startswith(b'\x89PNG\r\n\x1a\n')
            or hashlib.sha256(raw).hexdigest()!=path.stem):
        raise PathError('El fondo guardado no coincide con su identificador.')
    return raw

def custom_room_for_edit(folder,request):
    name=request['room']
    check_folder_entry(folder.parent)
    check_folder_entry(folder)
    if not custom_id(name) or not (folder/(name+'.json')).is_file():
        raise PathError('Selecciona una sala personalizada.')
    path,raw,revision,data=read_room(folder,name)
    if data.get('background') not in room_ids:raise PathError('Plantilla de sala desconocida.')
    if revision!=request['revision']:raise FileExistsError
    return name,path,raw,revision,data

def save_masks(folder,assets,backups,request):
    if set(request)!={'room','revision','masks','depths'}:
        raise PathError('Indica sala, revisión, máscaras y profundidades.')
    name,path,raw,revision,data=custom_room_for_edit(folder,request)
    digest=data.get('customBackground')
    if not isinstance(digest,str):
        raise PathError('Importa un fondo personalizado antes de guardar las máscaras.')
    read_custom_background(background_path(assets,digest+'.png'))
    from recursos import validate_masks
    masks,depths=request['masks'],request['depths']
    try:
        validate_masks(masks,depths,data)
    except ValueError as e:
        raise PathError(str(e)) from e
    data['customMasks']=masks
    for area,depth in zip(data['areas'],depths,strict=True):
        area['customDepth']=depth
    return commit(folder,backups,path,'sala-'+name,raw,revision,data)

def save_background(folder,assets,backups,request):
    if set(request)!={'room','revision','png'}:
        raise PathError('Indica sala, revisión e imagen PNG.')
    name,path,raw,revision,data=custom_room_for_edit(folder,request)
    previous=data.get('customBackground')
    encoded=request['png']
    if encoded is None:
        data.pop('customBackground',None)
    else:
        from recursos import read_background
        if not isinstance(encoded,str):raise PathError('Se necesita una imagen PNG en base64.')
        try:
            png=base64.b64decode(encoded,validate=True)
        except ValueError as e:
            raise PathError('La imagen no está codificada en base64 válido.') from e
        if len(png)>background_limit:raise PathError('El fondo no puede superar 4 MiB.')
        try:
            read_background(png,data['width'],data['height'])
        except ValueError as e:
            raise PathError(str(e)) from e
        digest=hashlib.sha256(png).hexdigest()
        target=background_path(assets,digest+'.png')
        if target.exists():
            read_custom_background(target)
        else:
            target.parent.mkdir(parents=True,exist_ok=True)
            tmp=tempfile.NamedTemporaryFile(dir=target.parent,delete=False)
            try:
                with tmp:tmp.write(png)
                os.replace(tmp.name,target)
            finally:
                Path(tmp.name).unlink(missing_ok=True)
        data['customBackground']=digest
    if encoded is None or previous!=data['customBackground']:
        data.pop('customMasks',None)
        for area in data['areas']:area.pop('customDepth',None)
        for actor in data.get('actors',[]):actor.pop('depth',None)
    return commit(folder,backups,path,'sala-'+name,raw,revision,data)

def save_actors(folder,assets,backups,request):
    name=request['room']
    if not custom_id(name) or not (folder/(name+'.json')).is_file():
        raise PathError('Selecciona una sala personalizada.')
    path,raw,revision,data=read_room(folder,name)
    if data.get('background') not in room_ids:raise PathError('Plantilla de sala desconocida.')
    if revision!=request['revision']:raise FileExistsError
    actors=request.get('actors')
    animaciones.validate_actors(assets,data,actors)
    data['actors']=actors
    revision=commit(folder,backups,path,'sala-'+name,raw,revision,data)
    return dict(revision=revision,actors=actors)

def save_room(folder,backups,request):
    name=request['room']
    path,raw,revision,data=read_room(folder,name)
    if revision!=request['revision']:raise FileExistsError
    number=request['id']
    if type(number)!=int:raise ValueError
    operation=request.get('operation','update')
    custom=custom_id(name) and number>0
    if operation!='update' and not custom:raise ValueError
    if operation=='create':
        if number!=max(o['id'] for o in data['objects'])+1:raise ValueError
        obj=dict(id=number,parent=0,verbs=[],approach=None,interactAtDistance=False)
        # La primera coincidencia gana en el visor. Se reserva el índice 0 para Entrada.
        data['objects'].insert(1,obj)
    else:
        obj=next((o for o in editable_objects(name,data) if o['id']==number),None)
        if obj is None:raise ValueError
        if operation=='delete':
            data['objects'].remove(obj)
            data['transitions']=[t for t in data['transitions'] if t['object']!=number]
            return commit(folder,backups,path,'sala-'+name,raw,revision,data)
        if operation!='update':raise ValueError
    if operation=='create' or 'title' in request:
        title=request.get('title')
        if not custom or not isinstance(title,str) or not 1<=len(title.strip())<=32 or not title.isprintable() or not title.strip().strip('@'):
            raise PathError('Escribe un nombre de objeto de 1 a 32 caracteres.')
        obj['name']=title.strip()
    coords=request['coords']
    if not isinstance(coords,list) or len(coords)!=7 or any(type(n)!=int for n in coords):raise ValueError
    x,y,w,h,ax,ay,facing=coords
    if not (0<=x<x+w<=data['width'] and 0<=y<y+h<=data['height'] and 0<=facing<=3):raise ValueError
    if [ax,ay]!=obj['approach'] and not (0<=ax<data['width'] and 0<=ay<data['height']):raise ValueError
    if 'interactAtDistance' in request:
        remote=request['interactAtDistance']
        if (not custom and 'interactAtDistance' not in obj) or type(remote)!=bool:raise ValueError
        obj['interactAtDistance']=remote
    if 'rule' in request:
        if not custom:raise PathError('Solo puedes asignar reglas a objetos de salas nuevas.')
        rule=request['rule']
        if rule is None:obj.pop('rule',None)
        else:
            validate_rule(rule)
            obj['rule']=rule
    if 'destination' in request:
        dest=request['destination']
        if not custom_id(name) or not number:raise ValueError
        if dest is not None:
            if not custom_id(dest) or dest==name or not (folder/(dest+'.json')).is_file():raise ValueError
            if read_room(folder,dest)[3].get('background') not in room_ids:raise ValueError
        links=[link for link in data['transitions'] if link['object']!=number]
        if dest is not None:links.append(dict(object=number,destination=dest))
        data['transitions']=links
    obj.update(x=x,y=y,width=w,height=h,approach=[ax,ay],facing=facing)
    return commit(folder,backups,path,'sala-'+name,raw,revision,data)

def commit(folder,backups,path,name,raw,revision,data):
    updated=(json.dumps(data,ensure_ascii=False,indent=2)+'\n').encode()
    return commit_bytes(folder,backups,path,name,raw,revision,updated)

def commit_bytes(folder,backups,path,name,raw,revision,updated):
    backups.mkdir(parents=True,exist_ok=True)
    backup=backups/f'{name}-{revision}.json'
    if not backup.exists():backup.write_bytes(raw)
    tmp=tempfile.NamedTemporaryFile(dir=folder,delete=False)
    try:
        with tmp:tmp.write(updated)
        if path.read_bytes()!=raw:raise FileExistsError
        os.replace(tmp.name,path)
    finally:
        Path(tmp.name).unlink(missing_ok=True)
    return hashlib.sha256(updated).hexdigest()

def graph_data(folder):
    raw=(folder/'favor.json').read_bytes()
    _,_,book_revision,book=read_book(folder,'playa')
    return raw,dict(graph=json.loads(raw),revision=hashlib.sha256(raw).hexdigest(),
                    bookRevision=book_revision,book=book,flags=FLAGS,topics=TOPICS)

class Editor(BaseHTTPRequestHandler):
    def send(self,status,data,mime='application/json'):
        payload=data if isinstance(data,bytes) else json.dumps(data).encode()
        self.send_response(status)
        self.send_header('Content-Type',mime)
        self.send_header('Cache-Control','no-store')
        self.send_header('Content-Length',str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)
    def do_GET(self):
        if self.path.startswith('/room-background/'):
            try:
                path=background_path(self.server.assets,self.path[len('/room-background/'):])
                raw=read_custom_background(path)
            except (OSError,ValueError,RuntimeError):
                return self.send(404,dict(error='Fondo no encontrado.'))
            return self.send(200,raw,'image/png')
        if self.path=='/colors' or self.path.startswith('/colors/'):
            try:
                rooms,assets=self.server.rooms,self.server.assets
                if self.path=='/colors':
                    return self.send(200,dict(rooms=colores.catalog(rooms,assets)))
                name=self.path[len('/colors/'):]
                if not colores.exists(assets,name):return self.send(404,dict(error='Fondo desconocido.'))
                return self.send(200,colores.preview(rooms,assets,name))
            except (OSError,ValueError):
                return self.send(500,dict(error='No se pudo leer el fondo, la paleta o la tabla de colores.'))
        if self.path=='/animations':
            return self.send(200,animaciones.catalog(self.server.assets))
        if self.path.startswith('/animation/'):
            name=self.path[len('/animation/'):]
            if not animaciones.exists(self.server.assets,name):return self.send(404,{})
            _,_,revision,data=animaciones.read(self.server.assets,name)
            return self.send(200,dict(revision=revision,data=data))
        if self.path.startswith('/sprite/') and self.path.endswith('.png'):
            name=self.path[len('/sprite/'):-4]
            if not animaciones.exists(self.server.assets,name):return self.send(404,{})
            file=self.server.assets/'sprites'/(name+'.png')
            return self.send(200,file.read_bytes(),'image/png')
        if self.path=='/graph':
            with self.server.lock:
                _,data=graph_data(self.server.folder)
            return self.send(200,data)
        if self.path=='/custom-rooms':
            with self.server.lock:return self.send(200,custom_list(self.server.rooms))
        if self.path in ['/room/'+name for name in room_ids] or (self.path.startswith('/room/') and
                custom_id(self.path[6:]) and (self.server.rooms/(self.path[6:]+'.json')).is_file()):
            name=self.path.split('/')[-1]
            _,_,revision,data=read_room(self.server.rooms,name)
            objects=data['objects']
            data['objects']=editable_objects(name,data)
            result=dict(revision=revision,room=data)
            if name=='0039':
                _,_,digest,layouts=laberinto.read_layouts(self.server.rooms)
                details={o['id']:o for o in objects if 526<=o['id']<=546 and o['id']!=538 and 9 in o['verbs']}
                result['maze']=dict(revision=digest,layouts=layouts,pairs=laberinto.combinations(layouts),details=details,
                    catalog=capas.AVAILABLE,options=[sorted(laberinto.available_areas(data,layouts,n)) for n in (1,11)])
            return self.send(200,result)
        if self.path in static:
            file=static[self.path]
            mime={'.html':'text/html; charset=utf-8','.css':'text/css','.js':'text/javascript','.png':'image/png','.json':'application/json'}
            return self.send(200,file.read_bytes(),mime[file.suffix])
        if self.path in ['/book/'+name for name in books]:
            _,_,revision,data=read_book(self.server.folder,self.path.split('/')[-1])
            result=dict(revision=revision,lines=entries(data))
            if self.path=='/book/prologo':
                fields=('font','ink','y','ticks','music','until','fastOnly')
                result['prologue']={card['offset']:{field:card[field] for field in fields} for card in data['cards']}
            if self.path=='/book/sala90':
                result['spacings']=[len(text) for text in data['spaces']]
            if self.path=='/book/creditos':
                result['cards']=[dict(ticks=c['ticks'],layout=[line[:2] for line in c['lines']]) for c in data]
                result['palette']=json.loads((root/'assets/palettes/0089.json').read_text('utf8'))
            if self.path=='/book/mansion':
                result['notice']=json.loads((root/'game/rooms/caniches.json').read_text('utf8'))['notice']
                result['palette']=json.loads((root/'assets/palettes/0036.json').read_text('utf8'))
            return self.send(200,result)
        self.send(404,{})
    def do_POST(self):
        if self.path not in ('/save','/save-colors','/save-animation','/create-track','/save-actors','/create-room','/save-room','/room-background','/room-masks','/save-paths','/path-links','/preview-path','/save-layer','/save-piece','/save-graph','/check-graph') or self.headers.get('Origin')!=self.server.origin or self.headers.get('Content-Type')!='application/json':
            return self.send(403,{})
        try:
            n=int(self.headers.get('Content-Length','0'))
            # 32 actores con 24 respuestas cada uno, incluso con caracteres escapados en JSON.
            limit=4*1024*1024 if self.path=='/save-actors' else 256000
            if self.path=='/room-background':
                limit=6*1024*1024
                if not 0<n<=limit:raise PathError('La solicitud debe ocupar entre 1 byte y 6 MiB.')
            if self.path=='/room-masks':
                limit=12*1024*1024
                if not 0<n<=limit:raise PathError('La solicitud debe ocupar entre 1 byte y 12 MiB.')
            if not 0<n<=limit:raise ValueError
            request=json.loads(self.rfile.read(n))
            if not isinstance(request,dict):raise ValueError
            with self.server.lock:
                if self.path=='/save-colors':
                    path,raw,revision,updated=colores.edit(self.server.rooms,self.server.assets,request)
                    revision=commit_bytes(path.parent,self.server.backups,path,path.stem,raw,revision,updated)
                    return self.send(200,dict(revision=revision))
                if self.path in ('/save-animation','/create-track'):
                    name=request['id']
                    path,raw,revision,data=animaciones.read(self.server.assets,name)
                    if revision!=request['revision']:raise FileExistsError
                    if self.path=='/create-track':animaciones.create_track(data,request)
                    else:animaciones.edit(data,request)
                    revision=commit(path.parent,self.server.backups,path,'animacion-'+name,raw,revision,data)
                    return self.send(200,dict(revision=revision,data=data))
                if self.path=='/save-actors':
                    return self.send(200,save_actors(self.server.rooms,self.server.assets,self.server.backups,request))
                if self.path=='/create-room':
                    return self.send(200,create_room(self.server.rooms,request))
                if self.path in ('/save-graph','/check-graph'):
                    folder=self.server.folder
                    raw,data=graph_data(folder)
                    if any(data[k]!=request[k] for k in ('revision','bookRevision')):raise FileExistsError
                    report=validate(request['graph'],data['book'])
                    if self.path=='/save-graph':
                        report['revision']=commit(folder,self.server.backups,folder/'favor.json','favor',raw,data['revision'],request['graph'])
                    return self.send(200,report)
                if self.path in ('/save-paths','/path-links','/preview-path','/save-layer','/save-piece'):
                    name=request['room']
                    path,raw,revision,data=read_room(self.server.rooms,name)
                    if revision!=request['revision']:raise FileExistsError
                    pair=request.get('pair')
                    if name=='0039':
                        target,old,digest,layouts=laberinto.read_layouts(self.server.rooms)
                        if digest!=request.get('layoutRevision'):raise FileExistsError
                        if self.path=='/save-piece':
                            piece=request['piece']
                            slot=None
                            if request['action'] in ('add','remove'):
                                slot=capas.edit_layers(data,layouts,request,tile_size)
                            elif request['action']=='areas':
                                laberinto.edit_areas(data,layouts,piece,request['areas'])
                            else:
                                piece=laberinto.edit_piece(data,layouts,request)
                            digest=commit(self.server.rooms,self.server.backups,target,'laberinto',old,digest,layouts)
                            return self.send(200,dict(revision=digest,piece=piece,slot=slot,layouts=layouts,pairs=laberinto.combinations(layouts)))
                        if self.path=='/save-layer':
                            laberinto.move_layer(data,layouts,request,tile_size)
                            digest=commit(self.server.rooms,self.server.backups,target,'laberinto',old,digest,layouts)
                            return self.send(200,dict(revision=digest))
                        before=deepcopy(data)
                    elif self.path in ('/save-layer','/save-piece') or pair is not None:
                        raise PathError('Selecciona el laberinto.')
                    edits=request.get('links',[])
                    templates=request.get('templates',[])
                    if name=='0039' and (templates or edits or self.path=='/path-links'):
                        raise PathError('El laberinto calcula los pasos al combinar las piezas.')
                    if self.path=='/path-links':
                        # Mostrar también las conexiones que se pueden volver a activar.
                        apply_paths({**deepcopy(data),'routes':[]},request['shapes'],[],templates)
                        return self.send(200,dict(links=connections(data,request['shapes'])))
                    changed=apply_paths(data,request['shapes'],edits,templates)
                    if name=='0039':
                        if changed:laberinto.protect_connections(before,data,layouts,changed)
                        if pair is not None:laberinto.rebuild(data,layouts,pair)
                    if self.path=='/preview-path':
                        if request.get('crossing'):
                            if name!='0039' or pair is None:
                                raise PathError('Elige dos piezas del laberinto para simular el cruce.')
                            guide=request.get('guide',False)
                            seed=request.get('seed',list(laberinto.SCRIPT_SEED))
                            result=laberinto.crossing_preview(data,layouts,pair,request['points'],seed,
                                guide,request.get('entry',0),request.get('guideTarget'))
                            result['art']=laberinto.camera_art(self.server.assets,layouts,pair,result['nextPair'],guide)
                            return self.send(200,result)
                        result=preview(data,request['points'])
                        if name=='0039' and pair is not None:
                            result['frames']=walk_frames(data,result['path'])
                        if data.get('customMasks'):
                            # El visor F7 usa Actor::step() con pasos de 4 × 1.
                            result['frames']=walk_frames(data,result['path'],4,1)
                            areas=data['areas']
                            result['depths']=[areas[nearest(areas,f[:2])[0]]['customDepth'] for f in result['frames']]
                        return self.send(200,result)
                    if not changed:raise PathError('No hay cambios en los caminos.')
                    if name=='0039' and pair is not None:
                        for i in changed:before['areas'][i]['corners']=data['areas'][i]['corners']
                        data=before
                    revision=commit(self.server.rooms,self.server.backups,path,'sala-'+name,raw,revision,data)
                    return self.send(200,dict(revision=revision,changed=changed,routes=data["routes"],areas=data["areas"]))
                if self.path=='/room-background':
                    revision=save_background(self.server.rooms,self.server.assets,self.server.backups,request)
                elif self.path=='/room-masks':
                    revision=save_masks(self.server.rooms,self.server.assets,self.server.backups,request)
                elif self.path=='/save-room':
                    revision=save_room(self.server.rooms,self.server.backups,request)
                else:revision=save(self.server.folder,self.server.backups,request)
            self.send(200,dict(revision=revision))
        except (GraphError,PathError) as e:self.send(400,dict(error=str(e)))
        except FileExistsError:self.send(409,dict(error='El archivo cambió. Copia tus cambios y recarga la página.'))
        except (ValueError,TypeError,KeyError):self.send(400,dict(error='Revisa el texto y conserva las variables entre llaves.'))
        except OSError:self.send(500,dict(error='No se pudo escribir el archivo. Comprueba los permisos.'))

def server(port=8139,folder=root/'game/dialogues',backups=root/'build/copias-dialogos'):
    http=ThreadingHTTPServer(('127.0.0.1',port),Editor)
    http.origin=f'http://127.0.0.1:{http.server_port}'
    http.lock=Lock()
    http.folder=folder
    http.assets=folder.parent.parent/'assets'
    http.rooms=folder.parent/'rooms'
    http.backups=backups
    return http
if __name__=='__main__':
    with server() as http:
        print(http.origin,flush=True)
        if '--abrir' in sys.argv:webbrowser.open(http.origin)
        http.serve_forever()
