"""Contrasta en la copia de referencia las dependencias para obtener la lima."""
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
    print('Coinciden los textos de la venta y el intercambio.')
print(sum(map(len,data.values())),'intervenciones y acceso al segundo intento de robo')
