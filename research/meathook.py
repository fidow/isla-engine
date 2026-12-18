"""Contrasta el cruce, las conversaciones y los controles especiales de la jaula."""
import json,sys,struct
from bloques import children,read_block,require,transform
from pathlib import Path
from PIL import Image
from vestuario import extract
root=Path(__file__).resolve().parents[1]
texts=json.loads((root/'research/textos.json').read_text('utf8'))
def check(room,block,*steps):
    path=next((root/'src/salas').glob(f'DISK_*/LE/LF_{room:04}/**/{block}.sc'))
    script=path.read_text('latin1')
    pos=0
    for part in steps:
        pos=script.index(part,pos)+len(part)
    return script
check(29,'OC_0391','setObjectName(391','pickupObject(VAR_ME)')
check(29,'LS_0200','getActorWalkBox','VAR_RESULT > 4','panCameraTo(336)','startScript(210','VAR_RESULT < 4','panCameraTo(160)')
check(29,'LS_0210','getObjectOwner(391)','Bit[489 + 2]','Var[195] >= 3','Var[293] = 1','Var[293] == 2','Bit[88] + Bit[89]','Bit[76]','Var[293] = 2')
check(48,'OC_0602','Local[0] == 391','startScript(207')
check(48,'LS_0207','doSentence(10,599','doSentence(10,598','startScript(203')
check(48,'LS_0203','Local[1] = 248','Local[2] = 21','Local[3] = 153','Local[4] = 43','startScript(201',
      'startScript(202','Costume(35)','animateCostume(VAR_EGO,8)','delay(60)','Costume(36)','WalkSpeed(16,4)',
      'startSound(10)','walkActorTo(VAR_EGO,Local[3],Local[4])','WaitForActor(VAR_EGO)','stopSound(10)','Local[7] == 251','startSound(12)','animateCostume(VAR_EGO,250)',
      'VAR_VERB_SCRIPT = 206','Bit[480] = 1')
check(48,'EN','startScript(200,[],F)','setBoxFlags(6,128)','setBoxFlags(9,128)','Resource.loadCostume(35)',
      'Resource.loadSound(9)','Resource.loadCostume(36)','Resource.loadSound(10)','Resource.loadSound(12)')
check(48,'LS_0200','unless (VAR_VIDEOMODE == 14) goto 0047','Var[100] = 101','HiColor(12)','Var[100] > 106',
      'SetPalColor(12,13)','SetPalColor(12,10)','0028: SetPalColor(14,13)','SetPalColor(12,10)',
      'breakHere()','breakHere()','SetPalColor(12,13)','SetPalColor(14,10)','breakHere()','breakHere()','goto 0028')
check(48,'EX','SetPalColor(13,13)','SetPalColor(10,10)','Var[100] = 101','HiColor(13)','Var[100] > 106',
      'Resource.unlockCostume(35)','Resource.unlockSound(9)')
for filename in ('backgrounds/0048.png','objects/0048-0596.png'):
    with Image.open(root/'assets'/filename) as img:
        assert img.mode=='P' and not any(img.histogram()[i] for i in (10,13))
for suit in (1,35,36):
    anim=json.loads((root/f'assets/animations/{suit:04}.json').read_text('utf8'))
    assert not {10,13}.intersection(anim['palette'])
for obj_id,zone in ((599,6),(598,9)):
    check(48,f'OC_{obj_id:04}','getActorWalkBox(VAR_EGO)',f'VAR_RESULT == {zone}',
          f'startScript(205,[{obj_id}])',f'startScript(204,[{obj_id}])')
check(48,'OC_0599','0023: VAR_RESULT = getActorWalkBox(VAR_EGO)','VAR_RESULT == 6',
      '002F: animateCostume(VAR_EGO,245)','0033: printEgo(')
assert texts['048:OC#0598']==texts['048:OC#0599']
shore=json.loads((root/'game/rooms/0048.json').read_text('utf8'))
# Contrastar las zonas y pendientes del cable directamente con el quinto disco.
disk=(root/'MONKEY/DISK05.LEC').read_bytes().translate(transform)
tag,fo=read_block(disk,6)
require(tag==b'FO',tag)
tag,lf=read_block(disk,dict(struct.iter_unpack('<BI',fo[7:]))[48])
require(tag==b'LF' and lf[6:8]==bytes([48,0]),48)
tag,ro=read_block(lf,8)
require(tag==b'RO',tag)
blocks={kind:data for _,kind,data in children(ro,6) if kind in (b'BX',b'SA')}
bx=blocks[b'BX']
require(bx[6]==len(shore['areas'])==16,'BX 48')
for i,area in enumerate(shore['areas']):
    require(struct.unpack_from('<8hBBH',bx,7+i*20)==
            (*sum(area['corners'],[]),area['depth'],area['flags'],area['scale']),('BX 48',i))
