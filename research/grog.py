"""Evidencia del puzle de las jarras y las dos celdas, fuera del motor."""
from pathlib import Path
import json,re,sys
root=Path(__file__).resolve().parents[1]
src=root/'src/salas'
def script(room,name,*steps):
    folder=next(src.rglob(f'LF_{room:04}'))
    code=((folder if name.startswith('SC') else folder/'RO')/(name+'.sc')).read_text('latin1')
    pos=0
    for part in steps:
        pos=code.index(part,pos)+len(part)
    return code

script(28,'EN','Var[195] >= 3','Local[0] = 373','getObjectOwner(Local[0])','VAR_RESULT == 15',
       'setState(Local[0],1)','setClass(Local[0],[24,18,140])','Local[0] > 377')
for mug in range(373,378):
    jar=script(28,f'OC_{mug:04}','pickupObject(VAR_ME)','setState(VAR_ME,0)',
               'classOfIs(Local[0],[140])','startScript(66,[VAR_ME,Local[0]])','doSentence(8,Local[0],VAR_ME)')
    assert 'Bit[532]' not in jar
script(41,'OC_0380','classOfIs(Local[0],[140])','isScriptRunning(65)','startScript(215,[Local[0]])','startScript(215,[630])')
script(41,'LS_0215','delay(60)','Local[0] == 630','setOwnerOf(630,14)','startScript(65,[Local[0]],F)','setClass(Local[0],[146])')
timer=script(41,'SC_0065','Bit[421] = 1','delay(300)','Var[232] = 500','breakHere','Var[232] < 1',
             'delay(300)','setClass(Local[0],[12])','delay(300)','setOwnerOf(Local[0],15)')
rates=re.findall(r'VAR_ROOM == (\d+)[^\n]*\n\w+: Var\[232\] -= (\d+)',timer)
assert rates==[('33','2'),('35','3'),('34','5')] and 'Var[232] -= 1;' in timer
pour=script(41,'SC_0066','Local[1] >= 373','Local[1] <= 377','Local[2] = Local[1]',
            'setClass(Local[0],[18,12])','setClass(Local[1],[146,140])','startScript(65,[Local[1]])',
            'setOwnerOf(Local[0],15)')
targets=re.findall(r'Local\[1\] == (\d+)[^\n]*\n\w+: chainScript\(67,\[Local\[0\],(\d+)\]\)',pour)
assert targets==[('414','414'),('416','414'),('418','414'),('415','415'),('417','415')]
script(10,'SC_0022','VerbOps(3,[New(),Text("Dar")','VerbOps(8,[New(),Text("Usar")')
script(10,'SC_0002','Local[0] == 3','Local[2] > 12','classOfIs(Local[2],[133])',
       'VAR_RESULT <= 32','009A: startObject(Local[2],80,[Local[1]])',
       '039A: startObject(Local[1],Local[0],[Local[2],Local[0]])')
script(31,'OC_0418','50 9d 00','009D: startScript(203,[Local[0]],F)')
delivery=script(31,'LS_0203',*(f'Local[0] == {n}' for n in range(373,378)),
                '0078: Bit[532] = 1','007D: chainScript(67,[Local[0],414])','00C6: setClass(418,[6])')
