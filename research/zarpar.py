"""Verifica las condiciones, diálogos e inventario del cambio a la segunda parte."""
from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
def script(disk,room,block):
    path=root/f'src/salas/DISK_{disk:04}/LE/LF_{room:04}/{block}.sc'
    return path.read_text('latin1')
for source in (script(1,38,'RO/OC_0494'),script(4,85,'RO/OC_0872')):
    part=source.split('Var[276] = 3;',1)
    assert 'Var[195] >= 3' in part[0]
    assert re.findall(r'unless \(Bit\[(\d+)\]\)',part[0])==['88','89','76','51']
    assert 'loadRoomWithEgo(862,83' in part[1].split('Var[276] = 2;')[0]
entry=script(2,83,'RO/EN')
assert 'startScript(200,[])' in entry.split('Var[276] == 3')[1].split('Var[276] == 2')[0]
scene=script(2,83,'RO/LS_0200')
hull=scene[scene.index('03B6:'):scene.index('040F:')]
commands=[line.split(': ',1)[1] for line in hull.splitlines()]
assert commands==(['breakHere();']*3+['animateCostume(9,7);','startSound(15);']+
                  ['breakHere();']*9+['stopSound(15);','startSound(16);']+
                  ['breakHere();']*15+['faceActor(3,VAR_EGO);','faceActor(VAR_EGO,3);',
                  'print(3,[Text("Pero, un trato es un trato, '+chr(92)+'xA8Verdad?")]);',
                  'WaitForMessage();','stopSound(16);'])
print('Casco del barco. Pausas de 3, 9 y 15 ciclos y relevo de los efectos 15 y 16')
# Comparar las esperas y los movimientos sin duplicar la traducción del diálogo.
farewell=scene[scene.index('040F:'):scene.index('05B1:')]
steps=[]
for line in farewell.splitlines():
    command=line.split(': ',1)[1]
    if command=='breakHere();':
        if steps and isinstance(steps[-1],int):steps[-1]+=1
        else:steps.append(1)
    elif command.startswith('printEgo('):
        steps.append('printEgo')
    elif command.startswith('print('):
        steps.append(command.split(',',1)[0]+')')
    else:
        steps.append(command)
assert steps==[
    'print(3)',4,'print(3)',5,'print(3)',4,'print(3)',4,'print(3)','WaitForMessage();',
    'walkActorTo(3,80,121);',7,'faceActor(VAR_EGO,3);','WaitForActor(3);',
    'walkActorTo(3,120,121);','print(3)','WaitForActor(3);','WaitForMessage();',
    'animateCostume(VAR_EGO,10);','delay(30);','animateCostume(VAR_EGO,3);',
    'print(3)','WaitForMessage();','walkActorToActor(3,VAR_EGO,15);','WaitForActor(3);',
    'print(3)','WaitForMessage();','walkActorTo(3,-25,121);',1,'VAR_RESULT = getActorX(3);',
    'unless (VAR_RESULT < 20) goto 0530;','animateCostume(VAR_EGO,246);',
    'printEgo',5,
    'putActorInRoom(4,83);','putActor(4,345,121);','walkActorToActor(4,VAR_EGO,25);',
    'WaitForMessage();','animateCostume(VAR_EGO,247);','WaitForActor(4);',
    'print(4)',1,'animateCostume(VAR_EGO,245);','WaitForMessage();']
assert '05B1: unless (VAR_OVERRIDE) goto 05F3;' in scene
override=scene[scene.index('05B1:'):scene.index('05F3:')]
assert '05D7: putActor(4,169,121);' in override and '05E0: animateCostume(9,8);' in override
print('Despedidas, manual, salida de Stan y entrada de Otis contrastados')
def actions(start,end):
    result=[]
    for line in scene[scene.index(start+':'):scene.index(end+':')].splitlines():
        command=line.split(': ',1)[1]
        result.append(command.split('[Text(',1)[0].rstrip(',') if command.startswith('print') else command)
    return result
pause='breakHere();'
wait='WaitForMessage();'
assert actions('083D','0890')==[
    'endOverride();','putActorInRoom(5,83);','putActor(5,-25,120);','walkActorToActor(5,VAR_EGO,25);',
    wait,'printEgo(','WaitForActor(5);',wait,'print(5',pause,'animateCostume(VAR_EGO,244);',wait]
