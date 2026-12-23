"""Contrasta SC 56 y la combinación del tendero. Sólo para investigación."""
from pathlib import Path
import re,struct,json,sys
root=Path(__file__).resolve().parents[1]
disk=(root/'MONKEY/DISK04.LEC').read_bytes().translate(bytes(i^0x69 for i in range(256)))
header=bytes.fromhex('dc 3e 00 00 53 43')
assert disk.count(header)==1
start=disk.index(header)
code=disk[start+6:start+0x3edc]
assert code[0x1c4:0x1c9]==struct.pack('<BHH',0x1a,201,8000)
for i in range(7):
    assert struct.unpack_from('<BHHH',code,0x203+i*7)==(0x1a,0x20d0,i+1,450)
for i,amount in enumerate((1000,500,100)):
    assert struct.unpack_from('<BHHH',code,0x234+i*7)==(0x1a,0x20d7,i+1,amount)
for offset,op in [(0x2f97,0xda),(0x3199,0xba)]:
    assert struct.unpack_from('<BHHH',code,offset)==(op,201,0x20d0,0x20ce)
assert struct.unpack_from('<BHHH',code,0x38ca)==(0xba,201,0x20d7,0x20db)
script=(root/'src/salas/DISK_0004/LE/LF_0059/SC_0056.sc').read_text('latin1')
assert re.findall(r'Var\[204\] = (\d+);',script)==['2000','3000','4000','5000']
assert script.index('Var[204] < Var[201]')<script.index('Var[203] == Var[204]')<script.index('500 * Local[4]')
assert script.count('500 * Local[4]')==2
for step in ('Var[201] + 2000','Var[219] > 3','Bit[51] = 1','setOwnerOf(411,15)','pickupObject(800)'):
    assert step in script
store=root/'src/salas/DISK_0003/LE/LF_0030/RO'
def read(name):return (store/(name+'.sc')).read_text('latin1')
assert 'getRandomNr(3)' in read('LS_0205')
assert re.findall(r'startScript\(201,\[(\d),Var\[220 \+ (\d)\]',read('LS_0211'))==list(zip('0101','0123'))*2
assert 'startScript(202,[1])' in read('OC_0404') and 'startScript(202,[0])' in read('OC_0404')
for step in ('Var[226] > 4','Var[225] > 3','Var[225] == 3','Bit[73]','Bit[320] = 1','pickupObject(411)'):
    assert step in read('LS_0202')
print('SC 56 en DISK04.LEC',hex(start),'y LS 202, 205, 211 de la tienda verificados')
blocks=json.loads((root/'research/textos.json').read_text('utf8'))['059:SC#0056']
# Se conservan las pausas de una página en blanco en el listado, fuera del editor.
names="""
hey returned _ glad introduce type big small fast slow
anything getIt offer satisfied happy look range _ tour next
tell best bestAgain affordable vikingAgain cheap cheapAgain blue blueAgain leave
quality affordableReply fear perfect knew sure ofCourse whyNot follow this
ballroomShip ballroom priceLead rebuild rebuildEnd dominant northern fromThere viking stuck
seaMonkey survivor vanished chimps monkeys silence favourite untilBuyer story notForSale
understand whatElse budget doubloons spending priceRange noLimit credit cash noCash
chicken creditNote reconsider howMuch sorry noLoans philosophy storeCredit thenTalk otherMeans
noMoney misunderstanding relieved lookHere tooLittle notEnough finance pulley loveIt otherShip
goodCredit divorce bankruptcy gambling honest yes understandPrice waiting no feeling
think goodbye card tooMany suitYourself remember thanks forgot souvenir compass
magnetic portrait correct here okay selling agree returnPrediction business shortTerm
wantIt shipment closeSale noticed trust face confused testRide withYou realize
fund options makeOffer asking forget extras lights anchor rudder covers
tachometer elevator hull soundsGood remove doneOptions investment included changedMind blame
safety floats cargo wife excessive warning whereWereWe more great howMuchOffer
two repeatTwo three repeatThree four repeatFour five repeatFive thinkAgain sureOffer
insufficient restart better working improve rejectTwo rejectThree rejectFour rejectFive price
fine wait bitter agreement maybe leaving agreed sold presents takeIt
gladGone handNote thanksNote rememberMe saleCompass saleMagnetic salePortrait saleCorrect inform meet
goodDeal pleasure sucker seeYou _ shipName
""".split()
assert len(names)==len(blocks)==206
assert [i for i,name in enumerate(names) if name=='_']==[i for i,lines in enumerate(blocks) if not ''.join(lines).strip()]
book={name:lines for name,lines in zip(names,blocks) if name!='_'}
assert len(book)==203
path=root/'game/dialogues/stan.json'
if '--extract' in sys.argv:
    # Nunca reemplazar un guion que ya se ha editado.
    with path.open('x',encoding='utf8') as out:
        json.dump(book,out,ensure_ascii=False,indent=2)
        out.write('\n')
