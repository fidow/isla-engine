"""Compila sólo PNG, JSON y texto independiente. No lee MONKEY ni src."""
import hashlib,io,json,re,sys,zlib
from ramas import emit_graph, validate_rule
from validar_inicio import validate_opening
from pathlib import Path
from PIL import Image
base=Path(__file__).resolve().parents[1]
def read(rel): return json.loads((base/rel).read_text('utf8'))
def seq(items):return '{'+','.join(map(str,items))+'}'
def cell(item):
    values=[item[k] for k in ('u','v','w','h','x','y')]
    if item.get('dx') or item.get('dy'):
        values.extend((item.get('dx',0),item.get('dy',0)))
    return seq(values)
mode4=read('game/colores_modo4.json')
ega_tables=read('assets/ega.json')
def room_colors(name,*keys):
    indices=list(range(16))
    for key in keys:
        for source,target in mode4[key]:
            if any(type(i)!=int or not 0<=i<16 for i in (source,target)):
                raise ValueError(f'Índice de color no válido en sala {key}')
            indices[target]=source
    emit('inline constexpr Byte '+name+'Mode4[]='+seq(indices)+';')
    return name+'Mode4'

# Un solo bloque sin pérdida. Dos imágenes con idénticos índices pueden
# compartir píxeles aunque usen paletas, máscaras o dimensiones distintas.
pixels=bytearray()
offsets={}
def pack_pixels(out):
    packed=zlib.compress(pixels,9)
    if zlib.decompress(packed)!=pixels:
        raise ValueError('Los píxeles comprimidos no coinciden con el atlas')
    print('#pragma once\n#include "engine/core/inflate.hpp"\n#include <cstdlib>',file=out)
    print('namespace isla::art {',file=out)
    print('inline constexpr unsigned char packedPixels[]={',file=out)
    for i in range(0,len(packed),128):
        print(','.join(map(str,packed[i:i+128]))+',',file=out)
    print('};',file=out)
    print('struct PixelStore {',file=out)
    print(f'    unsigned char pixels[{len(pixels)}];',file=out)
    print('    PixelStore(){if(!inflatePixels(packedPixels,pixels))std::abort();}',file=out)
    print('};\ninline const PixelStore store;\n}',file=out)

def store_pixels(name,data):
    if data not in offsets:
        offsets[data]=len(pixels)
        pixels.extend(data)
    emit(f'inline constexpr const Byte* {name}Data=::isla::art::store.pixels+{offsets[data]};')

def read_background(raw,width,height):
    """El editor y el compilador aceptan el mismo formato de fondo."""
    if len(raw)>4*1024*1024:
        raise ValueError('El PNG supera 4 MiB.')
    if len(raw)<33 or raw[:8]!=b'\x89PNG\r\n\x1a\n' or raw[12:16]!=b'IHDR':
        raise ValueError('Se necesita un PNG válido.')
    if not raw.endswith(bytes.fromhex('00000000 49454e44 ae426082')):
        raise ValueError('Faltan datos de cierre del PNG.')
    if (int.from_bytes(raw[16:20],'big'),int.from_bytes(raw[20:24],'big'))!=(width,height):
        raise ValueError(f'El fondo debe medir {width} × {height} píxeles.')
    if raw[24]>8 or raw[25] not in (2,3,6):
        raise ValueError('Usa un PNG RGB, RGBA o con paleta de hasta 8 bits por canal.')
    try:
        with Image.open(io.BytesIO(raw),formats=['PNG']) as image:
            image.verify()
        with Image.open(io.BytesIO(raw),formats=['PNG']) as image:
            if image.is_animated:
                raise ValueError('El fondo debe ser un PNG sin animación.')
            rgba=image.convert('RGBA')
            if rgba.getchannel('A').getextrema()!=(255,255):
                raise ValueError('El fondo debe ser opaco, sin transparencia.')
            return rgba.convert('RGB').tobytes()
    except (OSError,SyntaxError,Image.DecompressionBombError,EOFError,IndexError) as error:
        raise ValueError('El PNG está dañado.') from error

def validate_masks(masks,depths,data):
    if not isinstance(masks,list) or len(masks)!=2:
        raise ValueError('Se necesitan dos planos de profundidad.')
    if (not isinstance(depths,list) or len(depths)!=len(data['areas'])
            or any(type(depth)!=int or not 0<=depth<=2 for depth in depths)):
        raise ValueError('Cada zona necesita una profundidad de 0, 1 o 2.')
    size=data['width']*data['height']
    for plane in masks:
        if not isinstance(plane,list):
            raise ValueError('Cada plano debe ser una lista de tramos.')
        last=-1
        for run in plane:
            if (not isinstance(run,list) or len(run)!=2 or not all(type(v)==int for v in run)
                    or not last<run[0]<run[1]<=size):
                raise ValueError('Tramo fuera del fondo, solapado o sin unir al anterior.')
            last=run[1]

def emit_masks(info,masks):
    width,height=info['width'],info['height']
    deeper='nullptr'
    # Un segundo plano vacío debe ocultar cero píxeles aunque el primero esté lleno.
    for name,runs in zip(('foreground2','foreground'),reversed(masks)):
        plane=bytearray(width*height)
        for start,end in runs:
            plane[start:end]=b'\xff'*(end-start)
        store_pixels(name,bytes(plane))
        emit('inline constexpr Bitmap '+name+seq([width,height,name+'Data','nullptr',deeper])+';')
        deeper='&'+name

def custom_background(key,info):
    digest=info['customBackground']
    if not isinstance(digest,str) or not re.fullmatch('[a-f0-9]{64}',digest) or not re.fullmatch('[1-9][0-9]{3}',key):
        raise ValueError(f'{key}: fondo personalizado inválido')
    path=base/'assets/backgrounds/custom'/f'{digest}.png'
    if path.is_symlink() or path.parent.is_symlink() or not path.is_file():
        raise ValueError(f'{key}: falta el fondo {path.name}')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=digest:
        raise ValueError(f'{key}: el PNG ha cambiado. Vuelve a importarlo en el editor.')
    width,height=info['width'],info['height']
    store_pixels('background',read_background(raw,width,height))
    emit('inline constexpr Bitmap background'+seq([width,height,'backgroundData','nullptr','nullptr','nullptr','nullptr','true'])+';')