assert actions('0A82','0C23')==[
    'animateCostume(5,247);','print(5',pause,pause,pause,'animateCostume(4,247);',
    'animateCostume(VAR_EGO,247);',wait,'faceActor(5,VAR_EGO);','print(5',pause,
    'faceActor(VAR_EGO,5);','faceActor(4,5);','putActorInRoom(8,83);','putActor(8,-25,121);',
    'walkActorToActor(8,VAR_EGO,50);',wait,'WaitForActor(8);','print(8',pause,
    'animateCostume(5,244);','animateCostume(VAR_EGO,244);','animateCostume(4,244);',wait,
    'print(8',wait,'animateCostume(5,245);',pause,pause,'print(5',wait,'print(4',
    'animateCostume(VAR_EGO,245);',wait,'print(8','animateCostume(VAR_EGO,244);',wait,
    'animateCostume(VAR_EGO,246);',pause,'printEgo(',wait]
print('Entradas, giros y pausas de Carla y Meathook contrastados')
assert len(re.findall(r'VerbOps\(',scene))==8
assert '0788: goto 07A2;' in scene and '0795: goto 07ED;' in scene
assert '0A2C: unless (Var[193] == 123) goto 0A5C;' in scene
assert re.findall(r'pickupObject\((\d+)\)',scene)==['859','860','861']
assert 'startScript(119,[])' in scene
transition=script(5,97,'SC_0119')
assert 'SetScreen(0,200)' in script(5,97,'RO/EN')
assert 'SetScreen(0,144)' in script(5,97,'RO/EX')
sea=script(6,87,'RO/EN')
for token in ('isScriptRunning(119)','Costume(49)','Palette(0,6)','animateCostume(9,248)',
              'Elevation(-108)','putActor(9,156,0)','animateCostume(9,9)'):
    assert token in sea,token
assert 'InitCharset(4)' in transition and 'InitCharset(2)' in transition
assert transition.count('Clipped(300),Color(14),Left(),Pos(20,20)')==2
assert [int(t) for t in re.findall(r'delay\((\d+)\)',transition)]==[60,180,480]
flag=json.loads((root/'assets/animations/0049.json').read_bytes())['actions']['36']
assert flag['2']=={'loop':True,'frames':[3,4,5,6,1]}
assert all(flag[layer] is None for layer in ('0','1','3'))
assert re.findall(r'loadRoom\((\d+)\)',transition)==['0','97','87','0','19']
assert [int(i) for i in re.findall(r'setOwnerOf\((\d+),0\)',transition)]==[402,410,630,586,331,*range(373,378)]
source=json.loads((root/'research/textos.json').read_text('utf8'))
names="""welcome offers noDeal course beauty elegant floating moment changedMind keep refund sell deal right bye
luck enjoy leaving manual gift stans warranty otis _
friend liar join tillie stop help opportunity money pay attitude carla store cow retort
warning junk berth boy luggage happening whereShip whereCrew hard""".split()
lines=source['083:LS#0200']
assert len(names)==len(lines)==47 and lines[names.index('_')]==[' ']
book={name:pages for name,pages in zip(names,lines) if name!='_'}
book['sailing'],book['plan']=source['097:SC#0119'][:2]
for item in range(859,862):
    book['leaflet'+str(item-858)]=source[f'083:OC#{item:04}'][0]
assert len(book)==51
output=root/'game/dialogues/zarpar.json'
if not output.exists():output.write_text(json.dumps(book,indent=2,ensure_ascii=False)+'\n','utf8')
assert json.loads(output.read_text('utf8'))==book
model=(root/'game/cinematics/zarpar.hpp').read_text('utf8')
assert set(re.findall(r'"([a-zA-Z0-9]+)"',model))==set(book)
print('OC 494 y 872, LS 200, SC 119 y 51 entradas contrastados')

assert 'putActorInRoom(VAR_EGO,7)' in script(5,19,'RO/LS_0200')
assert 'walkActorTo(VAR_EGO,160,140)' in script(5,7,'RO/LS_0200')
assert 'pickupObject(80)' in script(5,7,'RO/OC_0089')
book=script(5,7,'RO/OC_0080')
assert book.index('pickupObject(92)')<book.index('startScript(145,[])')
assert 'loadRoomWithEgo(261,19,-1,-1)' in script(5,7,'RO/OC_0090')
assert 'loadRoomWithEgo(90,7,-1,-1)' in script(5,19,'RO/OC_0261')
expected={}
for key,labels in [('019:LS#0200','first pleasure journey duties kidding list joke rescue think ship tired decided wow'),('007:LS#0200','lost'),('007:OC#0089','book empty drawer'),('007:OC#0081','write pen'),('007:OC#0082','chestEmpty chest'),('007:OC#0085','already locked cupboard'),('007:OC#0092','bookmark'),('007:OC#0165','sheets rest'),('007:SC#0145','intro directions march12 march17 march23 april2 april3 april4 hope april5 end')]:
 assert len(labels.split())==len(source[key])
 expected.update(zip(labels.split(),source[key]))