assert json.loads(path.read_text('utf8'))==book
print(len(book),'entradas de Stan contrastadas')
yard=root/'src/salas/DISK_0004/LE/LF_0059/RO'
entry=(yard/'EN.sc').read_text('latin1')
assert 'unless (!Bit[51])' in entry and 'Var[195] >= 3' in entry
assert 'startScript(56,[])' in (yard/'LS_0201.sc').read_text('latin1')
assert 'loadRoomWithEgo(870,85' in (yard/'OC_0679.sc').read_text('latin1')
assert 'loadRoomWithEgo(679,59' in (yard.parent.parent/'LF_0085/RO/OC_0870.sc').read_text('latin1')
assert '18B7: Bit[28] = 1;' in script and 'unless (Bit[28])' in read('LS_0211')
assert '1CBE: unless (Local[1] != 675)' in script and '1F08: goto 2555;' in script
assert script.count('pickupObject(800)')==2 and script.count('pickupObject(683)')==1
objects=json.loads((root/'game/dialogues/astillero.json').read_text('utf8'))
source=json.loads((root/'research/textos.json').read_text('utf8'))
for name,item,offset in [('readCard',683,0),('readCompass',800,0),('vacation',712,0),('away',712,1),('machine',671,0)]:
    assert objects[name]==source[f'059:OC#{item:04}'][offset]
assert objects['compassIsland']==source['059:OC#0800'][2]
assert objects['compassHere']==source['059:OC#0800'][3]
# Ni la entrega de los folletos ni el paso al barco alteran Var[276].
for stage in ('DISK_0002/LE/LF_0083/RO/LS_0200.sc','DISK_0005/LE/LF_0097/SC_0119.sc'):
    chunk=(root/'src/salas'/stage).read_text('latin1')
    assert 'Var[276]' not in chunk and 'Bit[453]' not in chunk
assert objects['burnCard']==source['028:OC#0329'][2]
assert '21D9: unless (Var[277] >= 5)' in script
assert '24FE: unless (Var[277] < 5)' in script and '2505: Var[277]++;' in script
assert '0035: doSentence(8,Local[0],VAR_ME);' in (yard/'OC_0683.sc').read_text('latin1')
chimney=(root/'src/salas/DISK_0002/LE/LF_0028/RO/OC_0329.sc').read_text('latin1')
assert '0047: unless (Local[0] == 683)' in chimney and '007F: Var[277] = 0;' in chimney
village=json.loads((root/'game/dialogues/playa.json').read_text('utf8'))
gift=source['025:LS#0203']
assert village['villageRejectCompass']==[line for page in gift[2:5] for line in page]
assert village['villageRejectEnough']==gift[6] and village['villageRejectGuide']==gift[12]
for i,label in enumerate(['blue','small','viking','seaMonkey','wreck','plain','luxury'],672):
    for j,prefix in enumerate(['after_','before_']):
        assert objects[prefix+label]==source[f'059:OC#{i:04}'][j]
def yard_script(name):
    return (yard/(name+'.sc')).read_text('latin1')
