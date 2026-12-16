"""Comensales de la sala 28 y elección de la mesa del cocinero."""
from pathlib import Path
import json

root=Path(__file__).resolve().parents[1]
room=root/'src/salas/DISK_0002/LE/LF_0028/RO'
objects={o['id']:o for o in json.loads((root/'game/rooms/0028.json').read_text('utf8'))['objects']}

def check(name,*parts):
    text=(room/(name+'.sc')).read_text('latin1')
    offset=0
    for part in parts:
        offset=text.index(part,offset)+len(part)
    return text

# La tabla 0O tiene tres bytes de clases y uno de estado y propietario.
index=(root/'MONKEY/000.LFL').read_bytes()
start=index.index(bytes.fromhex('a8 0f 00 00 30 4f e8 03'))+8
def classes(number):
    p=start+4*number
    assert index[p+3]==0x0f
    return int.from_bytes(index[p:p+3],'little')

check('EN','Var[163] = ((365 - 341) / 3)','startScript(204,[])','unless (!Bit[453])','startScript(205,[])')
check('LS_0200','getRandomNr(2)> + 325','drawObject(Local[0],255,255)','breakHere()','goto 0000')
check('LS_0206','((335 + Local[0]) + (Local[1] * 3))','drawObject(Local[2],255,255)',
      '370 + Local[0]','drawObject(Local[2],255,255)','breakHere()','Local[0]++','Local[0] > 2',
      'Local[1]++','Local[1] > 1','goto 0000')
check('LS_0204','unless (Var[195] < 3) goto 0090','Local[0] = 0','341 + (Local[0] * 3)',
      'setState(Local[1],1)','Local[0]++','Local[0] > Var[163]','setState(368,1)',
      'VAR_MACHINE_SPEED == 1','Var[163] = ((350 - 341) / 3)','VAR_MACHINE_SPEED > 0',
      'startScript(210,[],F)','startScript(206,[],F)','VAR_MACHINE_SPEED == 2','startScript(207,[],F)',
      '0090: Local[0] = 335','setState(Local[0],0)','setClass(Local[0],[152])',
      'Local[0] > 369','putActorInRoom(3,0)')
check('LS_0210','WaitForCamera()','getRandomNr(Var[163])','341 + (Local[1] * 3)',
      'unless (classOfIs(Local[0],[134])) goto 0028','startScript(209,[Local[0]],F,R)',
      '0028: startScript(208,[Local[0]],F,R)','getRandomNr(18)> + 24','delayVariable(Local[2])','goto 0000')
check('LS_0208','Local[0] + 2','Local[1] = Local[0]','0010: drawObject(Local[1],255,255)',
      'breakHere()','Local[1]++','Local[1] > Local[2]) goto 0010','Local[1] = Local[2]',
      '0027: drawObject(Local[1],255,255)','breakHere()','Local[1]--','Local[1] < Local[0]) goto 0027')
check('LS_0209','Local[0] + 2','unless (getState(Local[0]) == 1) goto 002B',
      'Local[1] = Local[0]','0016: drawObject(Local[1],255,255)','breakHere()',
      'Local[1]++','Local[1] > Local[2]) goto 0016','goto 0042','002B: Local[1] = Local[2]',
      '0030: drawObject(Local[1],255,255)','breakHere()','Local[1]--',
      'Local[1] < Local[0]) goto 0030','0042: stopObjectCode()')
check('LS_0207','WaitForCamera()','drawObject(369,255,255)','delay(60)',
      'drawObject(368,255,255)','delay(120)','Local[0] > 100')

bases=range(341,366,3)
assert [classes(n) for n in bases]==[0x1000,0x1020,0x1000,0x1030,0x1000,0x1020,0x800000,0x800000,0x1020]
assert [n for n in bases if classes(n)&(1<<5)]==[344,350,356,365]
def rect(i):
    return tuple(objects[i][k] for k in ('x','y','width','height'))

assert {rect(n) for n in range(335,341)}=={(152,24,64,48)}
assert {rect(n) for n in range(370,373)}=={(176,0,8,24)}
for n in bases:
    assert rect(n)==rect(n+1)==rect(n+2)
    assert classes(n+1)==classes(n+2)==0x800000
    for frame in range(n,n+3):
        assert (root/f'assets/objects/0028-{frame:04}.png').is_file()

check('LS_0205','Var[195] >= 3','Costume(37)','Costume(26)','Var[101] == 41',
      'startScript(216,[])','startScript(211,[])')
check('LS_0211','isScriptRunning(220)','getRandomNr(20)> + 30) * 60','isScriptRunning(220)',
      'isScriptRunning(203)','startScript(216,[])')
check('LS_0212','delay(300)','delay(300)','isScriptRunning(220)','isScriptRunning(203)','startScript(216,[])')
check('LS_0216','unless (VAR_RESULT != 28) goto 0041','putActor(6,660,100)','startObject(323,1,[])',
      'putActor(6,595,125)','0041: setClass(6,[22,21])','341 + <VAR_RESULT = getRandomNr(28)>',
      'walkActorToObject(6,Local[0])','startScript(217,[Local[0]],F)','WaitForActor(6)',
      'stopScript(217)','isScriptRunning(220)','walkActorToObject(6,323)','walkActorTo(6,660,123)',
      'startObject(323,2,[])','startScript(211,[])')
check('LS_0217','getDist(VAR_EGO,Local[0])','unless (VAR_RESULT < 5) goto 0011',
      '000E: startScript(216,[])','0011: breakHere()','goto 0000')
check('LS_0203','VAR_RESULT > 310','startScript(215,[])','stopScript(216)','stopScript(217)')
check('LS_0215','VAR_RESULT < 520','startScript(216,[])','stopScript(216)','stopScript(217)')

points={}
for n in range(341,370):
    header=bytes.fromhex(check(f'OC_{n:04}').splitlines()[0][7:])
    point=(int.from_bytes(header[13:15],'little'),int.from_bytes(header[15:17],'little'))
    assert list(point)==objects[n]['approach']
    points.setdefault(point,[]).append(n)
assert points=={(114,127):[341,342,343,356,357,358,362,363,364],(235,126):[344,345,346],
                (201,129):[347,348,349,365,366,367],(285,128):[350,351,352],
                (55,131):[353,354,355,368,369],(203,126):[359,360,361]}
print('Sala 28. Nueve grupos de comensales, cuatro animaciones alternas y 29 objetos con seis destinos.')
