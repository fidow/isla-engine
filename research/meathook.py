"""Contrasta las dos conversaciones y las condiciones del cruce con los guiones recuperados."""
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
check(29,'OC_0391','setObjectName(391','pickupObject(VAR_ME)')
check(29,'LS_0200','getActorWalkBox','VAR_RESULT > 4','panCameraTo(336)','startScript(210','VAR_RESULT < 4','panCameraTo(160)')
check(29,'LS_0210','getObjectOwner(391)','Bit[489 + 2]','Var[195] >= 3','Var[293] = 1','Var[293] == 2','Bit[88] + Bit[89]','Bit[76]','Var[293] = 2')
check(48,'OC_0602','Local[0] == 391','startScript(207')
check(48,'LS_0207','doSentence(10,599','doSentence(10,598','startScript(203')
check(48,'LS_0203','Local[1] = 248','Local[2] = 21','Local[3] = 153','Local[4] = 43','startScript(201','startScript(202','Costume(36)','Bit[480] = 1')
check(48,'OC_0597','Bit[88] + Bit[89]','Bit[76]','!Bit[447]','startScript(118,[865,85])')
check(37,'SC_0060','Bit[88]','Bit[322]','Bit[304]','startScript(201')
check(37,'OC_0486','startScript(49','classOfIs(486,[6])','startScript(205')
check(37,'SC_0049','Bit[323] = 1','loadRoom(50)','setClass(486,[6])','setObjectName(486')
check(50,'LS_0200','Local[0] = 607','Local[0] > 611','drawObject(612')
check(37,'LS_0207','Bit[322] = 1','loadRoomWithEgo(596,48')
check(37,'LS_0205','Bit[88] = 1','Bit[517] = 1','Bit[132] = 1','loadRoomWithEgo(596,48')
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
compare('meathook',house)