machine=yard_script('OC_0671')
assert '01 41 01 04 fa 00 05 10 01 06 f6 00 07 f6 00 08 b4 00 09 42 00 5a 3c 00 00' in machine
assert '003C: Var[181] = 8;' in machine and '00B4: unless (Local[0] == 497) goto 00CC;' in machine
assert '00BB: startObject(497,250,[0,1]);' in machine
assert re.findall(r'(\w{4}): startScript\(200,\[\]\);',machine)==['00C6','00F6']
room=json.loads((root/'game/rooms/0059.json').read_text('utf8'))
by_id={o['id']:o for o in room['objects']}
obj=by_id[671]
assert (obj['x'],obj['y'],obj['width'],obj['height'],obj['approach'])==(256,48,32,40,[268,97])
for i,key in enumerate(['machineCoins','machineOn','machineOff','machineOpen'],2):
    assert objects[key]==source['059:OC#0671'][i]
rattle=yard_script('LS_0200')
assert '0005: WaitForCamera();' in rattle and '006F: animateCostume(VAR_EGO,246);' in rattle
assert [int(x)-160 for x in re.findall(r'(\d+) - VAR_CAMERA_POS_X',rattle)]==[261,239,279]
assert re.findall(r'Left\(\),Color\((\d+)\),Pos\(Local\[0\],(\d+)\)',rattle)==[('4','52'),('12','65'),('4','70')]
assert [part.count('breakHere()') for part in rattle.split('print(255,')[1:]]==[3,3,7]
assert [[line] for line in objects['machineNoise']+objects['machineEmpty']]==source['059:LS#0200']
assert len(objects['machineNoise'])==3
flags=yard_script('LS_0205')
assert '002E: startScript(205,[],F);' in entry
assert re.findall(r'VAR_CAMERA_POS_X < (\d+)',flags)==['192','240','344','429','456']
assert list(map(int,re.findall(r'Local\[[12]\] = (\d+);',flags)))==[693,701,696,701,699,701,699,704,699,707,699,710]
for step in ('Local[4] = 1','getRandomNr(Local[0])','unless (getState(Local[3]) == 0) goto 007E',
             'drawObject(Local[3],255,255)','Local[4]++','unless (Local[4] > 3) goto 007E'):
    assert step in flags
print('Mapa, crédito, entrega de la carta, máquina de grog, banderines y',len(objects),'entradas contrastados')

overlap=(675,678,680,681)
assert [i for i in by_id if i in overlap]==list(overlap)
for kind,offsets in [(b'OI',(0x43b6c,0x44927,0x44937,0x4493f)),
                     (b'OC',(0x48289,0x47b77,0x47f45,0x47bef))]:
    for i,offset in zip(overlap,offsets):
        length,tag,number=struct.unpack_from('<I2sH',disk,offset)
        assert (tag,number)==(kind,i)
        if kind==b'OI' and i!=675:assert length==8
for i,ls,rect,approach,destination in [
    (680,203,[608,0,32,144],[655,115],[496,54]),
    (681,204,[472,0,168,64],[516,53],[600,115]),
]:
    access=by_id[i]
    assert [access[k] for k in ('x','y','width','height')]==rect
    assert (access['name'],access['approach'],access['verbs'])==('',approach,[90,255])
    oc=yard_script(f'OC_{i:04}')
    assert '5a 1b 00 ff 1c 00' in oc and '001B: halt();' in oc
    assert f'001C: startScript({ls},[]);' in oc
    passage=yard_script(f'LS_{ls:04}')
    x,y=by_id[681 if i==680 else 680]['approach']
    dx,dy=destination
    assert passage.count('breakHere();')==6
    assert passage.splitlines()[-5:-2]==[f'000B: putActor(VAR_EGO,{x},{y});',
        f'0012: walkActorTo(VAR_EGO,{dx},{dy});','0019: endCutscene();']
assert room['areas'][3]['corners']==[[510,105],[654,114],[654,119],[510,128]]
assert room['areas'][6]['corners']==[[512,52],[512,52],[386,56],[386,56]]
print('Accesos 680 y 681, orden físico OI y OC, áreas 3 y 6 y recorridos LS 203 y 204 contrastados')
