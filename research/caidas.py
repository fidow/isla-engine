"""Comprueba los reintentos del final en los guiones, objetos, trajes y atlas aportados."""
import csv
import json
from pathlib import Path
import re
from PIL import Image
from vestuario import extract

base=Path(__file__).resolve().parent
root=base.parent
with (base/'cobertura.csv').open(encoding='utf8') as file:
    paths={(int(row['sala_de_archivo']),row['bloque']):root/row['origen'] for row in csv.DictReader(file)}

def ordered(script,*tokens):
    pos=0
    for token in tokens:
        at=script.find(token,pos)
        assert at!=-1,token
        pos=at+len(token)
    return script

def check(number,*tokens):
    return ordered(paths[78,f'SC_{number:04d}'].read_text('latin1'),*tokens)

def cycles(text,first,last,count):
    assert text[text.index(first+':'):text.index(last+':')].count('breakHere()')==count,(first,last)

def objects(room):
    scene=json.loads((root/f'game/rooms/{room:04d}.json').read_bytes())
    return {o['id']:o for o in scene['objects']}

# La primera salida al mapa tiene cinco vuelos. Los restos solo acompañan al primero.
ordered(paths[45,'LS_0200'].read_text('latin1'),'1582: endOverride()','1598: startScript(130,[])')
opening=check(130,'loadRoom(85)','Resource.loadScript(131)','Resource.loadScript(144)',
    'Resource.loadCostume(90)','Resource.loadCostume(91)','Resource.loadCostume(94)',
    'setOwnerOf(783,0)','beginOverride()','goto 00E9','0025: startScript(144,[])',
    '0028: startScript(131,[VAR_EGO,872,0,179,19])','isScriptRunning(131)','goto 003A',
    'isScriptRunning(144)','goto 0044','delay(30)',
    '0052: startScript(131,[9,872,0,179,19])','isScriptRunning(131)','goto 0064','delay(60)',
    'Color(10),Center(),Pos(179,16),Text("POW")',
    '0081: startScript(131,[VAR_EGO,179,19,260,73])','isScriptRunning(131)','goto 0093',
    '009D: startScript(131,[9,179,19,260,73])','isScriptRunning(131)','goto 00AF','delay(60)',
    'Color(14),Center(),Pos(260,70),Text("BIFF")',
    '00CD: startScript(131,[VAR_EGO,260,73,870,0])','isScriptRunning(131)','goto 00DF',
    '00E9: endOverride()','stopScript(131)','loadRoom(59)')
assert opening.count('startScript(131,')==5 and opening.count('startScript(144,')==1

# Entrada inicial, pérdida del turno y salida con la cerveza.
check(130,'Resource.loadCostume(93)','Resource.loadCostume(102)','Resource.loadScript(133)',
      'Resource.loadScript(132)','setCameraAt(280)','drawObject(907,255,255)','setClass(907,[24])',
      'startScript(133,[225,105])','isScriptRunning(133)',*(f'setClass({n},[24])' for n in (924,935,936,939)),
      'putActor(9,225,104)','walkActorTo(9,243,104)','VAR_VERB_SCRIPT = 126')
check(126,'VAR_VERB_SCRIPT = 4','putActor(VAR_EGO,297,106)','animateCostume(VAR_EGO,248)',
      'startScript(123,[])','startScript(122,[])')
check(122,'getActorMoving(VAR_EGO)','animateCostume(VAR_EGO,255)','doSentence(STOP)','startScript(124,[])')
timer=check(123,'Costume(95)','animateCostume(9,6)','breakHere()','breakHere()',
      'animateCostume(9,7)','delay(180)','animateCostume(9,8)','delay(180)',
      'animateCostume(9,9)','delay(180)','startScript(124,[])')
