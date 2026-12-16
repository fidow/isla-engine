"""Verifica las dos secuencias de color y las rutas de la adivina en la sala 29."""
from pathlib import Path
import json
import re
from PIL import Image

root=Path(__file__).resolve().parents[1]
room=root/'src/salas/DISK_0002/LE/LF_0029/RO'

def code(number,*steps):
    instructions=(room/f'LS_{number:04}.sc').read_text('latin1')
    offset=0
    for step in steps:
        offset=instructions.index(step,offset)+len(step)
    return instructions

palette=json.loads((root/'assets/palettes/0029.json').read_text('utf8'))
assert len(palette)==256
assert bytes.fromhex((room/'PA.rgb').read_text('ascii'))==bytes.fromhex(''.join(palette))
assert [palette[i] for i in (0,1,2,3,9,10,15)]==['000000','0000ab','00ab00','00abab','5757ff','57ff57','ffffff']
with Image.open(root/'assets/backgrounds/0029.png') as background:
    usage=background.histogram()
    assert background.mode=='P' and usage[0]>0
    assert [i for i,c in enumerate(palette) if c=='000000' and usage[i]]==[0]

code(209,'Local[0] == 255','Var[100] = 0','SetPalColor(Var[100],Var[100])','Var[100]++',
     'Var[100] > 255) goto 000C','Local[0] == 254','Var[100] = 0','SetPalColor(Local[1],Var[100])',
     'Var[100]++','Var[100] > 255) goto 002B','SetPalColor(Local[1],Local[0])')
for number,frames in [(207,[(1,0),(9,1),(3,9),(1,0)]),(208,[(2,0),(10,2),(15,10),(2,0)])]:
    expected=[]
    for color,zero in frames:
        expected.extend([f'startScript(209,[254,{color}]);',f'startScript(209,[0,{zero}]);','breakHere();'])
    expected.extend(['startScript(209,[255]);','stopObjectCode();'])
    assert re.findall(r'^[0-9A-F]{4}: (.+)$',code(number),re.M)==expected

code(200,'VAR_RESULT > 4','panCameraTo(336)','startScript(210,[])')
code(201,'unless (!Var[293]) goto 0029','putActorInRoom(3,29)','putActor(3,360,100)','0029: putActorInRoom(3,0)')
code(203,'Local[0] = -19','getActorElevation(12)> + 1','Local[0]++','Local[0] > 0','setState(400,0)')
code(204,'isScriptRunning(203)','Local[0] = 0','getActorElevation(12)> - 1','Local[0]--',
     'Local[0] < -19','setState(400,0)')
dialogue=code(210,'0024: unless (Var[293])','078C: goto 08D2','082C: goto 08D2','08C9: goto 08D2',
     '08D2: beginOverride()','08D4: goto 0BCA','08E5: delay(60)','08E9: print(3,',
     '0B4C: unless (Var[195] >= 3) goto 0B56','0B53: goto 0F63',
     '0C0D: delay(30)','0C11: printEgo(','0C1C: delay(180)','0C20: Var[293] = 1',
     '0C28: unless (Var[293] == 2)','0C33: printEgo(','0D57: unless (Var[193] == 120)',
     '0D5E: unless (Var[195] >= 3)','0D65: goto 0DB0','0D6B: unless (Var[193] == 121)',
     '0D72: unless (Var[195] >= 3)','0D79: goto 0DB0','0D86: goto 1330','0D90: printEgo(',
     '0DB0: beginOverride()','0DB2: goto 12E4','0DB5: delay(120)','0DB9: startScript(208,[])',
     '0DBE: Var[293] = 0','0DC3: startScript(201,[])','0DC7: VAR_RESULT = isScriptRunning(208)',
     '0DD0: print(1,','0DDF: beginOverride()','0DE1: goto 07BF','((Bit[88] + Bit[89]) + Bit[76])',
     'unless (Var[100]) goto 0EB0','0F26: printEgo(','0F63: delay(20)','0F67: print(3,',
     '1327: Var[293] = 2','132C: delay(30)','1330: endOverride()','1357: startScript(204,[])',
     'walkActorTo(1,200,107)','CursorShow()','UserputOn()')

def segment(first,last):
    return dialogue[dialogue.index(first+':'):dialogue.index(last+':')]

assert re.findall(r'^([0-9A-F]{4}): startScript\(20[78],',dialogue,re.M)==[
    '0915','0926','0BD3','0BE4','0BFB','0DB9','0EFB','0F0C','12ED','12FE','1315']
for start,blue,repeat,end,water in [
    ('090C','0915','0926','093D',203),('0BCA','0BD3','0BE4','0BFB',204),
    ('0EF2','0EFB','0F0C','0F23',203),('12E4','12ED','12FE','1315',204)]:
    first=segment(start,blue)
    assert f'startScript({water},[])' in first and first.count('breakHere()')==6
    assert segment(blue,repeat).split('isScriptRunning(207)')[1].count('breakHere()')==4
    last=segment(repeat,end)
    assert last.index('isScriptRunning(207)')<last.index(f'isScriptRunning({water})')
for first,swap,end in [('0BFB','0C00','0C0D'),('0DB9','0DBE','0DD0'),('1315','131A','1327')]:
    assert segment(first,swap).count('breakHere()')==2
    assert 'isScriptRunning(208)' in segment(swap,end)
    if swap!='0DBE':assert 'putActorInRoom(3,0)' in segment(swap,end)
print('Sala 29. Dos paletas de cuatro pasos, ocho destellos azules y tres verdes en el listado de LS 210.')