assert delivery.count('goto 0078;')==4 and 'Bit[532]' not in pour
assert delivery.count('Bit[532]')==1
script(31,'LS_0201','Costume(13),TalkColor(14),Scale(255)','setClass(4,[150,149])')
script(31,'LS_0202','0FE7: unless (Bit[90 + 4])','0FEE: Bit[477] = 1')
escape=script(31,'SC_0067','classOfIs(Local[0],[12])','classOfIs(Local[0],[18])','Local[1] == 414','Bit[76] = 1',
       'stopScript(200)','walkActorTo(VAR_EGO,98,127)','walkActorTo(4,54,125)','WaitForActor(VAR_EGO)',
       'animateCostume(VAR_EGO,251)','Costume(47)','animateCostume(VAR_EGO,248)','WaitForActor(4)',
       'animateCostume(4,245)','setState(419,1)','animateCostume(4,10)','delay(18)','TalkAnimNr(12,13)',
       'delay(18)','animateCostume(VAR_EGO,6)','00BB: print(4,','WaitForMessage()','delay(12)',
       'animateCostume(VAR_EGO,7)','stopScript(65)','Resource.unlockScript(66)',
       'setOwnerOf(Local[0],0)','setOwnerOf(Local[0],15)','setClass(414,[12])','setClass(416,[12])',
       '0113: print(4,','setState(419,0)','TalkAnimNr(4,5)','walkActorTo(4,15,118)',
       'startSound(47)','stopSound(47)','setState(420,1)','unless (Bit[532] == 1) goto 0169',
       'delay(30)','Costume(1)','015D: printEgo(','WaitForMessage()','goto 016D','0169: delay(120)',
       'walkActorTo(4,54,125)','WaitForActor(4)','animateCostume(4,245)','0179: print(4,',
       'startScript(25,[414])','breakHere()','setState(421,1)','faceActor(4,VAR_EGO)','setClass(4,[22])',
       'setClass(418,[152,12])','walkActorTo(4,72,136)','WaitForActor(4)','animateCostume(VAR_EGO,250)',
       'Costume(1)','01DE: print(4,','setClass(4,[21])','putActor(4,72,136)','startScript(26,[414])',
       'WaitForMessage()','walkActorTo(4,150,136)','animateCostume(VAR_EGO,245)','WaitForActor(4)',
       'animateCostume(4,244)','021A: print(4,','unless (!Bit[477]) goto 0238','chainScript(208,[])',
       'walkActorTo(4,200,136)','WaitForActor(4)','animateCostume(4,244)','0246: print(4,',
       'animateCostume(4,246)','0257: print(4,','walkActorToObject(4,413)','getActorX(VAR_EGO)> + 30',
       'walkActorTo(VAR_EGO,Var[100],127)','0285: printEgo(','WaitForActor(4)','putActorInRoom(4,0)',
       'WaitForActor(VAR_EGO)','0299: printEgo(','delay(60)','animateCostume(VAR_EGO,246)','02C1: printEgo(',
       '0308: stopScript(204)','Bit[134] = 1',
       'walkActorTo(VAR_EGO,194,120)','delay(18)','Costume(47)','animateCostume(VAR_EGO,6)',
       'walkActorTo(2,126,112)','stopScript(200)','walkActorTo(4,54,125)','setState(419,1)',
       'animateCostume(VAR_EGO,7)','stopScript(65)','setOwnerOf(Local[0],0)','setOwnerOf(Local[0],15)',
       'setClass(415,[12])','setClass(417,[12])','startSound(47)','stopSound(47)','setState(422,1)',
       'delay(60)','Costume(1)','setState(415,1)','startSound(2)','setState(423,1)','setClass(2,[22])',
       'walkActorTo(2,173,125)','WaitForActor(2)','animateCostume(2,249)','setClass(2,[21])',
       'putActor(2,173,125)','startScript(26,[415])','delay(60)','animateCostume(2,244)','delay(60)',
       'WalkAnimNr(6)','walkActorToObject(2,413)','WaitForActor(2)','putActorInRoom(2,0)',
       'unless (!Bit[76]) goto 04C5','TalkAnimNr(12,13)','03FF: print(4,','0472: print(4,','startScript(200,[],F)')
assert escape.count('Bit[532]')==1 and 'beginOverride()' not in escape[:escape.index('0308:')]
for first,last,count in [('00B8:','00BB:',3),('0130:','0135:',5),('0137:','0146:',15),
                         ('020A:','0210:',6),('0375:','037A:',5),('037C:','038B:',15)]:
    assert escape[escape.index(first):escape.index(last)].count('breakHere()')==count
offer=script(31,'LS_0208','unless (!Bit[478]) goto 002D','Bit[478] = 1','000C: print(4,',
       'beginOverride()','goto 02AA','0032: print(4,','walkActorToActor(VAR_EGO,4,25)',
       'WaitForMessage()','WaitForActor(VAR_EGO)','006D: printEgo(','0102: printEgo(','delay(60)',
       '0175: print(4,','walkActorToActor(4,VAR_EGO,45)','WaitForActor(4)','018A: print(4,',
       'animateCostume(4,244)','01A4: print(4,','0204: print(4,','animateCostume(VAR_EGO,244)',
       'walkActorToObject(4,413)','WaitForActor(4)','animateCostume(VAR_EGO,245)','delay(60)',
       'animateCostume(VAR_EGO,246)','0258: printEgo(','animateCostume(VAR_EGO,245)','028E: printEgo(',
       '02AA: endCutscene()','02B0: putActorInRoom(4,0)')
assert offer[offer.index('005D:'):offer.index('0062:')].count('breakHere()')==5
assert offer[offer.index('01A2:'):offer.index('01A4:')].count('breakHere()')==2
script(10,'SC_0025','getState(Local[0]) == 0','classOfIs(Local[0],[6])','setState(Local[0],1)','startSound(2)')
script(10,'SC_0026','getState(Local[0]) == 1','setState(Local[0],0)','startSound(3)')
script(31,'OC_0414','classOfIs(VAR_ME,[140])','002C: printEgo','0049: printEgo')
script(31,'OC_0416','startObject(414,1,[])','startObject(414,8,[Local[0]])')
script(31,'EN','unless (!Bit[134])','startScript(205,[],F)')
script(31,'LS_0205','Costume(42),Scale(255)','setClass(2,[150,149])','putActor(2,126,112)',
       'animateCostume(2,248)','startScript(204,[],F)')
patrol=script(31,'LS_0204','getRandomNr(2)','walkActorTo(2,126,112)','walkActorTo(2,150,112)',
       'walkActorTo(2,166,112)','WaitForActor(2)','delayVariable(Local[0])','getRandomNr(1)',
       'animateCostume(2,248)','animateCostume(2,249)','delayVariable(Local[0])','goto 0000')
