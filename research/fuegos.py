"""Contrasta los guiones del desenlace y las dos orientaciones del traje 113."""
import json
from pathlib import Path
import re
from PIL import Image
from vestuario import extract

root=Path(__file__).resolve().parents[1]
disk=root/'src/salas/DISK_0003/LE'

def check(room,number,*steps):
    script=(disk/f'LF_{room:04d}/SC_{number:04d}.sc').read_text('latin1')
    pos=0
    for step in steps:
        at=script.find(step,pos)
        assert at!=-1,(room,number,step)
        pos=at+len(step)
    return script

def cycles(script,start,end,count):
    part=script[script.index(start+':'):script.index(end+':')]
    assert part.count('breakHere()')==count,(start,end,part)

intro=check(78,134,'unless (VAR_FIXEDDISK) goto 00DF','loadRoom(85)','0095: startSound(20)',
    '00DF: delay(60)','loadRoom(10)','Resource.loadCostume(113)','Resource.loadScript(159)',
    'Resource.loadScript(160)','delay(30)','ActorOps(12,[Init(),Costume(113)])','setClass(12,[150,148])',
    'Sound(20)','putActorInRoom(12,10)','putActor(12,190,50)','animateCostume(12,249)',
    'animateCostume(12,6)','animateCostume(12,7)','putActor(12,200,45)',
    'Palette(9,2),Palette(11,10),Sound(17)','animateCostume(12,9)','putActor(12,180,60)',
    'Palette(9,9),Palette(11,11),Sound(19)','animateCostume(12,8)','putActorInRoom(12,0)',
    'delay(30)','startScript(160,[])','delay(300)','stopScript(160)','endCutscene()','loadRoom(0)')
for start,end,count in [('011C','0126',7),('0126','0133',10),('0144','014F',8),('0160','016E',11)]:
    cycles(intro,start,end,count)

burst=check(78,159,'getRandomNr(160)','getRandomNr(160)','getRandomNr(50)','(7 + <VAR_RESULT = getRandomNr(2)>)',
    'getRandomNr(1)','unless (VAR_RESULT) goto 002F','animateCostume(12,249)','002F: animateCostume(12,248)',
    'getRandomNr(2)','unless (VAR_RESULT) goto 0047','Palette(9,9),Palette(11,11)','Palette(9,2),Palette(11,10)',
    'Local[4] = (17 + <VAR_RESULT = getRandomNr(3)>)','Sound(Local[4])','unless (!Local[0]) goto 0087',
    'putActorInRoom(12,VAR_ROOM)','putActor(12,Local[1],Local[2])','animateCostume(12,Local[3])',
    'putActorInRoom(12,0)','goto 0095','0087: startSound(Local[4])','0095: stopObjectCode()')
assert re.findall(r'getRandomNr\((\d+)\)',burst)==['160','160','50','2','1','2','3']
cycles(burst,'0072','0081',11)
cycles(burst,'0087','0095',11)
check(78,160,'startScript(159,[Local[0]])','0006: breakHere()','isScriptRunning(159)',
      'unless (!VAR_RESULT) goto 0006','(30 + <VAR_RESULT = getRandomNr(30)>)','delayVariable(Local[1])','goto 0000')
check(78,148,'putActor(10,331,96)','putActor(10,511,108)','putActor(10,345,121)','putActor(10,370,136)',
      'startScript(160,[1],F)','walkActorToActor(10,VAR_EGO,30)','loadRoom(89)','startScript(135,[])')
check(89,135,'setClass(12,[150,20,149])','startScript(160,[],F)','delay(60)','unless (VAR_FIXEDDISK) goto 044D',
      'startScript(160,[1],F)','startScript(142,[])','isScriptRunning(142)','loadRoom(89)',
      'startScript(160,[],F)','stopScript(160)','startScript(143,[])','isScriptRunning(143)',
      'loadRoom(89)','startScript(160,[],F)','044D: delay(120)','startScript(127,[])')

palette,cells,raw,mirror=extract(root/'src/salas/DISK_0001/LE/LF_0010/CO_0113')
data=json.loads((root/'assets/animations/0113.json').read_bytes())
assert data['palette']==palette and data['mirrorFlag']==mirror and len(cells)==len(data['frames'])==28
with Image.open(root/'assets/sprites/0113.png') as sheet:
    for index,image,offsets in cells.values():
        frame=data['frames'][index]
        assert all(frame[key]==value for key,value in offsets.items()),index
        x,y=frame['u'],frame['v']
        assert image.size==(frame['w'],frame['h'])
        assert image.tobytes()==sheet.crop((x,y,x+image.width,y+image.height)).tobytes(),index
for pose,start,end in [(6,0,5),(7,5,13),(8,13,22),(9,22,28)]:
    sequence=['counter']+(['control120'] if pose!=6 else [])+list(range(start,end))+['counter']
    for direction in (0,1):
        key=pose*4+direction
        assert raw[key][0]==data['actions'][str(key)]['0']==dict(loop=False,frames=sequence),key
print('Fuegos del final, cinco guiones, dos modos, ocho acciones y 28 imágenes del traje 113')