def bitmap(name,rel,lut=None,*,next_plane=None,mask_size=None):
    im=Image.open(base/'assets'/rel)
    if im.mode not in ['1','P']:raise ValueError(rel+' debe conservar su paleta')
    if mask_size and (im.mode!='1' or im.size!=mask_size):
        raise ValueError(f'{rel} necesita una máscara de 1 bit de tamaño {mask_size}')
    local='nullptr'
    if rel.startswith('objects/'):
        key=Path(rel).stem
        deeper=None
        for index in range(len(read(f'game/rooms/{key[:4]}.json')['masks']),0,-1):
            label=f'{name}Mask{index}'
            bitmap(label,f'object-masks/{key}-{index}.png',next_plane=deeper,mask_size=im.size)
            deeper=label
        if deeper:local='&'+deeper
    colors=ega='nullptr'
    if rel.startswith('backgrounds/') and Path(rel).stem in ega_tables:
        table=ega_tables[Path(rel).stem]
        if not isinstance(table,str) or not re.fullmatch('[a-fA-F0-9]{512}',table):
            raise ValueError(f'Tabla EGA no válida para {rel}')
        store_pixels(name+'Ega',bytes.fromhex(table))
        ega=name+'EgaData'
    if rel.startswith('backgrounds/') and Path(rel).stem in mode4:
        colors=room_colors(name,Path(rel).stem)
    data=bytes(im.getdata())
    if lut:
        assert max(data)<len(lut)
        emit('inline constexpr Byte '+name+'Colors[]='+seq(lut)+';')
    store_pixels(name,data)
    emit('inline constexpr Bitmap '+name+seq([im.width,im.height,name+'Data',name+'Colors' if lut else 'nullptr','&'+next_plane if next_plane else 'nullptr',local,colors,'false',ega])+';')
def costume(name,key,info=None):
    if info is None:info=read(f'assets/animations/{key}.json')
    bitmap(name+'Sheet',f'sprites/{key}.png',info['palette'])
    emit('inline const Costume '+name+'{'+name+'Sheet,')
    emit(seq(cell(c) for c in info['frames'])+',{')
    for action,layers in info['actions'].items():
        emit('{'+action+',{')
        for layer,track in layers.items():
            keys=track['frames'] if track else [-1]
            flags={'pause':-1,'resume':-2,'counter':-3,'control120':-4}
            fields=[layer,int(bool(track and track['loop'])),seq(flags.get(k,k) for k in keys)]
            if keys==['pause']:fields.append('true')
            emit(seq(fields)+',')
        emit('}},')
    emit('},true};' if info.get('mirrorFlag') else '}};')
def workshop_rule(rule):
    fields=[json.dumps(rule[k]) for k in ('required','expected','change','value')]
    fields+=['U'+json.dumps(rule.get(k,''),ensure_ascii=False) for k in ('blocked','success')]
    if 'extra' in rule:
        fields.append('true' if rule['mode']=='any' else 'false')
        fields.append(seq(seq([json.dumps(c['required']),json.dumps(c['expected'])]) for c in rule['extra']))
    return seq(fields)

def workshop_actors(name,data,costumes):
    actors=data.get('actors',[])
    if not isinstance(actors,list) or len(actors)>32:
        raise ValueError(f'{name}: se admiten hasta 32 personajes por sala')
    result=[]
    for i,actor in enumerate(actors,1):
        error=f'{name}: personaje {i}'
        if not isinstance(actor,dict) or set(actor)-{'dialogue','depth'}!={'costume','action','x','y'}:
            raise ValueError(f'{error} inválido')
        depth=actor.get('depth',0)
        if 'depth' in actor and (type(depth)!=int or not 0<=depth<=2
                or 'customBackground' not in data or 'customMasks' not in data):
            raise ValueError(f'{error}: profundidad sin planos o fuera de rango')
        key,action=actor['costume'],actor['action']
        if not isinstance(key,str) or len(key)!=4 or not key.isascii() or not key.isdigit():
            raise ValueError(f'{error}: traje inválido')
        if not (isinstance(action,str) and 1<=len(action)<=4 and action.isascii()
                and action.isdigit() and action[0]!='0' and 4<=int(action)<=1023):
            raise ValueError(f'{error}: acción inválida')
        x,y=actor['x'],actor['y']
        if type(x)!=int or type(y)!=int or not 0<=x<data['width'] or not 0<=y<data['height']:
            raise ValueError(f'{error}: posición fuera de la sala')
        if key not in costumes:
            path=base/'assets/animations'/(key+'.json')
            if not path.is_file() or not (base/'assets/sprites'/(key+'.png')).is_file():
                raise ValueError(f'{error}: traje {key} desconocido')
            info=json.loads(path.read_bytes())
            count=len(info['frames'])
            costumes[key]={a for a,layers in info['actions'].items()
                           if any(type(f) is int and 0<=f<count for t in layers.values() if t for f in t['frames'])}
            costume('costume'+key,key,info)
        if action not in costumes[key]:
            raise ValueError(f'{error}: el traje {key} no contiene la acción {action}')
        conversation='{}'
        if 'dialogue' in actor:
            if str(base) not in sys.path:sys.path.insert(0,str(base))
            from editor.animaciones import validate_dialogue, validate_gesture
            d=actor['dialogue']
            validate_dialogue(d)
            if any('give' in c for c in d['choices']):
                validate_gesture(read('assets/animations/'+key+'.json'))
                validate_gesture(read('assets/animations/0001.json'))
            def literal(value):return 'U'+json.dumps(value,ensure_ascii=False)
            def exchange(choice):
                fields=[literal(choice['question']),literal(choice['answer'])]
                branch='topic' in choice or 'nextTopic' in choice or 'give' in choice
                if 'rule' in choice:fields.append(workshop_rule(choice['rule']))
                elif branch:fields.append('{}')
                if branch:
                    fields.extend([json.dumps(choice.get('topic','inicio')),json.dumps(choice.get('nextTopic',''))])
                if 'give' in choice:fields.append(json.dumps(choice['give']))
                return seq(fields)
            choices=seq(exchange(c) for c in d['choices'])
            conversation=seq([literal(d['name']),literal(d['greeting']),choices])
        result.append(seq(['&costume'+key,int(action),seq([x,y]),conversation,depth]))
    return seq(result)
def room(key,blocked=()):
    info=read(f'game/rooms/{key}.json')
    art=info.get('background',key)
    if not isinstance(art,str) or len(art)!=4 or not art.isdigit():raise ValueError(key)
    depths=[a['depth'] for a in info['areas']]
    custom='customMasks' in info
    if custom:
        if 'customBackground' not in info:
            raise ValueError(f'{key}: las máscaras personalizadas requieren un fondo propio')
        depths=[a.get('customDepth') for a in info['areas']]
        validate_masks(info['customMasks'],depths,info)
    if 'customBackground' in info:
        custom_background(key,info)
        masks=[]
        if custom:emit_masks(info,info['customMasks'])
    else:
        bitmap('background',f'backgrounds/{art}.png')
        masks=info['masks']
    deeper=None
    for index in reversed(range(len(masks))):
        label='foreground' if index==0 else 'foreground'+str(index+1)
        bitmap(label,'masks/'+info['masks'][index],next_plane=deeper,mask_size=(info['width'],info['height']))
        deeper=label
    if not deeper and not custom:emit(f"inline constexpr Bitmap foreground{{{info['width']},{info['height']},nullptr}};")
    emit('inline constexpr Color palette[]='+seq('0xff'+hexcode for hexcode in read(f'assets/palettes/{art}.json'))+';')
    emit('inline const WalkMap walkmap{{')
    for i,a in enumerate(info['areas']):
        flags=a['flags']|(128 if i in blocked else 0)
        emit(seq([seq([seq(seq(pt) for pt in a['corners'])]),depths[i],a['scale'],flags])+',')
    emit('},'+seq(seq(seq(r) for r in row) for row in info['routes'])+'};')
    emit('inline const Room scene{background,foreground,palette,walkmap,')
    emit(seq(seq(row) for row in info['scaling'])+',{')
    for obj in info['objects']:
        emit(seq([obj['id'],'U'+json.dumps(obj['name'].strip('@').replace(chr(15),'™'),ensure_ascii=False),seq([obj['x'],obj['y']]),seq([obj['width'],obj['height']]),seq(obj['approach']),obj['facing'],str(obj.get('interactAtDistance',False)).lower()])+',')
    emit('}};')
    for obj in info['objects']:
        emit('inline constexpr Point approach'+str(obj['id'])+seq(obj['approach'])+';')
