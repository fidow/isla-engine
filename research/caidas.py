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

# Entrada inicial, pérdida del turno y salida con la cerveza.
check(130,'Resource.loadCostume(93)','Resource.loadCostume(102)','Resource.loadScript(133)',
      'Resource.loadScript(132)','setCameraAt(280)','drawObject(907,255,255)','setClass(907,[24])',
      'startScript(133,[225,105])','isScriptRunning(133)',*(f'setClass({n},[24])' for n in (924,935,936,939)),
      'putActor(9,225,104)','walkActorTo(9,243,104)','VAR_VERB_SCRIPT = 126')
check(126,'VAR_VERB_SCRIPT = 4','putActor(VAR_EGO,297,106)','animateCostume(VAR_EGO,248)',
      'startScript(123,[])','startScript(122,[])')
check(122,'getActorMoving(VAR_EGO)','animateCostume(VAR_EGO,255)','doSentence(STOP)','startScript(124,[])')
check(123,'Costume(95)','animateCostume(9,6)','breakHere()','breakHere()',
      'animateCostume(9,7)','delay(180)','animateCostume(9,8)','delay(180)',
      'animateCostume(9,9)','delay(180)','startScript(124,[])')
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
check(131,'getActorY(Local[1])','getActorX(Local[1])','getActorY(Local[3])','getActorX(Local[3])',
      'Local[5] = 5','Costume(90)','getRandomNr(2)','WalkAnimNr(6)','WalkAnimNr(7)','WalkSpeed(8,8)',
      'putActorInRoom(Local[0],85)','getDist(Local[0],12)> / 2','unless (Local[6]) goto 0137',
      'walkActorTo(Local[0],Local[3],Local[4])','Local[5] += 10','VAR_RESULT < Local[6]',
      'Local[5] -= 10','VAR_RESULT <= 5','Local[5] -= 5','0137: VAR_RESULT = getRandomNr(2)',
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
for number,tracks in [(102,{6:[[0]],26:[[0,1,2,3]],30:[[3,3,3,4,4,5,6]],34:[[6,6,6,7,7,6,8,9,9,9,10,11]]}),
                      (93,{26:[['counter',0,1,2,3,4,5,4]+[5]*12,['counter']*13+[6,7,8,9,9,9,10]]})]:
    palette,cells,actions,mirror=extract(root/f'src/salas/DISK_0004/LE/LF_0059/CO_{number:04d}')
    costume=json.loads((root/f'assets/animations/{number:04d}.json').read_bytes())
    assert palette==costume['palette'] and mirror==costume['mirrorFlag']
    for action,layers in tracks.items():
        for layer,frames in enumerate(layers):
            assert actions[action][layer]==costume['actions'][str(action)][str(layer)]==dict(loop=action==6,frames=frames)
    with Image.open(root/f'assets/sprites/{number:04d}.png') as sheet:
        for index,image,offsets in cells.values():
            frame=costume['frames'][index]
            assert all(frame[key]==value for key,value in offsets.items())
            x,y=frame['u'],frame['v']
            assert image.size==(frame['w'],frame['h'])
            assert image.tobytes()==sheet.crop((x,y,x+image.width,y+image.height)).tobytes()
print('Reintentos, cuatro salas de destino, tres puntos de vuelo y trajes 102 y 93 verificados')
