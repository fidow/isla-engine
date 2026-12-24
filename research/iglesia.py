"""Contrasta en la copia aportada la entrada en la iglesia, la carrera y el paso al altar."""
import json
from pathlib import Path
import re
from PIL import Image
from vestuario import extract

root=Path(__file__).resolve().parents[1]
disk=root/'src/salas/DISK_0003/LE'

def read(room,name,*steps):
    script=(disk/f'LF_{room:04d}/RO/{name}.sc').read_text('latin1')
    pos=0
    for step in steps:
        at=script.find(step,pos)
        assert at!=-1,(room,name,step)
        pos=at+len(step)
    return script

def asset(path):
    return json.loads((root/path).read_bytes())

read(34,'OC_0447','unless (getState(447) == 1)','loadRoomWithEgo(819,78,145,142)')
read(34,'EX','WalkSpeed(8,2)')
read(78,'EN','startScript(200,[],F)','startSound(Var[78])','getObjectOwner(783)',
     'unless (VAR_RESULT == VAR_EGO)','setState(973,1)','setState(974,1)','startScript(201,[])')
ceremony=read(78,'LS_0201','ActorOps(9,[Init(),Costume(32),TalkColor(11)])','putActorInRoom(9,78)',
     'putActor(9,172,101)','animateCostume(9,251)','ActorOps(2,[Init(),Costume(11)])',
     'putActorInRoom(2,78)','putActor(2,147,101)','animateCostume(2,250)',
     'walkActorTo(VAR_EGO,145,142)','WaitForActor(VAR_EGO)','animateCostume(VAR_EGO,247)',
     'beginOverride()','goto 00DE','004A: print','WaitForMessage()','00DE: print',
     'unless (VAR_FIXEDDISK) goto 00EB','startScript(203,[])','00EB: endCutscene()',
     'startScript(32,[])','Var[193] = 0','startScript(202,[])','unless (Var[193]) goto 0229',
     'stopScript(202)','0231: print','WaitForMessage()','animateCostume(9,246)',
     'walkActorTo(VAR_EGO,145,110)','setClass(VAR_EGO,[150,148])','putActorInRoom(VAR_EGO,45)',
     'putActor(VAR_EGO,140,160)','actorFollowCamera(VAR_EGO)')
pause=ceremony[ceremony.index('0260:'):ceremony.index('026A:')]
assert pause.splitlines()==[f'{addr:04X}: breakHere();' for addr in range(0x260,0x26A)]
assert 'WaitForActor' not in ceremony[ceremony.index('0259:'):]
read(78,'LS_0202','delay(600)','Var[193] = 124','CursorHide()','UserputOff()')
read(78,'LS_0203','ActorOps(7,[Init(),Costume(105),WalkSpeed(16,4),WalkAnimNr(8)])',
     'putActorInRoom(7,78)','putActorAtObject(7,820)','walkActorToObject(7,819)',
     'WaitForActor(7)','putActorInRoom(7,0)')
read(78,'EX','stopSound(Var[78])')
read(45,'EN','startSound(Var[76])','putActorInRoom(9,45)','putActor(9,184,105)',
     'putActorInRoom(2,45)','putActor(2,140,105)','startScript(200,[])')
altar=read(45,'LS_0200','cutscene([])','0007: breakHere()','0008: walkActorTo(VAR_EGO,110,132)',
     '000F: walkActorTo(9,178,132)','0015: WaitForActor(9)','0018: animateCostume(9,248)',
     '001B: WaitForActor(VAR_EGO)','001F: setClass(VAR_EGO,[22,20])','0029: animateCostume(VAR_EGO,249)',
     'Var[140] = getActorX(VAR_EGO)','Var[141] = getActorY(VAR_EGO)','putActor(VAR_EGO,Var[140],Var[141])',
     '003E: print(9,','WaitForMessage()','endCutscene()','startScript(32,[])')

church=asset('game/rooms/0078.json')
for obj_id,x in [(819,-25),(820,341)]:
    obj=next(o for o in church['objects'] if o['id']==obj_id)
    header=bytes.fromhex(read(78,f'OC_{obj_id:04d}').splitlines()[0][7:])
    assert int.from_bytes(header[6:8],'little')==obj_id
    assert [int.from_bytes(header[i:i+2],'little',signed=True) for i in (13,15)]==obj['approach']==[x,143]
aisle,distant=church['areas'][:2]
assert aisle['corners']==[[-25,142],[345,142],[345,143],[-25,143]] and aisle['depth']==1
assert distant['corners']==[[145,101],[174,101],[211,142],[110,142]] and distant['depth']==0
assert aisle['scale']==distant['scale']==32768
a,low,b,high=church['scaling'][0]
assert [a+int((y-low)*(b-a)/(high-low)) for y in (101,142,143)]==[100,248,252]
close=asset('game/rooms/0045.json')
floor=close['areas'][1]
assert floor['corners']==[[84,105],[224,105],[224,141],[84,141]]
assert floor['scale']==255 and floor['depth']==0
assert 160>max(y for area in close['areas'] for x,y in area['corners'])

# La orden de marcha 8 selecciona 8*4+0 al ir a la izquierda.
palette,cells,actions,mirror=extract(root/'src/salas/DISK_0002/LE/LF_0083/CO_0105')
costume=asset('assets/animations/0105.json')
assert costume['palette']==palette and costume['mirrorFlag']==mirror
for key in (32,33):
    for layer in range(4):
        expected=[30,31,32,33] if layer==0 else ['counter']
        assert actions[key][layer]==costume['actions'][str(key)][str(layer)]==dict(loop=True,frames=expected)
with Image.open(root/'assets/sprites/0105.png') as sheet:
    for index,image,offsets in cells.values():
        if index not in (30,31,32,33):continue
        frame=costume['frames'][index]
        assert all(frame[key]==value for key,value in offsets.items())
        x,y=frame['u'],frame['v']
        assert image.size==(frame['w'],frame['h'])
        assert image.tobytes()==sheet.crop((x,y,x+image.width,y+image.height)).tobytes()
with Image.open(root/'assets/masks/0078-1.png') as mask:
    assert [x for x in range(320) if mask.getpixel((x,143))]==[*range(10,63),*range(257,310)]

source=asset('research/textos.json')
dialogue=asset('game/dialogues/boda.json')
for obj, key in ((441,'alley0030'), (442,'away002C'), (443,'wrong0064'), (445,'away002C'), (446,'wrong0064')):
    phrase=dialogue[key][0]
    read(34, f'OC_{obj:04}', f'print(VAR_EGO,[Text("{phrase}")])', 'doSentence(10,447,0)')
for script,key,prefix,verbs in [(ceremony,'078:LS#0201','church',[120,121,122,123]),
                                (altar,'045:LS#0200','altar',[124,122,123,121])]:
    addresses=re.findall(r'^([0-9A-F]+): .*Text\(',script,re.M)
    codes=re.findall(r'Var\[100\] = \(\(120 \+ (\d+)\) - 1\)',script)
    assert [119+int(n) for n in codes[:4]]==verbs
    count=7 if prefix=='church' else 5
    for offset,pages in zip(addresses[:count],source[key][:count],strict=True):
        if prefix=='church' and offset=='00DE':
            assert pages==[' ']
            continue
        assert dialogue[prefix+offset]==[p.replace('^','…') for p in pages],offset
print('Iglesia y altar, diez ciclos de marcha, posiciones de los cuatro actores y once intervenciones verificadas')