assert patrol.count('(25 + <VAR_RESULT = getRandomNr(125)>)')==2
script(53,'OC_0889','doSentence(8,Local[0],VAR_ME)')
script(31,'OC_0415','01 23 00 08 69 00 09 23 00','classOfIs(VAR_ME,[140])','Local[0] == 889',
       'isScriptRunning(204)','startScript(206,[])','007F: printEgo','startObject(414,8,[Local[0]])')
script(31,'OC_0417','startObject(415,1,[])','startObject(414,8,[Local[0]])')
retreat=script(31,'LS_0206','stopScript(204)','WalkAnimNr(6),WalkSpeed(10,2)',
               'walkActorTo(2,126,112)','endCutscene()','stopObjectCode()')
assert not any(op in retreat for op in ('setOwnerOf','Bit[','WaitForActor'))
# El padre referencia la posición OC, no el orden por ID de la ficha de sala.
index=(root/'MONKEY/000.LFL').read_bytes()
start=index.index(bytes.fromhex('a8 0f 00 00 30 4f e8 03'))+8
def classes(obj):
    p=start+4*obj
    bits=int.from_bytes(index[p:p+3],'little')
    return {i+1 for i in range(24) if bits & (1<<i)}
assert all(classes(i)=={12,15} for i in (414,415,416,417))
assert classes(418)=={5,6,12,13} and classes(893)=={6,24}
assert all(classes(i)=={2,7,12,15,24} for i in range(373,378))
disk=(root/'MONKEY/DISK03.LEC').read_bytes().translate(bytes(i^0x69 for i in range(256)))
offset=0x1ed08
ids=[]
while disk[offset+4:offset+6]==b'OC':
    size=int.from_bytes(disk[offset:offset+4],'little')
    assert size>=8
    ids.append(int.from_bytes(disk[offset+6:offset+8],'little'))
    offset+=size
assert len(ids)==22 and ids[9:12]==[417,414,415]
for obj,parent,open_door in [(416,11,0),(420,11,0),(421,11,1),(417,12,0),(422,12,0),(423,12,1)]:
    header=bytes.fromhex(script(31,f'OC_{obj:04}').splitlines()[0][7:])
    assert (header[12],header[10]>>7)==(parent,open_door)
script(31,'OC_0413','Bit[76]','!Bit[447]','Bit[447] = 1','startScript(118,[443,34])')
texts=json.loads((root/'research/textos.json').read_text('utf8'))
data={'rates':dict(rates,other='1'),'delays':[int(x) for x in re.findall(r'delay\((\d+)\)',timer)],
      'strength':500,'targets':dict(targets),
      'dialogue':{k:texts[k] for k in ['028:OC#0373','041:OC#0380','041:LS#0215','041:SC#0065','041:SC#0066','031:SC#0067','031:LS#0208']}}
out=root/'research/grog.json'
if '--check' in sys.argv:assert data==json.loads(out.read_text('utf8'))
else:
    with out.open('x',encoding='utf8') as file:
        json.dump(data,file,ensure_ascii=False,indent=2)
        file.write('\n')
keys={
    '028:OC#0373':'fragile beer',
    '041:OC#0380':'barrel enough tooMuch',
    '041:LS#0215':'shattered full',
    '041:SC#0065':'warning melting dying scrap mug',
    '041:SC#0066':'bothEmpty cannotPour cannotReceive _ _ unsuitable _',
    '031:SC#0067':'ruined empty drink darn oops usedTo free thanks fool laugh but deal return sarcasm lawyer _',
    '031:LS#0208':'name offer crew captive see well pirate distraction trick clever _'
}
pages={name:page for block,names in keys.items() for name,page in
       zip(names.split(),data['dialogue'][block],strict=True) if name!='_'}
for key,index in zip('news enlist yes until what note kidnapped anger door'.split(),[9,10,*range(46,53)],strict=True):
    pages[key]=texts['031:LS#0202'][index]
for key,index in zip('gone ghost kind business'.split(),range(5,9),strict=True):
    pages[key]=texts['028:SC#0059'][index]
book=root/'game/dialogues/grog.json'
if '--extraer' in sys.argv:
    with book.open('x',encoding='utf8') as file:
        json.dump(pages,file,ensure_ascii=False,indent=2)
        file.write('\n')
if '--comparar' in sys.argv:
    content=json.loads(book.read_text('utf8'))
    # El libro compartido también guarda escenas del cocinero y la calle 35.
    extras=content.keys()-pages.keys()
    assert all(re.fullmatch(r'(cook|gang|rat|minutes)[0-9A-F]{4}',key) for key in extras)
    for key,expected in pages.items():
        assert content[key]==expected,key
    jail=json.loads((root/'game/dialogues/carcel.json').read_text('utf8'))
    assert [jail[k] for k in ('locked','welded','enoughSpray')]==texts['031:OC#0415']
    assert jail['cannotUnlock']==texts['031:OC#0414'][3]
    print(len(pages),'intervenciones y nombres contrastados')
    print('Cuatro respuestas de las celdas contrastadas.')
print('Jarras 373 a 377, barril 380, celdas 414 y 415. Desgaste por sala verificado.')
print('Dar y usar, bit 532, gestos y sonidos de la fuga de Otis y dos despedidas verificados.')