def ad_notes(song,key):
    # En la edición AD todos los finales de nota preceden a los ataques
    # simultáneos. Se libera la primera voz de la misma pista y altura.
    events={0:[],song['length']:[]}
    previous=0
    for note in song['notes']:
        start,duration,channel,pitch,velocity=note
        if not (previous<=start<=song['length'] and 0<duration<=song['length']-start and
                0<=channel<len(song['instruments']) and 0<=pitch<=127 and 0<=velocity<=127):
            raise ValueError(f'Nota inválida en {key}: {note}')
        events.setdefault(start,[]).append((channel,pitch,True))
        events.setdefault(start+duration,[]).append((channel,pitch,False))
        previous=start
    active=[None]*9
    notes=[]
    pulse=previous=0
    for tick in sorted(events):
        if tick>previous:pulse+=max(1,(tick-previous)//2)
        previous=tick
        for channel,pitch,attack in sorted(events[tick],key=lambda e:e[2]):
            if attack:
                # El controlador ignora los ataques si no queda ninguna voz.
                if None not in active:continue
                slot=active.index(None)
                note=[pulse,0,channel,pitch,slot]
                active[slot]=note
                notes.append(note)
            else:
                for slot,note in enumerate(active):
                    if note and note[2]==channel and note[3]==pitch:
                        note[1]=pulse-note[0]
                        active[slot]=None
                        break
    if not notes or any(active) or not 1<=song['tempoByte']<=255:
        raise ValueError(f'Partitura AD inválida en {key}')
    return pulse,notes
def music(key,name,song=None):
    if song is None:song=read(f'assets/music/{key}.json')
    def op(data):return seq(data[k] for k in ('characteristics','level','attackDecay','sustainRelease','wave'))
    emit('inline constexpr audio::Instrument '+name+'Instruments[]={')
    for instrument in song['instruments']:
        emit(seq([instrument['feedback'],op(instrument['modulator']),op(instrument['carrier'])])+',')
    emit('};')
    emit('inline constexpr audio::Note '+name+'Notes[]={')
    period,notes=ad_notes(song,key)
    for note in notes:emit(seq(note)+',')
    emit('};')
    emit('inline constexpr audio::Score '+name+seq([song['tempoByte'],period,int(song['loop']),name+'Instruments',name+'Notes'])+';')
def prologue():
    data=read('game/dialogues/prologo.json')
    small=read('assets/fonts/2.json')
    song=read('assets/music/0110.json')
    tempo=song['tempoByte']
    marks,cues=validate_opening(data,{2:small,4:read('assets/fonts/4.json')},tempo)
    emit('namespace prologue {')
    room('0010')
    bitmap('img113','objects/0010-0113.png')
    costume('clouds','0059')
    costume('shine','0111')
    bitmap('smallAtlas','fonts/2.png',[0,13,0])
    emit('inline constexpr int smallHeight='+str(small['height'])+';')
    emit('inline const Font smallFont{smallAtlas,{')
    small['glyphs'].setdefault('™',small['glyphs'][chr(15)])
    for char,metrics in small['glyphs'].items():
        emit(seq([ord(char),cell(metrics)])+',')
    emit('}};')
    emit('struct Card {std::vector<std::u32string> variants;int font,ink,y,ticks,music,until;};')
    emit('inline const std::vector<Card> cards={')
    for row in data['cards']:
        variants=seq('U'+json.dumps(v,ensure_ascii=False) for v in row['variants'])
        emit(seq([variants,*[row[k] for k in ('font','ink','y','ticks','music','until')]])+',')
    emit('};')
    emit('struct Cue {int music,until,wait;};')
    emit('inline constexpr Cue cues[]='+seq(seq(cue) for cue in cues)+';')
    music('0110','theme',song)
    for key,at in marks.items():
        emit('inline constexpr int '+key+'At='+str(at)+';')
    emit('}')

def forest():
    emit('namespace woods {')
    room('0058')
    room_colors('petals','0058','0215')
    emit('inline constexpr Bitmap petalsBackground=[] {auto bg=background;bg.mode4Colors=petalsMode4;return bg;}();')
    costume('firefly','0114')
    bitmap('turningSign','objects/0058-0661.png')
    lines=read('game/dialogues/bosque.json')
    emit('enum class Line '+seq(lines)+';')
    emit('inline const std::map<Line,std::vector<std::u32string>> lines={')
    for key,pages in lines.items():
        emit('{Line::'+key+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};')
    data=read('game/rooms/bosque.json')
    objects={o['id']:o for o in read('game/rooms/0058.json')['objects']}
    for i in sorted({layer['object'] for r in data.values() for layer in r['layers']}):
        if i<666:bitmap(f'tile{i}',f'objects/0058-{i:04}.png')
    emit('struct Layer{Bitmap image; Point pos;}; struct Exit{int id,destination,entry; Point walk;};')
    emit('struct Clearing{const Room* room; std::vector<Layer> layers; std::vector<Exit> exits;};')
    routes=read('game/rooms/0058.json')['routes']
    # Un desvío puede atravesar una zona desactivada en otra variante.
    neighbors=[{n for a,b,n in row if a<=n<=b} for row in routes]
    emit('inline const auto yellowFlowers=[](){auto p=std::to_array(palette);p[196]=p[176];p[197]=p[177];return p;}();')
    variants=[]
    for number,r in data.items():
        for alternate in range(2 if number in ('207','209') else 1):
            tag=number+('b' if alternate else '')
            active=set(r['areas'])
            hidden=set()
            # El ramal izquierdo de 201 necesita el enlace vertical de 98 a 110.
            if number=='201':active.add(19)
            if number=='207':
                active={5} if alternate else {0,28}
                hidden={666,669} if alternate else {668}
            if number=='209':
                if alternate:hidden={502}
                else:
                    active.remove(2)
                    hidden={668}
            emit('inline const WalkMap map'+tag+'=[](){auto m=walkmap;')
            emit('for(auto& a:m.areas)a.flags=128;')
            for i in sorted(active):emit(f'm.areas.at({i}).flags=0;')
            for start in sorted(active):
                queue=[start]
                hops={start:start}
                for node in queue:
                    for dest in sorted((neighbors[node]&active)-hops.keys()):
                        queue.append(dest)
                        hops[dest]=dest if node==start else hops[node]
                if set(hops)!=active:raise ValueError((tag,start,active-hops.keys()))
                row=seq(seq([dest,dest,hop]) for dest,hop in hops.items())
                emit(f'm.routes.at({start})={row};')
            emit('return m;}();')
            colors='yellowFlowers.data()' if number=='215' else 'palette'
            art='petalsBackground' if number=='215' else 'background'
            emit('inline const Room scene'+tag+'{'+art+',foreground,'+colors+',map'+tag+',scene.scaling,{')
            layers=[]
            exits=[]
            for layer in r['layers']:
                i,x,y=layer['object'],layer['x'],layer['y']
                if i in hidden:continue
                o=objects[i]
                if i<666:layers.append(seq(['tile'+str(i),seq([x,y])]))
                if not o['name']:continue
                dx,dy=o['approach']
                emit(seq([i,'U'+json.dumps(o['name'],ensure_ascii=False),seq([x,y]),seq([o['width'],o['height']]),seq([x+dx-o['x'],y+dy-o['y']]),o['facing']])+',')
                if i>=666:
                    path=r['paths'][{666:'fondo',667:'fondo',668:'derecha',669:'izquierda'}[i]]
                    exits.append(seq([i,path['room'],path['entry'],seq(path['walk'])]))
            emit('}};')
            variants.append(seq([int(number)+alternate*1000,seq(['&scene'+tag,seq(layers),seq(exits)])]))
    emit('inline const std::map<int,Clearing> clearings='+seq(variants)+';}')
    for key,name in [('0064','treasure'),('0061','master')]:
        emit('namespace '+name+' {')
        room(key)
        emit('}')

def sound_effects():
    def number(n,high=255):
        if type(n)!=int or not 0<=n<=high:raise ValueError(f'Parámetro de sonido fuera de rango: {n}')
        return n
    def flag(value):
        if type(value)!=bool:raise ValueError('Se esperaba un indicador de sonido')
        return str(value).lower()
    def op(d):return seq(number(d[k]) for k in ('characteristics','level','attackDecay','sustainRelease','wave'))
    def control(d):
        def ramp(key):return seq(number(d[key][k],15) for k in ('time','value'))
        limit=118*number(d['durationHigh'],15)+8*number(d['durationLow'],15)
        if flag(d['timed'])=='false':limit=0
        return seq([*(flag(d[k]) for k in ('enabled','randomHold','repeat','retrigger')),
                    number(d['target'],6),limit,ramp('first'),ramp('second'),number(d['hold'],15),number(d['release'],15)])
    emit('namespace sounds {')
    bank=[]
    for p in sorted((base/'assets/sounds').glob('*.json')):
        effect=read(p)
        key='effect'+p.stem
        lines=[]
        for i,v in enumerate(effect['voices']):
            segments=[]
            name=key+'line'+str(i)
            for j,s in enumerate(v['segments']):
                label=name+'changes'+str(j)
                if not s['changes']:raise ValueError(p)
                emit('inline constexpr audio::Change '+label+'[]={')
                for pair in s['changes']:
                    if len(pair)!=2 or not any(m['enabled'] for m in pair):raise ValueError(p)
                    emit(seq([seq(map(control,pair))])+',')
                emit('};')
                patch=seq([number(s['feedback']),op(s['modulator']),op(s['carrier'])])
                segments.append(seq([number(s['pitch'][0]),number(s['pitch'][1]),patch,label]))
            if not segments:raise ValueError(p)
            emit('inline constexpr audio::Segment '+name+'[]='+seq(segments)+';')
            lines.append(seq([flag(v['loop']),name]))
        if not 1<=len(lines)<=3:raise ValueError(p)
        emit('inline constexpr audio::Line '+key+'lines[]='+seq(lines)+';')
        emit('inline constexpr audio::Effect '+key+seq([number(effect['priority']),number(effect['group'],2),key+'lines'])+';')
        bank.append('&'+key)
    emit('inline constexpr const audio::Effect* bank[]='+seq(bank)+';')
    emit('}')

def export():
    pixels.clear()
    offsets.clear()
    emit('#include "engine/core/types.hpp"\n#include "engine/inventory/actions.hpp"\n#include <set>\n#include "engine/audio/effects.hpp"\nnamespace lookout { using namespace isla;')
    sound_effects()
    prologue()
    music('0106','landingMusic')
    music('0107','returnMusic')
    music('0103','churchMusic')
    music('0117','endingMusic')
    music('0118','creditsMusic')
    music('0111','ghostMusic')
    music('0053','crateMusic')
    music('0116','jungleMusic')
    music('0104','chapterMusic')
    music('0105','voyageTitleMusic')
    music('0102','crewMusic')
    music('0109','forestMusic')
    music('0114','trailMusic')
    music('0115','mysteryMusic')
    music('0108','openingMusic')
    music('0112','islandMusic')
    music('0101','barMusic')
    music('0100','shipMusic')
    emit('namespace ship {')
    for key,name in [('0070','river'),('0072','cabin')]:
        bitmap(name,'backgrounds/'+key+'.png')
        emit('inline constexpr Color '+name+'Colors[]='+seq('0xff'+c for c in read('assets/palettes/'+key+'.json'))+';')
    costume('disguise','0096')
    costume('captain','0032')
    costume('officer','0054')
    emit('struct Turn{int actor;std::vector<std::u32string> pages;};inline const std::vector<Turn> dialogue={')
    for line in read('game/dialogues/barco.json'):
        emit(seq([line['actor'],seq('U'+json.dumps(t,ensure_ascii=False) for t in line['pages'])])+',')
    emit('};inline const std::vector<Turn> hideout={')
    for line in read('game/dialogues/escondrijo.json'):
        emit(seq([line['actor'],seq('U'+json.dumps(t,ensure_ascii=False) for t in line['pages'])])+',')
    emit('};}')
    for key,name,items in [('0028','bar',[322,323,325,326,327,*range(335,378)]),('0041','galley',[324,331,333,378,894,898,899,900,902,903]),('0035','street',[*range(451,457),*range(462,472)])]:
        emit('namespace '+name+' {')
        room(key,[10] if name=='bar' else [])
        for i in items:bitmap('img'+str(i),f'objects/{key}-{i:04}.png')
        emit('inline const std::map<int,Bitmap> tiles='+seq(seq([i,'img'+str(i)]) for i in items)+';')
        if name=='bar':
            costume('leaders','0024')
            costume('chef','0026')
            costume('seated','0037')
        elif name=='galley':costume('gull','0031')
        else:
            costume('pedestrian','0018')
            costume('seller','0014')
            costume('men','0041')
            costume('rat','0042')
        emit('}')
    emit('namespace merchant {')
    bitmap('parchment','backgrounds/0063.png')
    emit('inline constexpr Color mapColors[]='+seq('0xff'+c for c in read('assets/palettes/0063.json'))+';')
    lines=read('game/dialogues/vendedor.json')
    emit('enum class Key '+seq(lines)+';')
    emit('inline const std::map<Key,std::vector<std::u32string>> lines={')
    for name,pages in lines.items():
        if not pages or not all(pages):raise ValueError(name)
        emit('{Key::'+name+','+seq('U'+json.dumps(t,ensure_ascii=False) for t in pages)+'},')
    emit('};}')
    music('0113','circusMusic')
    emit('namespace circus {')
    room('0051')
    costume('brothers','0027')
    costume('stunt','0040')
    for i in range(613,616):bitmap(f'flame{i}',f'objects/0051-{i:04}.png')
    lines=read('game/dialogues/circo.json')
    emit('enum class Cue '+seq(lines)+';')
    emit('inline const std::map<Cue,std::vector<std::u32string>> script={')
    for name,pages in lines.items():
        if not pages or not all(pages):raise ValueError(name)
        emit('{Cue::'+name+','+seq('U'+json.dumps(t,ensure_ascii=False) for t in pages)+'},')
    emit('};}')
    for namespace,key,book in [('bridge','0057','puente'),('gym','0043','gimnasio')]:
        emit('namespace '+namespace+' {')
        room(key)
        if namespace=='bridge':
            costume('troll','0020')
            emit('inline const WalkMap closedMap=[](){auto m=walkmap;m.areas.at(1).flags=128;m.areas.at(2).flags=128;return m;}();')
            emit('inline const Room closed{background,foreground,palette,closedMap,scene.scaling,scene.objects};')
        else:
            costume('smirk','0022')
            costume('student','0044')
            costume('machine','0107')
            bitmap('door','objects/0043-0592.png')
            emit('namespace inside {')
            room('0060')
            bitmap('door','objects/0060-0713.png')
            emit('}')
            emit('namespace portrait {')
            room('0076')
            costume('smoke','0076')
            for obj in range(792,798):
                bitmap('img'+str(obj),f'objects/0076-{obj:04}.png')
            emit('}')
        lines=read('game/dialogues/'+book+'.json')
        emit('enum class Cue '+seq(lines)+';')
        emit('inline const std::map<Cue,std::vector<std::u32string>> lines={')
        for label,pages in lines.items():
            if not pages or not all(pages):raise ValueError(label)
            emit('{Cue::'+label+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
        emit('};}')
    duels=read('game/duelos.json')
    # El orden de los bits de ISLA 9 no depende del orden de las claves JSON.
    topics='saludo plumero portero aliento perro vomito carrera granjero cicatriz panales soplon inteligencia modales asiento palabras simios'.split()
    if set(topics)!=set(duels['pairs']):raise ValueError('Temas de esgrima incompatibles')
    emit('namespace duel {')
    emit('enum class Topic '+seq(topics)+';')
    emit('struct Pair {Topic topic; std::u32string pirate,master,reply;};')
    emit('inline const std::array<Pair,16> pairs={{')
    for key in topics:
        entry=duels['pairs'][key]
        if any(len(entry[k])!=1 for k in ('pirate','master','reply')):raise ValueError(key)
        emit(seq(['Topic::'+key]+['U'+json.dumps(entry[k][0],ensure_ascii=False) for k in ('pirate','master','reply')])+',')
    emit('}};')
    for key in ['defaultAttacks','defaultReplies']:
        emit('inline const std::vector<std::u32string> '+key+'='+seq('U'+json.dumps(p[0],ensure_ascii=False) for p in duels[key])+';')
    for key in ['unresolvedMaster','yieldAttack','yieldReply']:
        symbol='unanswerableMaster' if key=='unresolvedMaster' else key
        emit('inline const std::u32string '+symbol+'=U'+json.dumps(duels[key][0],ensure_ascii=False)+';')
    rivals=read('game/rivales.json')
    emit('inline constexpr std::array<int,6> skill='+seq(str(rivals[str(i)]['skill']) for i in range(2,8))+';')
    emit('namespace road {')
    room('0049')
    costume('rival','0087')
    for prop in ['ink','idle','talk']:
        emit('inline constexpr std::array<int,6> '+prop+'='+seq(str(rivals[str(i)][prop]) for i in range(2,8))+';')
    emit('inline constexpr Byte colors[][16]={')
    for profile in range(2,8):
        palette=read('assets/animations/0087.json')['palette']
        for k,v in rivals[str(profile)]['palette'].items():palette[int(k)]=v
        emit(seq(palette)+',')
    emit('};')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for name,pages in read('game/dialogues/esgrima.json').items():
        emit('{'+json.dumps(name)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    emit('namespace carla {')
    room('0044')
    costume('fighter','0045')
    costume('resident','0025')
    bitmap('door','objects/0061-0722.png')
    bitmap('portrait','backgrounds/0062.png')
    bitmap('eyes','objects/0062-0723.png')
    emit('inline constexpr Color closeColors[]='+seq('0xff'+c for c in read('assets/palettes/0062.json'))+';')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for name,pages in read('game/dialogues/carla.json').items():
        emit('{'+json.dumps(name)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}}')
    forest()
    emit('namespace estate {')
    room('0036')
    bitmap('door','objects/0036-0473.png')
    bitmap('notice','objects/0036-0476.png')
    costume('dogs','0019')
    costume('thrower','0046')
    settings=read('game/rooms/caniches.json')
    lines=read('game/dialogues/mansion.json')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for name,pages in lines.items():
        if not pages or not all(pages):raise ValueError(name)
        emit('{'+json.dumps(name)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};')
    emit('struct Motion {int pose,ticks;}; inline constexpr Motion idle[]={')
    for m in settings['idle']:emit(seq([m['pose'],m['ticks']])+',')
    emit('};struct Label {const char* key;int x,y,ink;}; inline constexpr Label labels[]={')
    for cue,row in zip('notice dogs alive sleepingWord period animals production game'.split(),settings['notice'],strict=True):
        emit(seq([json.dumps(cue),row['x'],row['y'],row['ink']])+',')
    emit('};')
    emit('inline const WalkMap locked=[](){auto m=walkmap;for(int i=0;i<6;++i)m.areas.at(i).flags|=128;return m;}();')
    emit('inline const Room guarded{background,foreground,palette,locked,scene.scaling,scene.objects};')
    emit('namespace foyer {')
    room('0053')
    costume('sheriff','0023')
    costume('fall','0121')
    costume('debris','0122')
    costume('burst','0089')
    costume('nearDecor','0123')
    costume('farDecor','0124')
    emit('inline const WalkMap damaged=[](){auto m=walkmap;m.areas.at(15).flags|=128;return m;}();')
    emit('inline const Room broken{background,foreground,palette,damaged,scene.scaling,scene.objects};')
    emit('inline const std::map<std::string,std::vector<std::u32string>> script={')
    for key,pages in read('game/dialogues/despacho.json').items():
        if not pages or not all(pages):raise ValueError(key)
        emit('{'+json.dumps(key)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};')
    costume('windowJump','0088')
    for obj in [630,632,633,634,885,887,996]:bitmap('img'+str(obj),f'objects/0053-{obj:04}.png')
    emit('}}')
    emit('namespace departure {')
    chapter_font=read('assets/fonts/4.json')
    bitmap('narrationAtlas','fonts/4.png',[0,14,0])
    emit('inline constexpr int narrationHeight='+str(chapter_font['height'])+';')
    emit('inline const Font narrationFont{narrationAtlas,{')
    # SC 134 imprime el signo de marca con el carácter 15.
    chapter_font['glyphs'].setdefault('™',chapter_font['glyphs'][chr(15)])
    chapter_font['glyphs'].setdefault('…',chapter_font['glyphs']['^'])
    for char,metrics in chapter_font['glyphs'].items():
        emit(seq([ord(char),cell(metrics)])+',')
    emit('}};')
    for ns,key in [('title','0097'),('sea','0087'),('deck','0019'),('cabin','0007'),('hold','0008'),('passage','0009'),('galley','0014'),('mast','0017'),('recipe','0084'),('partThree','0098'),('partFour','0095'),('church','0078'),('altar','0045'),('nightSky','0010'),('portraitEnd','0089'),('beach','0020'),('jungle','0002'),('grove','0021'),('crack','0018'),('coast','0001'),('west','0003'),('center','0004'),('east','0005'),('north','0006'),('maze','0039'),('cliff','0070'),('ghostDeck','0077'),('bunks','0073'),('captainRoom','0072'),('cellar','0074'),('brig','0071'),('hull','0075'),('navigatorView','0086'),('hall','0065'),('plaza','0012'),('sanctuary','0069'),('village','0025'),('hut','0027'),('summit','0011'),('terrace','0016'),('river','0015'),('pond','0040'),('fort','0080')]:
        emit('namespace '+ns+' {')
        room(key,range(9,18) if ns=='jungle' else ())
        if ns=='altar':bitmap('img967','objects/0045-0967.png')
        for obj in {'coast':[18,19,20,21,22,23,293,296],'west':[45],'east':[43],'north':[79],'pond':[297],'fort':[842,843,846,848],'crack':[253,254,255],'grove':[281],'beach':[271,273,278],'jungle':[33],'deck':[261,263],'cabin':[81,82,83,84,85,86,87,88,89],'galley':[177,178,179,180,181,182,183],'hold':[95,96,99,100,101,102,103,104]}.get(ns,[]):
            bitmap('img'+str(obj),f'objects/{key}-{obj:04}.png')
        layouts=read('game/rooms/laberinto.json')
        if ns=='maze':
            emit('struct Layer{int id;Point origin;bool walkToCursor;}; struct Piece{int group;bool east;std::vector<Layer> layers;std::vector<int> areas;};')
            emit('inline const std::vector<Piece> pieces={')
            sides=[]
            for number,variant in enumerate(layouts,1):
                east=variant.get('east',11<=number<=18 if number<=18 else None)
                group=variant['group']
                if type(east) is not bool or type(group) is not int or group not in range(3):
                    raise ValueError(f'Pieza {number} del laberinto con lado o grupo inválido')
                sides.append((group,east))
                emit(seq([group,int(east),seq(seq([obj,seq([x,y]),int(obj in variant.get('walkToCursor',[]))]) for obj,x,y in variant['layers']),seq(variant['areas'])])+',')
            if any(sides.count((g,e))<2 for g in range(3) for e in (False,True)):
                raise ValueError('Cada grupo del laberinto necesita dos piezas por lado como mínimo')
            emit('};')
        layers={'portraitEnd':list(range(283,290)),'church':[*range(821,837),973,974],'maze':sorted({layer[0] for variant in layouts for layer in variant['layers']}),'cliff':[746,747,748,*range(908,920)],'ghostDeck':[801,802,803,*range(805,818)],'bunks':[762],'cellar':[772,773,774],'brig':[749,750,751,752,753],'hull':[777,778,779,780,781,784,*range(785,791)],'navigatorView':list(range(873,884)),'plaza':list(range(145,157)),'sanctuary':[738],'village':[303,304,305,306,307,309,964,965],'hut':[294,314,316,317,321],'summit':[*range(123,127),*range(128,138),952],'terrace':[291],'river':[163,187,188,189,193,295,*range(195,246)],'pond':[*range(567,575),*range(576,583),584],'center':[59],'east':[68,69]}.get(ns,[])
        if layers:
            coords={o['id']:(o['x'],o['y']) for o in read(f'game/rooms/{key}.json')['objects']}
            for obj in layers:
                bitmap('img'+str(obj),f'objects/{key}-{obj:04}.png')
            emit('inline const std::map<int,std::pair<Bitmap,Point>> layers={')
            for obj in layers:
                x,y=coords[obj]
                emit('{%d,{img%d,{%d,%d}}},'%(obj,obj,x,y))
            emit('};')
        emit('}')
    for name,num in [('sinkingShip',108),('fortCannon',57),('sunFocus',63),('damExplosion',29),('damDebris',12),('damWave',7),('riverWave',8),('islandFlight',83),('spyglassActor',100),('weddingGuest',104),('pierGhost',105),('fallen',102),('tumbling',90),('chasing',91),('descending',93),('debrisAir',94),('angry',95),('trapped',99),('flying',103),('spark',113),('fizz',115),('burst',116),('splashStan',112),('impact',117),('shards',118),('machine',125),('reveal',109),('governor',77),('groom',32),('bride',11),('ship',49),('effect',98),('hammock',69),('sun',70),('resting',71),('banner',65),('carrying',67),('cloud',84),('asleep',110),('castaway',75),('buried',72),('monkey',6),('hiker',3),('smallMonkey',73),('climbing',74),('climber',79),('rowboat',4),('stairs',35),('gull',17),('villagers',9),('sculpture',58),('reader',68),('earKey',78),('navigator',92),('specter',51),('fiddler',53),('sailor',54),('sleeper',50),('villageMonkey',34),('bottleHero',101),('floatingKey',56),('rat',52),('pigs',55)]:
        costume(name,f'{num:04}')
    costume('vulture','0005')
    costume('cannonPassenger','0080')
    costume('cannonFuse','0081')
    costume('cannonSmoke','0082')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    content=read('game/dialogues/zarpar.json')
    chapter=read('game/dialogues/camarote.json')
    soup=read('game/dialogues/sopa.json')
    if soup.keys() & (chapter.keys() | content.keys()):raise ValueError('Claves de sopa repetidas')
    chapter.update(soup)
    beach=read('game/dialogues/playa.json')
    if chapter.keys() & beach.keys():raise ValueError('Claves de playa repetidas')
    if len(beach['beachVisit0'])!=5:raise ValueError('Se esperan cinco llamadas del mono')
    if len(beach['mazeReactions'])!=26:raise ValueError('Se esperan 26 respuestas del laberinto')
    chapter.update(beach)
    chapter.update(read('game/dialogues/herman.json'))
    chapter.update(read('game/dialogues/boda.json'))
    chapter.update(read('game/dialogues/desenlace.json'))
    if content.keys() & chapter.keys():raise ValueError('Claves de diálogo repetidas')
    for label,pages in (content|chapter).items():
        if not pages or not all(pages):raise ValueError(label)
        emit('{'+json.dumps(label)+','+seq('U'+json.dumps(p.replace('{continuar}',''),ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    emit_graph(read('game/dialogues/favor.json'),beach,emit)
    emit('namespace departure { struct Credit {int y,color; const char32_t* label;}; struct Card {int ticks;std::vector<Credit> lines;}; inline const std::vector<Card> cards={')
    for card in read('game/creditos.json'):
        emit(seq([card['ticks'],seq(seq([y,color,'U'+json.dumps(text,ensure_ascii=False)]) for y,color,text in card['lines'])])+',')
    emit('};}')
    emit('namespace pier {')
    room('0083')
    bitmap('stain','objects/0083-0966.png')
    costume('bound','0060')
    costume('emerging','0066')
    costume('ghostShip','0097')
    costume('reader','0068')
    emit('namespace sea {')
    room('0042',(0,))
    costume('fish','0061')
    costume('shoal','0062')
    costume('algae','0064')
    for i in range(587,592):bitmap('wave'+str(i),f'objects/0042-{i:04}.png')
    costume('diver','0038')
    costume('rope','0039')
    for i in [586,950]:bitmap('cover'+str(i),f'objects/0042-{i:04}.png')
    emit('}')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for key,pages in read('game/dialogues/muelle.json').items():
        if not pages or not all(pages):raise ValueError(key)
        emit('{'+json.dumps(key)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    emit('namespace governor {')
    room('0023')
    for i in [943,954,955,956]:bitmap('img'+str(i),f'objects/0023-{i:04}.png')
    costume('elaine','0077')
    bitmap('upperDoor','objects/0053-0888.png')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for key,pages in read('game/dialogues/gobernadora.json').items():
        if not pages or not all(pages):raise ValueError(key)
        emit('{'+json.dumps(key)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    emit('namespace grog {')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for key,pages in read('game/dialogues/grog.json').items():
        if not pages or not all(pages):raise ValueError(key)
        emit('{'+json.dumps(key)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    emit('namespace jail {')
    room('0031')
    costume('otis','0013')
    costume('cellmate','0042')
    costume('pourCostume','0047')
    for i in [414,415,*range(419,433)]:bitmap('img'+str(i),f'objects/0031-{i:04}.png')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for key,pages in read('game/dialogues/carcel.json').items():
        if not pages or not all(pages):raise ValueError(key)
        emit('{'+json.dumps(key)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    emit('inline const std::map<int,Verb> objectHints={')
    for item,verb in read('game/objects/sugerencias.json').items():
        if verb not in ('Open','Close','Push','Pull','Walk','Take','Talk','Give','Use','Look','TurnOn','TurnOff'):
            raise ValueError(f'Verbo desconocido en sugerencias.json {item}')
        emit('{'+str(int(item))+',Verb::'+verb+'},')
    emit('};')
    targets=read('game/objects/destinos.json')
    for key,label in [('Talk','talkTargets'),('Give','giftTargets')]:
        emit('inline const std::set<int> '+label+'='+seq(int(i) for i in targets[key])+';')
    # SC 8 y SC 22. Conservar en el juego solo el texto de cada enlace.
    links={129:'en',130:'con',131:'en',132:'a'}
    emit('inline const std::map<int,std::u32string> useLinks={')
    for item,value in read('game/objects/preposiciones.json').items():
        emit('{'+str(int(item))+',U'+json.dumps(links[value])+'},')
    emit('};')
    emit('namespace replies { inline const std::map<std::string,std::vector<std::u32string>> lines={')
    replies=read('game/dialogues/respuestas.json')
    required={
        'parrot','open','lockedDoor','move','look','take','reach','other','dark','coinsOne','coinsMany','streetSquawk',
        'kitchenBird','kitchenBoil','kitchenMeatStew','kitchenFishStew','kitchenGrab',
        'kitchenOn','kitchenOff','kitchenLeaf','kitchenMix','kitchenReject','kitchenBoard',
        'kitchenMeat','kitchenPan','kitchenFish','lookoutSleep','streetSign','streetStare',
        'barMancomb','barVendor','barEstevan','barCozy','barUse','barSleep','barTalk','barListen','barBusy'
    }
    if missing:=required-replies.keys():
        raise ValueError(f'Faltan respuestas de acciones en respuestas.json {sorted(missing)}')
    for key,pages in replies.items():
        marker={'coinsOne':'','coinsMany':'{saldo}','streetSquawk':'{graznido}'}.get(key)
        if marker is not None and (not isinstance(pages,list) or len(pages)!=1 or not isinstance(pages[0],str)
                                   or (marker and pages[0].count(marker)!=1)):
            raise ValueError(f'respuestas.json {key} requiere una página con {marker}')
        if not isinstance(pages,list) or not pages or not all(isinstance(p,str) and p for p in pages):
            raise ValueError(f'respuestas.json {key}')
        emit('{'+json.dumps(key)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    emit('namespace alley {')
    room('0032')
    emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
    for label,pages in read('game/dialogues/callejon.json').items():
        if not pages or not all(pages):raise ValueError(label)
        emit('{'+json.dumps(label)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
    emit('};}')
    for name,key,items in [('high','0034',[446,447]),('store','0030',[401,402,403,404,405,406,407,410,412,932]),('dig','0064',[728,730])]:
        emit('namespace '+name+' {')
        if name!='dig':room(key,(2,3,7) if name=='store' else ())
        for i in items:bitmap('img'+str(i),f'objects/{key}-{i:04}.png')
        if name!='high':
            costume('keeper' if name=='store' else 'digger','0028' if name=='store' else '0043')
            book='tienda' if name=='store' else 'tesoro'
            lines=read('game/dialogues/'+book+'.json')
            emit('enum class Cue '+seq(lines)+';')
            emit('inline const std::map<Cue,std::vector<std::u32string>> lines={')
            for label,pages in lines.items():
                if not pages or not all(pages):raise ValueError(label)
                emit('{Cue::'+label+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
            emit('};')
        emit('}')
    room('0038')
    emit('namespace dock {')
    room('0033')
    bitmap('openDoor','objects/0033-0437.png')
    emit('}')
    emit('namespace island {')
    room('0085',range(43,46))
    costume('traveller','0003')
    emit('}')
    for name,key,items,actors in [
        ('fortune','0029',[381,391,395,397,398,399,400],{'seer':15,'pool':30,'glow':76}),
        ('hook','0037',[*range(477,488),490,491,492,493],{'owner':2,'cage':119,'steel':120}),
        ('shipyard','0059',[675,682,*range(684,713),907,926,927],{'seller':21}),
        ('reaction','0050',range(607,613),{})]:
        emit('namespace '+name+' {')
        room(key)
        for i in items:bitmap('img'+str(i),f'objects/{key}-{i:04}.png')
        emit('inline const std::map<int,Bitmap> tiles='+seq(seq([i,'img'+str(i)]) for i in items)+';')
        for label,number in actors.items():costume(label,f'{number:04}')
        if actors:
            book={'fortune':'vudu','hook':'meathook','shipyard':'stan'}[name]
            emit('inline const std::map<std::string,std::vector<std::u32string>> lines={')
            content=read(f'game/dialogues/{book}.json')
            if name=='shipyard':content.update(read('game/dialogues/astillero.json'))
            for label,pages in content.items():
                if not pages or not all(pages):raise ValueError(label)
                emit('{'+json.dumps(label)+','+seq('U'+json.dumps(p,ensure_ascii=False) for p in pages)+'},')
            emit('};')
        emit('}')
    emit('namespace shore {')
    room('0048',range(6,16))
    costume('ladder','0035')
    costume('pulley','0036')
    bitmap('door','objects/0048-0596.png')
    emit('inline const WalkMap farMap=[](){auto m=walkmap;for(int i=0;i<6;++i)m.areas[i].flags|=128;for(int i:{7,8})m.areas[i].flags=0;return m;}();')
    emit('inline const Room farSide{background,foreground,palette,farMap,scene.scaling,scene.objects};')
    emit('}')
    emit('namespace clearing {')
    room('0052')
    for i in range(624,630):bitmap(f'flag{i}',f'objects/0052-{i:04}.png')
    emit('}')
    bitmap('chapter','backgrounds/0096.png')
    emit('inline constexpr Color chapterPalette[]='+seq('0xff'+c for c in read('assets/palettes/0096.json'))+';')
    emit('namespace tavern {')
    for key,name in [('0079','mancomb'),('0081','estevan'),('0082','vendor')]:
        emit('namespace '+name+' {')
        room(key)
        ids=[o['id'] for o in read(f'game/rooms/{key}.json')['objects']]
        for i in ids:bitmap('img'+str(i),f'objects/{key}-{i:04}.png')
        emit('inline const std::map<int,Bitmap> tiles='+seq(seq([i,'img'+str(i)]) for i in ids)+';')
        emit('}')
    lines=read('game/dialogues/taberna.json')
    emit('enum class Line '+seq(lines)+';')
    emit('inline const std::map<Line,std::vector<std::u32string>> script={')
    for name,pages in lines.items():
        if not pages or not all(pages):raise ValueError(name)
        emit('{Line::'+name+','+seq('U'+json.dumps(t,ensure_ascii=False) for t in pages)+'},')
    emit('};}')
    phrases=read('game/dialogues/vigia.json')
    emit('enum class Topic '+seq(phrases)+';')
    emit('inline const std::map<Topic,std::vector<std::u32string>> phrases{')
    for key,pages in phrases.items():
        emit('{Topic::'+key+','+seq('U'+json.dumps(t,ensure_ascii=False) for t in pages)+'},')
    emit('};')
    for name,key in [('guybrush','0001'),('watchman','0033'),('bonfire','0048')]:
        costume(name,key)
    bitmap('letters','fonts/1.png')
    emit('inline const Font font{letters,{')
    glyphs=read('assets/fonts/1.json')['glyphs']
    # La fuente DOS no contiene la mayúscula acentuada del título «Ídolo».
    glyphs.setdefault('Í',glyphs['í'])
    glyphs.setdefault('™',glyphs[chr(15)])
    glyphs.setdefault('…',glyphs['^'])
    for char,metrics in glyphs.items():
        emit(seq([ord(char),cell(metrics)])+',')
    emit('}};')
    emit('inline const std::vector<std::vector<std::u32string>> opening={')
    for speech in read('game/dialogues/mirador.json'):
        emit(seq('U'+json.dumps(text,ensure_ascii=False) for text in speech)+',')
    emit('};')
    emit('namespace workshop {')
    entries=[]
    actors=[]
    costumes={}
    indices={}
    links={}
    rules={}
    for path in sorted((base/'game/rooms').glob('[1-9][0-9][0-9][0-9].json')):
        data=json.loads(path.read_bytes())
        if 'background' not in data:continue
        indices[path.stem]=len(entries)
        actors.append(workshop_actors(path.name,data,costumes))
        objects={obj['id'] for obj in data['objects']}
        for obj in data['objects']:
            if 'rule' not in obj:continue
            number=obj['id']
            if type(number)!=int or number<=0 or (len(entries),number) in rules:
                raise ValueError(f'{path.name}: regla sin objeto válido')
            rule=obj['rule']
            try:validate_rule(rule)
            except ValueError as e:raise ValueError(f'{path.name}, objeto {number}: {e}') from e
            rules[len(entries),number]=rule
        for link in data.get('transitions',[]):
            obj=link['object']
            key=(len(entries),obj)
            if type(obj)!=int or not obj or obj not in objects or key in links:
                raise ValueError(f'{path.name}: salida inválida {obj}')
            links[key]=link['destination']
        label='room'+path.stem
        emit('namespace '+label+' {')
        room(path.stem)
        emit('}')
        entries.append(seq(['U'+json.dumps(path.stem+' '+data['name'],ensure_ascii=False),'&'+label+'::scene']))
    emit('struct Condition{std::string required; bool expected;};')
    emit('struct Rule{std::string required; bool expected; std::string change; bool value; '
         'std::u32string blocked,success; bool any=false; std::vector<Condition> extra{};};')
    emit('inline const std::map<std::pair<int,int>,Rule> rules={')
    for key,rule in rules.items():
        emit(seq([seq(key),workshop_rule(rule)])+',')
    emit('};')
    emit('inline const std::map<std::pair<int,int>,int> exits={')
    for key,destination in links.items():
        if destination not in indices or indices[destination]==key[0]:
            raise ValueError(f'Sala de destino inválida: {destination}')
        emit(seq([seq(key),indices[destination]])+',')
    emit('};')
    emit('inline const std::vector<std::pair<std::u32string,const Room*>> rooms='+seq(entries)+';')
    emit('struct Exchange {std::u32string question,answer;Rule rule{};std::string topic="inicio",nextTopic,give;};')
    emit('struct Conversation {std::u32string name,greeting;std::vector<Exchange> choices;};')
    emit('struct Placement {const Costume* costume;int action;Point pos;Conversation dialogue;int depth=0;};')
    emit('inline const std::vector<std::vector<Placement>> actors='+seq(actors)+';')
    emit('}\n}')
if __name__=='__main__':
    body=io.StringIO()
    def emit(s): print(s,file=body)
    export()
    with Path(sys.argv[1]).open('w',encoding='utf8') as out:
        pack_pixels(out)
        out.write(body.getvalue())
