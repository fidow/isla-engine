"""Contrasta la obtención de la lima y la intervención del sheriff en la cárcel."""
from pathlib import Path
import json,sys

root=Path(__file__).resolve().parents[1]
src=root/'src/salas'
texts=json.loads((root/'research/textos.json').read_text('utf8'))
def verify(room,block,*steps):
    data=next(src.rglob(f'LF_{room:04}/RO/{block}.sc')).read_text('latin1')
    start=0
    for part in steps:
        pos=data.find(part,start)
        if pos<0:raise ValueError((room,block,part))
        start=pos+len(part)
    return data

verify(34,'OC_0443','loadRoomWithEgo(413,31,262,120)')
verify(31,'OC_0413','startScript(118,[443,34])','loadRoomWithEgo(443,34,-1,-1)')
verify(31,'OC_0418','Bit[420] = 1','startScript(202,[],F)','classOfIs(VAR_ME,[6])',
       'startScript(203,[Local[0]],F)')
verify(31,'LS_0202','classOfIs(418,[134])','goto 18F0','walkActorTo(VAR_EGO,95,140)')
verify(30,'LS_0211','unless (Bit[420])','unless (!Bit[312])','((120 + 5) - 1)',
       'Var[193] == 124','Var[194] > 0','Bit[312] = 1','pickupObject(409)',
       'startObject(497,250,[0,1])')
verify(31,'LS_0203','Local[0] == 409','setClass(418,[6])','chainScript(202,[])',
            'Local[0] == 889','classOfIs(418,[6])','setOwnerOf(889,14)','Bit[90 + 5]',
            'pickupObject(893)','036C: Bit[420] = 1')
verify(31,'OC_0893','startObject(893,1,[])','setClass(893,[6,131])','setObjectName(893,"lima")')
verify(53,'OC_0886','getObjectOwner(893)','classOfIs(893,[6])','startScript(211,[])')

verify(31,'EN','unless (!Bit[90 + 3]) goto 0051','Resource.loadCostume(23)')
meeting=verify(31,'LS_0202',
       '030D: VAR_RESULT = getObjectOwner(892)','unless (VAR_RESULT != VAR_EGO) goto 03CB',
       'unless (!Bit[90 + 3]) goto 03CB','unless (Bit[481]) goto 0384',
       '0325: Exprmode Var[100] = ((120 + 3) - 1)','0384: Exprmode Var[100] = ((120 + 3) - 1)',
       '0BA1: unless (Var[193] == 122) goto 0FE0','Bit[90 + 3] = 1',
       'unless (Bit[481]) goto 0BC9','0BC6: goto 0D98',
       '0D91: unless (Var[193] == 120) goto 0F64','0D98: Bit[481] = 1','0D9D: Bit[478] = 1',
       '0E89: print(4,','ActorOps(9,[Init(),Costume(23),TalkColor(12)])',
       'putActorInRoom(9,31)','putActor(9,289,116)','walkActorTo(9,262,120)','WaitForActor(9)',
       'animateCostume(9,244)','WaitForMessage()','0EF1: print(9,','animateCostume(VAR_EGO,245)',
       'setState(419,0)','TalkAnimNr(4,5)','walkActorTo(4,15,118)',
       'walkActorToActor(9,VAR_EGO,50)','WaitForActor(9)','0F5E: chainScript(209,[])',
       '0F64: unless (Var[193] == 121) goto 0F71','0F6B: goto 0D98',
       '0F71: unless (Var[193] == 122) goto 0FA3','0F78: print(4,','0F9D: goto 0D98',
       '0FA3: unless (Var[193] == 123) goto 0FDD','Bit[379] = 1','0FD7: goto 19E9')
