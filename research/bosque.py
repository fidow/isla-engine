"""Importa la geometría y los caminos del bosque. Sólo para investigación."""
from pathlib import Path
import json,re,sys

root=Path(__file__).resolve().parents[1]
folder=next((root/'src/salas').rglob('LF_0058/RO'))
def sections(name):
    parts=re.split(r'unless \(VAR_ROOM == (\d+)\) goto \w+;', (folder/(name+'.sc')).read_text('latin1'))
    for i in range(1,len(parts),2):
        yield int(parts[i]),parts[i+1]

rooms={}
for room,code in sections('EN'):
    tiles=[dict(object=int(obj),x=8*int(x),y=8*int(y))
           for obj,x,y in re.findall(r'drawObject\((\d+),(\d+),(\d+)\)',code)]
    areas=list(map(int,re.findall(r'setBoxFlags\((\d+),0\)',code)))
    assert areas and all(0<=a<=30 for a in areas)
    rooms[room]=dict(layers=tiles,areas=areas,paths={})
assert set(rooms)==set(range(201,221))
directions={666:'fondo',668:'derecha',669:'izquierda'}
for obj,name in directions.items():
    for room,code in sections(f'OC_{obj:04}'):
        [(entry,dest,x,y)]=re.findall(r'loadRoomWithEgo\((\d+),(\d+),(-?\d+),(-?\d+)\)',code)
        rooms[room]['paths'][name]=dict(room=int(dest),entry=int(entry),walk=[int(x),int(y)])
outside=set()
for room,scene in rooms.items():
    for name,p in scene['paths'].items():
        dest,entry=p['room'],p['entry']
        if dest not in rooms:
            outside.add((room,dest,entry))
            continue
        back=rooms[dest]['paths'][directions[entry]]
        assert (back['room'],directions[back['entry']])==(room,name)
assert outside=={(201,64,727),(209,61,719),(218,85,866)}
route=[218]
for step in 'fondo izquierda derecha izquierda derecha fondo derecha izquierda fondo'.split():
    route.append(rooms[route[-1]]['paths'][step]['room'])
assert route[-1]==64
print(len(rooms),'salas,',sum(len(r['paths']) for r in rooms.values()),'salidas. Pergamino',route)
out=root/'game/rooms/bosque.json'
data=json.dumps(rooms,ensure_ascii=False,indent=2)+'\n'
if '--check' in sys.argv:
    assert out.read_text('utf8')==data
    entry=(folder/'EN.sc').read_text('utf8')
    assert re.findall(r'startScript\(201,\[(\d+)\],F,R\)',entry)==['3','4']
    flight=(folder/'LS_0201.sc').read_text('utf8')
    assert re.findall(r'getRandomNr\((\d+)\)',flight)==['160','100','3','160','60']
    assert 'Local[5] > 10' in flight
    flash=(folder/'LS_0202.sc').read_text('utf8')
    assert 'VAR_RESULT > 40' in flash and 'getRandomNr(60)' in flash
    assert flash.count('breakHere();')==13
    assert re.findall(r'Palette\(4,(\d+)\),Palette\(12,(\d+)\)',flash)==[('14','15'),('0','14')]*2
    costume=json.loads((root/'assets/animations/0114.json').read_bytes())
    assert costume['actions']['14']['0']['frames']==[0]
    print('OK dos luces, desplazamientos, pausas, colores y traje 114')
else:
    out.write_text(data,'utf8')