groups={'014:OC#0182':'cereal crunch found prize full','014:OC#0175':'identify smallKey keyName wrongKey','007:OC#0083':'heavy paper cinnamon noLoot moved','007:OC#0087':'_ jewels metal','008:OC#0096':'wine _ noWine oldChest','008:OC#0097':'rustLocked rusty','008:OC#0107':'blackLocked blackChest','009:OC#0112':'sick shut','014:OC#0183':'saucepan wearPan','017:OC#0250':'balloon','017:OC#0251':'flag','019:OC#0266':'tied'}
data=json.loads((root/'research/textos.json').read_text('utf8'))
entries={k:v for source,keys in groups.items() for k,v in zip(keys.split(),data[source],strict=True) if k!='_'}
entries['recipe']=[v[0] for v in data['084:EN#0084']]
expected.update(entries)
rope=source['008:OC#0095']
expected['holdRopeName']=[source['008:ON#0095'][0][0].rstrip('@')]+[page[0] for page in rope[1:]]
expected['holdRopeLook']=[rope[0][0].replace('{nombre_100}','{objeto}')]
extra={
 '008:OC#0105':'powderLook',
 '014:OC#0179':'fireLook fireHot burnMap burnFood burnSelf burnLater burnAll fireWontLight fireHot',
 '014:ON#0951':'burningMassName',
 '014:OC#0951':'burningMassLook alreadyBurning refuseBurn',
 '019:OC#0264':'cannonNeedFire cannonNeedFuse cannonPowder cannonWrong cannonNoFuse',
 '019:OC#0265':'cannonDeja cannonWrong cannonAtSea cannonNoPan cannonMisfire cannonDanger',
 '008:EN#0008':'holdSmell',
 '008:OC#0098':'emptyBarrelsOpen emptyBarrelsLook',
 '008:OC#0106':'rustedChestsOpen rustedChestsLook',
 '008:OC#0108':'wineOpen wineClose wineLook',
 '019:OC#0267':'crewLook crewWhat crewNothing crewRope crewUse crewAlone crewPush crewWhat crewNothing',
 '019:LS#0204':('crewHey crewHere crewChair crewNoHelp crewTrue crewNoHelp crewPardon _ crewGuys crewHelp '
                'crewWeather crewMap crewMutiny crewBack crewEnough crewTry crewBoot crewKeelhaul crewThanks '
                'crewDefinition crewThanks crewSun crewSo crewSoToo')
}
for key,labels in extra.items():
    for name,pages in zip(labels.split(),source[key],strict=True):
        if name=='_':continue
        if name=='crewMutiny':pages=[page.replace('{espacio}   ','') for page in pages]
        assert expected.setdefault(name,pages)==pages,name
assert expected==json.loads((root/'game/dialogues/camarote.json').read_text('utf8'))
print(f'Cubierta, camarote, libro 80, marcapágina 92 y {len(expected)} entradas contrastados')

# Pares de accesos contrastados en los listados. La prueba de pueblo recorre cada enlace.
for a,door_a,b,door_b in [(7,90,19,261),(19,262,9,109),(19,266,17,250),(9,110,8,93),(9,111,14,184)]:
    for room,door,dest,target in [(a,door_a,b,door_b),(b,door_b,a,door_a)]:
        assert f'loadRoomWithEgo({target},{dest},-1,-1)' in script(5,room,f'RO/OC_{door:04}')
cereal=script(5,14,'RO/OC_0182')
assert 'setOwnerOf(175,VAR_EGO)' in cereal and 'setObjectName(175,"premio")' in cereal
cupboard=script(5,7,'RO/OC_0085')
assert 'Local[0] == 175' in cupboard and 'startScript(25,[86])' in cupboard
assert 'loadRoom(84)' in script(5,7,'RO/OC_0091')
print('Diez accesos y dependencia del armario verificados solo en los listados')

carry=script(5,7,'RO/OC_0087')
assert 'setBoxFlags(10,128)' in carry and 'createBoxMatrix()' in carry
entry=script(5,7,'RO/EN')
assert 'setBoxFlags(10,128)' in entry and 'setBoxFlags(10,0)' in entry
assert 'walkActorTo(VAR_EGO,156,123)' in carry and 'setState(83,1)' in carry
chest=script(5,7,'RO/OC_0083')
assert re.findall(r'pickupObject\((\d+)\)',chest)==['91','904']
paper=script(5,84,'RO/EN')
positions=[(int(x),int(y)) for x,y in re.findall(r'Pos\((\d+),(\d+)\)',paper)]
assert positions==[(74 if 4<=i<=16 else 160,25+8*i) for i in range(19)]
assert 'pickupObject(108)' in script(5,8,'RO/OC_0096')
print('Baúl, papel, canela, vino y coordenadas del pergamino contrastados')