require([list(row) for row in struct.iter_unpack('<4H',blocks[b'SA'][6:])]==shore['scaling'],'SA 48')
require(shore['scaling'][0]==[255,21,50,54],'escala del cable')
start=[153,43]
for i in range(10,16):
    area=shore['areas'][i]
    a,b,c,d=area['corners']
    require(start==a==b and c==d and area['scale']==(40 if i<13 else 32768),('cable',i))
    start=c
require(start==[248,21],'fin del cable')
assert shore['areas'][6]['corners']==[[248,73]]*4 and shore['areas'][9]['corners']==[[153,51]]*4
assert shore['areas'][4]['corners'][:2]==[[247,129],[268,129]] and shore['areas'][7]['corners'][0]==[154,67]
for ls,near_y in ((204,73),(205,69)):
    params=[]
    for row in ((264,248,128,near_y,20,3),(154,153,66,51,4,3)):
        params.extend(f'Local[{i}] = {value};' for i,value in enumerate(row,1))
    check(48,f'LS_{ls:04}','Local[0] == 599',*params)
up=check(48,'LS_0204','setClass(VAR_EGO,[150,148])','0061: ActorOps(VAR_EGO,[Costume(35),Sound(9)])',
      'animateCostume(VAR_EGO,251)','006D: animateCostume(VAR_EGO,6)','getActorY(VAR_EGO)> - Local[5]',
      'unless (!Local[6]) goto 006D','animateCostume(VAR_EGO,4)','animateCostume(VAR_EGO,249)','breakHere()',
      'setBoxFlags(6,0)','setBoxFlags(9,0)','setClass(VAR_EGO,[22,20])','Costume(1)','animateCostume(VAR_EGO,248)',
      'putActor(VAR_EGO,Local[2],Local[4])','breakHere()','animateCostume(VAR_EGO,3)',
      'VAR_VERB_SCRIPT = 206','setClass(Local[0],[136])')
down=check(48,'LS_0205','Costume(35)','setClass(VAR_EGO,[150,148])','putActor(VAR_EGO,Local[2],Local[4])',
      'animateCostume(VAR_EGO,4)','animateCostume(VAR_EGO,248)','breakHere()','animateCostume(VAR_EGO,251)',
      '007B: Exprmode','getActorY(VAR_EGO)> + Local[5]','0090: animateCostume(VAR_EGO,7)',
      'unless (!Local[6]) goto 007B','Costume(1)','setBoxFlags(9,128)','setBoxFlags(6,128)',
      'putActor(VAR_EGO,Local[1],Local[3])','VAR_VERB_SCRIPT = 4','setClass(Local[0],[8])','animateCostume(VAR_EGO,246)')
assert up[up.index('006D:'):up.index('0079:')].count('breakHere()')==8
assert down[down.index('0090:'):down.index('009C:')].count('breakHere()')==8
check(48,'LS_0206','unless (Local[0] == 2) goto 0080','getActorWalkBox(VAR_EGO)','VAR_RESULT == 6',
      'Local[4] = 599','Local[3] = 109','Local[4] = 598','Local[3] = 55',
      'findObject(VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y)','Local[5] == 0','VAR_VIRT_MOUSE_Y > Local[3]',
      '003F: startScript(205,[Local[4]])','Local[5] == Local[4]','004F: goto 0080',
      'Local[5] == 602','0059: goto 0080','Local[5] == 603','0063: goto 0080',
      'Local[5] == 604','006D: goto 0080','Local[5] == 605','0077: goto 0080',
      '007A: startScript(205,[Local[4]])','0080: chainScript(4,[Local[0],Local[1],Local[2]])')
check(48,'OC_0603','0024: halt()','startObject(602,Local[1],[Local[0],Local[1]])')
for part in (604,605):
    check(48,f'OC_{part:04}','startObject(602,Local[1],[Local[0],Local[1]])')
check(10,'SC_0004','03E6: unless (Local[0] == 2)','doSentence(Var[107],Var[108],Var[109])',
      '045B: unless (Var[107] == 10)','0469: unless (Local[0] == 2)','047B: walkActorTo(VAR_EGO,VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y)')
