"""Contrasta el cruce, las conversaciones y los controles especiales de la jaula."""
import json,sys
from pathlib import Path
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
check(48,'LS_0203','Local[1] = 248','Local[2] = 21','Local[3] = 153','Local[4] = 43','startScript(201','startScript(202','Costume(36)','Bit[480] = 1')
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
check(50,'LS_0200','Local[0] = 607','Local[0] > 611','drawObject(612')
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