assert 'WaitForMessage' not in timer and timer.count('breakHere()')==2
assert re.findall(r'delay\((\d+)\)',timer)==['180']*3
# 07155–07163 espera hasta que el contador sea negativo. Cada ciclo normal
# ocupa tres pasos. tiempos_final.py mide los cuatro instantes en el ejecutable.
assert [3*(2+n*(180//6+1)) for n in range(4)]==[6,99,192,285]
for room,target in [(59,907),(59,924),(32,935),(43,939),(83,936)]:
    look=paths[room,f'OC_{target:04d}'].read_text('latin1')
    assert 'printEgo(' in look and 'stopScript(123)' not in look
hit=check(124,'stopScript(122)','stopScript(123)','doSentence(STOP)','animateCostume(9,10)',
          'animateCostume(VAR_EGO,249)','Costume(103)','animateCostume(VAR_EGO,6)',
          'Local[0] += 20','Local[2] += 15','Elevation(Local[2])','Local[3] > 10',
          'putActorInRoom(VAR_EGO,0)','animateCostume(9,11)','startScript(125,[])',
          'isScriptRunning(125)','startScript(123,[])','startScript(122,[])')
cycles(hit,'001C','0024',5)
cycles(hit,'0033','003C',5)
cycles(hit,'007A','007F',2)
check(129,'stopScript(122)','stopScript(123)','stopScript(124)','startScript(134,[])',
      'isScriptRunning(134)','startScript(148,[])')
ordered(paths[59,'OC_0907'].read_text('latin1'),'pickupObject(907)','setState(907,0)')
ordered(paths[83,'EN'].read_text('latin1'),'Var[276] == 6','Local[0] == 907','goto 0077','setOwnerOf(Local[0],0)')

# Las salas 32 y 83 comparten el punto 872. SC 125 compara salas para la llegada de 9.
retry=check(125,'Local[2] = VAR_ROOM','VAR_ROOM == 43','Local[0] = 871','VAR_ROOM == 59',
    'Local[0] = 870','Local[0] = 872','unless (VAR_FIXEDDISK) goto 0061','getRandomNr(2)',
    'Var[100] == 0','Local[1] = 871','Var[100] == 1','Local[1] = 870','Var[100] == 2','Local[1] = 872',
    '0061: Local[1] = 870','unless (Local[0] != 870) goto 007E','getObjectOwner(907)',
    'unless (VAR_RESULT != VAR_EGO) goto 007E','0079: Local[1] = 870',
    'Local[1] == 871','Local[3] = 43','Local[1] == 870','Local[3] = 59','Local[1] == 872',
    'getRandomNr(1)','unless (VAR_RESULT) goto 00B4','Local[3] = 32','00B4: Local[3] = 83',
    'loadRoom(85)','Resource.loadCostume(90)','startScript(131,[VAR_EGO,Local[0],0,Local[1],0])',
    'isScriptRunning(131)','loadRoom(Local[3])','Local[3] == 59','setCameraAt(280)','delay(60)',
    'animateCostume(9,249)','Costume(1)','animateCostume(VAR_EGO,3)','animateCostume(VAR_EGO,248)',
    'actorFollowCamera(VAR_EGO)','WaitForCamera()')
island=objects(85)
assert [island[n]['approach'] for n in (870,871,872)]==[[206,147],[274,107],[70,126]]
check(144,'Init(),Costume(94),Scale(5)','setClass(11,[150,148])','animateCostume(11,250)',
      'putActorInRoom(11,85)','putActorAtObject(11,872)','animateCostume(11,6)',
      'getActorX(11)','getActorY(11)','Local[2] = 5','0033: Local[0] += 6',
      'Local[1] -= 3','Local[2] += 7','unless (Local[2] <= 255) goto 0052',
      'ActorOps(11,[Scale(Local[2])])','goto 005C','0052: Local[0] += 4','Local[1] -= 2',
      '005C: putActor(11,Local[0],Local[1])','breakHere()','unless (Local[0] > 320) goto 0033',
      'putActorInRoom(11,0)')
x,y=island[872]['approach']
scale=counter=5
debris=[]
while x<=320:
    x+=6
    y-=3
    counter+=7
    if counter<=255:
        scale=counter
    else:
        x+=4
        y-=2
    debris.append((x,y,scale))
assert len(debris)==40 and debris[0]==(76,123,12)
assert debris[-6:]==[(280,21,250),(290,16,250),(300,11,250),(310,6,250),(320,1,250),(330,-4,250)]
check(131,'Local[2] == 0','getActorY(Local[1])','getActorX(Local[1])',
      'Local[4] == 0','getActorY(Local[3])','getActorX(Local[3])',
      'Local[5] = 5','Costume(90)','getRandomNr(2)','WalkAnimNr(6),StandAnimNr(6)',
      'WalkAnimNr(7),StandAnimNr(7)','Costume(91),WalkAnimNr(6),StandAnimNr(6)',
      'WalkSpeed(8,8),Scale(Local[5])','setClass(Local[0],[150,148])','putActorInRoom(Local[0],85)',
      'putActor(Local[0],Local[1],Local[2])','animateCostume(Local[0],250)',
      'ActorOps(12,[Init(),Costume(0)])','putActor(12,Local[3],Local[4])',
      'getDist(Local[0],12)> / 2','unless (Local[6]) goto 0137',
      'walkActorTo(Local[0],Local[3],Local[4])','animateCostume(Local[0],250)',
      'Local[0] == 9','Local[4] < Local[2]','animateCostume(Local[0],251)',
      'Local[3] < Local[1]','animateCostume(Local[0],248)',
      '00D5: Local[5] += 10','unless (Local[5] <= 255) goto 00E8','Scale(Local[5])',
      '00E8: breakHere()','unless (VAR_RESULT < Local[6]) goto 00D5',
      '00F7: Local[5] -= 10','unless (Local[5] >= 5) goto 010A','Scale(Local[5])',
      '010A: breakHere()','unless (VAR_RESULT <= 5) goto 00F7','Local[5] > 5',
      '0120: Local[5] -= 5','Scale(Local[5])','breakHere()','unless (Local[5] <= 5) goto 0120',
      '0137: VAR_RESULT = getRandomNr(2)',
      'animateCostume(VAR_EGO,6)','animateCostume(VAR_EGO,7)','Local[5] += 10','Local[5] >= 250',
      'Local[5] -= 10','Local[5] <= 5','putActorInRoom(Local[0],0)','putActorInRoom(12,0)')

branches=re.split(r'unless \(Local\[3\] == (\d+)\) goto \w+;',retry[retry.index('00EF:'):])
assert list(map(int,branches[1::2]))==[59,32,43,83]
destinations={59:((297,106),(230,105),924,(208,56,32,48)),
              32:((190,134),(136,134),935,(104,88,40,48)),
              43:((186,133),(124,133),939,(88,88,40,48)),
              83:((185,121),(140,121),936,(104,72,40,48))}
texts=json.loads((base/'textos.json').read_bytes())
dialogue=json.loads((root/'game/dialogues/desenlace.json').read_bytes())
assert dialogue['yard0072']==['POW'] and dialogue['yard00BD']==['BIFF']
keys={924:'rival0033',935:'laneRival',939:'gymRival',936:'dockRival'}
ending=check(134,'VAR_ROOM == 43','Local[0] = 274','Local[1] = 107','VAR_ROOM == 59',
             'Local[0] = 206','Local[1] = 147','Local[0] = 70','Local[1] = 126','loadRoom(85)')
meeting=check(148,'walkActorToActor(10,VAR_EGO,30)','WaitForActor(10)','loadRoom(89)')
elaine={59:(511,108),32:(370,136),43:(331,96),83:(345,121)}
for name,branch in zip(branches[1::2],branches[2::2],strict=True):
    room=int(name)
    (x,y),(a,b),target,rect=destinations[room]
    ordered(branch,f'startScript(132,[{x},{y}])','isScriptRunning(132)','unless (!VAR_RESULT)',
            'unless (Local[3] != Local[2])',f'startScript(133,[{a},{b}])','isScriptRunning(133)','unless (!VAR_RESULT)')
    obj=objects(room)[target]
    assert obj['approach']==[x,y] and obj['verbs']==[8,9]
    assert tuple(obj[k] for k in ('x','y','width','height'))==rect
    source=paths[room,f'OC_{target:04d}'].read_text('latin1')
    ordered(source,'08 22 00 09 33 00','Local[0] == 907','startScript(129,[])','startScript(3,[])','0033: printEgo')
    answer=re.search(r'printEgo\(\[Text\("([^"]+)"',source)[1]
    assert texts[f'{room:03d}:OC#{target:04d}']==[[answer]] and dialogue[keys[target]]==[answer]
    ex,ey=elaine[room]
    ordered(meeting,f'VAR_ROOM == {room}',f'putActorInRoom(10,{room})',f'putActor(10,{ex},{ey})')

fall=check(132,'Init(),Costume(102)','animateCostume(VAR_EGO,250)','putActorInRoom(VAR_EGO,VAR_ROOM)',
           'putActor(VAR_EGO,Local[0],Local[1])','Local[3] = 10','Local[3] * 20','Elevation(Local[2])',
           'breakHere()','Local[3]--','unless (Local[3] < 0) goto 001C','animateCostume(VAR_EGO,6)',
           'delay(60)','animateCostume(VAR_EGO,7)','delay(30)','animateCostume(VAR_EGO,8)')
cycles(fall,'0041','004C',7)
cycles(fall,'0050','0060',12)
pursuit=check(133,'Scale(255),Elevation(0),Costume(93)','putActorInRoom(9,VAR_ROOM)',
              'putActor(9,Local[0],Local[1])','animateCostume(9,250)','animateCostume(9,6)',
              'Costume(32)','animateCostume(9,249)')
cycles(pursuit,'0017','002E',20)

def costume_tracks(number,room,tracks):
    palette,cells,actions,mirror=extract(paths[room,'EN'].parent.parent/f'CO_{number:04d}')
    costume=json.loads((root/f'assets/animations/{number:04d}.json').read_bytes())
    assert palette==costume['palette'] and mirror==costume['mirrorFlag']
    for action,(loop,frames) in tracks.items():
        assert actions[action][0]==dict(loop=loop,frames=frames),(number,action)
        assert {str(k):v for k,v in actions[action].items()}==costume['actions'][str(action)],(number,action)
    with Image.open(root/f'assets/sprites/{number:04d}.png') as sheet:
        for index,image,offsets in cells.values():
            frame=costume['frames'][index]
            assert all(frame[key]==value for key,value in offsets.items())
            x,y=frame['u'],frame['v']
            assert image.size==(frame['w'],frame['h'])
            assert image.tobytes()==sheet.crop((x,y,x+image.width,y+image.height)).tobytes()
    return actions

costume_tracks(90,85,{26:(True,list(range(10))),30:(True,[7,*range(10,17)])})
costume_tracks(91,85,{26:(True,[0,2,3]),27:(True,[1,4,5])})
costume_tracks(94,85,{26:(True,list(range(14)))})
clock=costume_tracks(95,45,{25:(False,[13,14]),29:(True,[15,16,17,18]),
                            33:(True,[19,20,21,22]),37:(True,[15,16,17,18])})
assert clock[37][3]==dict(loop=True,frames=[23,24])
costume_tracks(102,59,{6:(True,[0]),26:(False,[0,1,2,3]),30:(False,[3,3,3,4,4,5,6]),
                       34:(False,[6,6,6,7,7,6,8,9,9,9,10,11])})
arrival=costume_tracks(93,59,{26:(False,['counter',0,1,2,3,4,5,4]+[5]*12)})
assert arrival[26][1]==dict(loop=False,frames=['counter']*13+[6,7,8,9,9,9,10])
print('Cinco vuelos, 40 ciclos de restos, 285 pasos de reacción, cuatro destinos y seis trajes verificados')