check(48,'OC_0606','getState(596) == 0','Var[181] = 1','Var[181] = 2','startObject(596,Local[1],[])')
raw=extract(root/'src/salas/DISK_0005/LE/LF_0048/CO_0035')[2]
actions=json.loads((root/'assets/animations/0035.json').read_text('utf8'))['actions']
for pose,layer,sequence in [(4,4,[5,6]),(6,3,[8,8,'control120',9,9,10,10,'control120',11,11]),
                            (7,3,[11,11,10,10,9,9,8,8])]:
    for direction in range(4):
        key=4*pose+direction
        assert raw[key][layer]==actions[str(key)][str(layer)]==dict(loop=False,frames=sequence)
print('Postes y cable, clics de LS 206 y dos controles de sonido por tramo de subida contrastados')
check(48,'OC_0597','Bit[88] + Bit[89]','Bit[76]','!Bit[447]','startScript(118,[865,85])')
check(37,'SC_0060','Bit[88]','Bit[322]','Bit[304]','startScript(201')
check(37,'LS_0201','setClass(486,[152,134])','setClass(486,[24])','startScript(204,[])',
      'WaitForCamera()','Local[4] = VAR_CAMERA_POS_X','VAR_CAMERA_POS_X < Local[4]','startScript(207,[])')
check(37,'LS_0204','putActor(8,201,0)','setClass(486,[24])','panCameraTo(320)')
check(37,'OC_0486','01 50 00 0a 5d 00 5a 39 00 ff 5e 00','classOfIs(486,[134])',
      'Var[181] = 1','Var[181] = 18','startScript(49','005D: halt()','classOfIs(486,[6])','startScript(205')
check(37,'SC_0049','stopScript(201)','Bit[323] = 1','loadRoom(50)','setClass(486,[6])',
      'setObjectName(486,"demonio asesino con alas")','startScript(17,[7])','startScript(202,[],F)',
      'Local[1] = VAR_CAMERA_POS_X','VAR_CAMERA_POS_X < Local[1]','startScript(207,[])')
check(50,'LS_0200','Var[105] = 0',*['breakHere()']*5,'Local[0] = 607',
      'drawObject(Local[0],255,255)','breakHere()','breakHere()','Local[0]++',
      'Local[0] > 611','delay(60)','drawObject(612','delay(120)','Var[105] = 1')
check(50,'EX','SetScreen(0,144)','startScript(17,[2])')
for room in (63,84):
    check(room,'EN','startScript(17,[1])','SetScreen(0,200)','InitCharset(1)')
    check(room,'EX','SetScreen(0,144)','startScript(17,[2])','SetPalColor(Local[0],Local[0])',
          'Local[0]++','Local[0] > 255','InitCharset(2)')
for room,block,target in ((7,'OC_0091',84),(63,'SC_0120',63)):
    check(room,block,f'loadRoom({target})','VAR_VERB_SCRIPT = 63','beginOverride()',
          'Var[193] = 0','breakHere()','unless (Var[193])','VAR_VERB_SCRIPT = Local[0]')
check(10,'SC_0063','Local[0] == 4','chainScript(4,[Local[0],Local[1]])','Var[193]++')
check(37,'OC_0488','0a 1d 00 00','001D: walkActorTo(VAR_EGO,450,113)','0024: startScript(207,[])','0027: halt()')
check(37,'LS_0207','stopScript(49)','stopScript(201)','startScript(208,[])','WaitForCamera()',
      'VAR_CAMERA_POS_X - 150','getActorX(8)','VAR_RESULT < Var[100]','Var[100] += 30',
      'getActorY(8)','walkActorTo(8,Var[100],Local[0])','WaitForActor(8)','faceActor(8,VAR_EGO)',
      'beginOverride()','goto 018A','0043: print(8,','unless (!Bit[322]) goto 009D','0074: Bit[322] = 1',
      '0079: print(8,','009D: print(8,','WaitForActor(VAR_EGO)','00CE: printEgo(','00E1: print(8,',
      'walkActorToObject(VAR_EGO,477)','WaitForActor(VAR_EGO)','animateCostume(VAR_EGO,246)',
      '0137: printEgo(','016F: faceActor(8,VAR_EGO)','0173: print(8,','animateCostume(VAR_EGO,247)',
      '018A: endOverride()','startScript(25,[477,596])','0195: breakHere()','0196: breakHere()',
      'loadRoomWithEgo(596,48,-1,-1)')
check(37,'LS_0205','0000: startScript(208,[])','stopScript(49)','Bit[88] = 1','Bit[517] = 1',
      'Bit[132] = 1','loadRoomWithEgo(596,48')
check(37,'LS_0208','Var[100] = 18','VerbOps(Var[100],[Off()])','Var[100] > 29',
      'Var[100] = 1','VerbOps(Var[100],[On()])','Var[100] > 13')