visit=verify(31,'LS_0209',
       'VAR_VERB_SCRIPT = 14','beginOverride()','goto 009F','001A: print(9,','00A5: startScript(32,[])',
       'unless (Var[193] == 120) goto 02B8','02B5: goto 0491',
       'unless (Var[193] == 121) goto 0383','walkActorTo(4,45,125)','WaitForActor(4)',
       '02C8: print(4,','02E3: print(9,','0380: goto 0491',
       'unless (Var[193] == 122) goto 041F','041C: goto 0491',
       'unless (Var[193] == 123) goto 0491','048B: goto 04A0','0493: printEgo(','04A0: print(9,',
       'walkActorTo(9,262,120)','WaitForActor(9)','animateCostume(9,244)','051C: print(9,',
       'walkActorToObject(9,413)','WaitForActor(9)','putActorInRoom(9,0)','walkActorTo(4,54,125)',
       'WaitForActor(4)','animateCostume(4,245)','setState(419,1)','animateCostume(4,10)',
       'TalkAnimNr(12,13)','05B5: print(4,','05F7: print(4,','VAR_VERB_SCRIPT = Local[0]',
       'CursorShow()','UserputOn()','startScript(200,[],F)')
for menu in (meeting[meeting.index('0C51:'):meeting.index('0D82:')],visit):
    assert menu.count('VerbOps(')==4
    for option in range(1,5):
        assert f'Exprmode Var[100] = ((120 + {option}) - 1)' in menu
for script,first,last,count in [(meeting,'0EDA:','0EE3:',3),(visit,'0517:','051C:',2),(visit,'05A9:','05AF:',3)]:
    assert script[script.index(first):script.index(last)].count('breakHere()')==count
verify(31,'LS_0200','TalkAnimNr(4,5)','setState(419,0)','walkActorTo(4,73,118)','walkActorTo(4,21,122)')
verify(31,'LS_0208','unless (!Bit[478]) goto 002D','Bit[478] = 1')
verify(32,'EN','unless (!Bit[481])','startScript(200,[])')
verify(34,'EN','unless (!Bit[481])','startScript(203,[])')
verify(53,'LS_0210','Bit[481] = 1','pickupObject(892)')
room=json.loads((root/'game/rooms/0031.json').read_text('utf8'))
assert next(o for o in room['objects'] if o['id']==413)['approach']==[294,116]
print('Visita del sheriff, dos menús y recorridos de la cárcel contrastados.')

def extract(block):
    lines=texts['031:'+block]
    return [pages for pages in lines if any(x.strip() for x in pages)]
data=dict(prisoner=extract('OC#0418'),exchange=extract('LS#0203'),cake=extract('OC#0893'),
          meeting=extract('LS#0202')[-4:])
out=root/'research/carcel.json'
if '--check' in sys.argv:
    assert data==json.loads(out.read_text('utf8'))
else:
    with out.open('x',encoding='utf8') as file:
        json.dump(data,file,ensure_ascii=False,indent=2)
        file.write('\n')
if '--comparar' in sys.argv:
    content=json.loads((root/'game/dialogues/carcel.json').read_text('utf8'))
    store=json.loads((root/'game/dialogues/tienda.json').read_text('utf8'))
    groups={'prisoner':'refuse nervous','meeting':'victim breath disgust rats',
            'exchange':'needFile fresh thanks promised gift hate charity bite freedom mintHint ratHint smell',
            'cake':'file found heavy metal'}
    for group,names in groups.items():
        for key,pages in zip(names.split(),data[group],strict=True):
            assert content[key]==pages,key
    for key,index in [('mintOffer',6),('mintYes',83),('mintSale',84),('mintPoor',86)]:
        assert store[key]==texts['030:LS#0211'][index],key
    questions='mockSheriff askSheriff dryReply warningFester festerWhat festerWhy festerJail festerBye'
    entrance='wicked oldSheriff suspicious enoughOtis surprised denyFester cheapLawyer'
    answers='vagrant innocentOtis smellsOtis privateOtis lateOtis judge sarcastic citizens privacy law'
    departure='pardon illegal watching foolOtis troubleOtis'
    for block,indices,names in [
        ('LS#0202',[7,8,32,33,*range(35,46)],questions+' '+entrance),
        ('LS#0209',[0,*range(2,16)],answers+' '+departure)
    ]:
        for key,index in zip(names.split(),indices,strict=True):
            expected=texts['031:'+block][index]
            # Solo se admite omitir el signo 0x0F en estas dos páginas de Mêlée.
            if key in ('wicked','watching') and content[key]!=expected:
                expected=[expected[0].replace('™',''),*expected[1:]]
            assert content[key]==expected,key
    print('Coinciden la venta, el intercambio y las 30 entradas del encuentro con el sheriff.')
print(sum(map(len,data.values())),'intervenciones y acceso al segundo intento de robo')