check(10,'SC_0017','Local[0] == 7','Var[180] = -1','Var[182] = 0','Var[100] = 1',
      'VerbOps(Var[100],[Off()])','Var[100] > 13','Var[100] = 18','VerbOps(Var[100],[On()])','Var[100] > 29')
verbs=check(10,'SC_0022','01FD: Var[100] = 18','Color(2),HiColor(14),DimColor(8)','Var[100] > 29')
labels=[]
for i,(verb,key) in enumerate(zip((18,19,20,28,22,23,24,25,26,27,21,29),'ocsxwptgulnf',strict=True)):
    label,=texts['010:SC#0022'][12+i]
    x,y=(2,48,100)[i//4],153+9*(i%4)
    assert f'VerbOps({verb},[New(),Text("{label}"),Key({ord(key)}),SetXY({x},{y}),Off()]);' in verbs
    labels.append(label)
assert labels[2]==labels[11]=='Empujar'
assert 'birdKeys="ocsxwptgulnf"' in (root/'game/rooms/meathook.hpp').read_text('utf8')
print('Túnel, retirada, doce verbos de la jaula y restauración del panel contrastados')
def obj(room,number):
    data=json.loads((root/f'game/rooms/{room:04}.json').read_text('utf8'))
    return next(o for o in data['objects'] if o['id']==number)
tunnel=obj(37,488)
assert [tunnel[k] for k in ('x','y','width','height','approach','verbs')]==[440,0,40,144,[495,89],[10]]
assert obj(37,477)['approach']==[94,107] and obj(48,596)['approach']==[240,52]
def group(block,keys):
    return {k:v for k,v in zip(keys.split(),texts[block],strict=True) if k!='_'}
def compare(book,data):
    p=root/f'game/dialogues/{book}.json'
    if '--extraer' in sys.argv:
        with p.open('x',encoding='utf8') as out:
            json.dump(data,out,ensure_ascii=False,indent=2)
            out.write('\n')
    assert json.loads(p.read_text('utf8'))==data
    print(book,len(data))
shop=group('029:LS#0210','''welcome again intro cost palm changed voyage leave wait surname amazing luck tricks friends mind
chickenPrice keep why no ready yes refuse fine tired see journey thought sure vision trip captain good seeMore what monkey wow inside gross
waitAgain clear stages lessons which stop return horror gone hello back leaveAgain nobody help returned governor friendsReady friendsNeeded
flash quiet second must mustWhat island find hides only whatNow root right more tell cannibals great go care careWho haunt''')
for item,keys in {382:'hens ritual touch',383:'chickens salmonella',384:'atlas _',385:'baskets snakes _ _',386:'basket bites _',
                   387:'otherBaskets _ _ _',388:'jars knuckles _ _',389:'sofa sleep _',390:'trunk _',391:'inspect rubber _ take wrong',
                   392:'bones _',393:'cup _',395:'fear'}.items():
    shop.update(group(f'029:OC#{item:04}',keys))
shop.update(group('048:LS#0203','_ bothWays'))
shop.update(group('035:LS#0210','streetClock0 streetClock1 streetClock2 streetClock3'))
for number,names in [(602,'shoreCable0 shoreCable1'),(606,'shoreHouse'),(599,'shorePole'),(600,'shoreSign')]:
    shop.update(group(f'048:OC#{number:04}',names))
compare('vudu',shop)
house=group('037:SC#0060','''hey captain change eh um ship crew fine glad yes well actually back coward see busy invite already
news bobbin pirate tattoo name sign mistake duck absurd really note noteAgain horror awful _ plan ideas wait gather surrender
hmm think could idea option gotIt good captainNeeded me you joke serious true sure prove follow again repeat called still attitude
hairAgain hair sorry relax laugh meant funny refuse picture show come wow barber kidding fun watch greet skull notBad
old circus accident broke company monster hooks deformed sad okay _ because bye farewell''')
house.update(group('037:LS#0201','''something horrible terrible scare brave faster byWay notice leaveDoor stop cold unsure open just ready chicken guts _ _'''))
house.update(group('037:SC#0049','scream _ shriek beast'))
house.update(group('037:LS#0205','''squawk believe bold ashamed cheer mister meathook mr kind nice speaks later decks reallyNow course join pack thanks disappoint teach better'''))
house.update(group('037:LS#0207','escape first always false find leaving sureSure'))
house.update(group('037:OC#0486','prompt'))
house.update(group('037:OC#0483','stuck'))
house['birdVerbs']=labels
compare('meathook',house)
