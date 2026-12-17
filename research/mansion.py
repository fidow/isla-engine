"""Comprueba los guiones de la mansión y separa el texto y las poses."""
from pathlib import Path
import json,re,sys

root=Path(__file__).resolve().parents[1]
src=json.loads((root/'research/textos.json').read_text('utf8'))

def script(room,name,*checks):
    path=next((root/'src/salas').rglob(f'LF_{room:04}/RO/{name}.sc'))
    text=path.read_text('latin1')
    for item in checks:
        assert item in text,(path,item)
    return text

script(34,'OC_0440','loadRoomWithEgo(474,36,-1,-1)')
script(36,'OC_0474','loadRoomWithEgo(440,34,-1,-1)')
script(36,'OC_0473','startScript(25,[473,633])','startScript(26,[473,633])',
       'getState(473) == 1','loadRoomWithEgo(633,53,-1,-1)')
script(28,'LS_0222','055B: Bit[348] = 1')
script(53,'OC_0162','unless (Bit[348]) goto 006B')
script(53,'OC_0632','getState(632) == 1','startScript(210,[])')
office=script(53,'LS_0210','Bit[481] = 1','goto 042B','setOwnerOf(630,14)',
              'setClass(162,[152])','startScript(214,[])')
assert office.count('startScript(218,')==17
script(53,'OC_0633','getObjectOwner(884)','startScript(217,[])')
script(58,'OC_0659','VAR_ROOM == 215','pickupObject(670)')
script(58,'OC_0670','doSentence(8,331,670)','startObject(475,80,[670])')
script(41,'OC_0331','Local[0] == 670','setClass(331,[134])','setOwnerOf(670,15)',
       'startObject(475,80,[331])')
script(36,'EN','unless (Bit[15])','setBoxFlags(Local[0],128)','Local[0] > 5','setClass(473,[152])')
script(36,'OC_0475','startScript(201,[Local[0]])','startScript(204,[])')
init=script(36,'LS_0200','Costume(19)','putActor(3,68,142)')
feed=script(36,'LS_0201','Costume(46)','setOwnerOf(331,15)','classOfIs(331,[134])',
            'Bit[15] = 1','setBoxFlags(Local[1],0)','setClass(473,[24])','drawObject(476,255,255)',
            'setClass(331,[24,6])','Local[0] == 378','Local[0] == 670')
script(36,'LS_0202','getRandomNr(20)','animateCostume(3,Local[0])')
script(36,'LS_0203','setState(476,0)','chainScript(4,')
script(36,'LS_0204','Local[2] > 15')
def motions(text):
    return [dict(pose=int(a),ticks=int(b)) for a,b in re.findall(r'startScript\(202,\[(\d+),(\d+)\]',text)]
idle=motions(init)
assert len(idle)==5 and idle==motions(feed)
notice=[dict(ink=int(c),x=int(x),y=int(y)) for c,x,y in re.findall(
    r'print\(254,\[Color\((\d+)\),(?:Center\(\),)?Pos\((\d+),(\d+)\)',feed)]
assert len(notice)==8
def entries(ref,keys):
    return {k:v for k,v in zip(keys.split(),src[ref],strict=True) if k!='-'}
lines={
    **entries('036:OC#0475','sleeping blocked keepAway quiet letSleep'),
    **entries('036:LS#0201','asleep notice dogs alive sleepingWord period animals production game fish petal other'),
    **entries('036:LS#0204','bark answer -'),
    **entries('041:OC#0331','meat seasoned'),
    **entries('036:ON#0475','awake'),
    **entries('041:OC#0378','- seasonedFish -'),
    **entries('053:OC#0630','vase'),
    **entries('053:OC#0631','books'),
    **entries('053:OC#0162','dogPainting hatPainting'),
}
assert lines['asleep']==src['036:EN#0036'][0]
out=root/'research/mansion.json'
data=dict(idle=idle,notice=notice,lines=lines)
if '--check' in sys.argv:
    assert data==json.loads(out.read_text('utf8'))
else:
    with out.open('x',encoding='utf8') as file:
        json.dump(data,file,ensure_ascii=False,indent=2)
        file.write('\n')
print(len(lines),'intervenciones,',len(idle),'pistas de animación,',len(notice),'rótulos')

def check_dogs():
    from bloques import index_disks
    records=index_disks(root/'MONKEY')
    throw=records[36,'LS_0201'][-1][7:]
    assert throw[0x1f:0x29]==bytes.fromhex('91010006')+bytes([0x80])*6
    assert throw[0x29:0x45]==bytes.fromhex('91010007 294b0100 294b010f 074b0100')+bytes([0x80])*12
    assert throw[0x4b:0x62]==bytes.fromhex('62ca 110309 2e3c0000 11030a 2e3c0000 11030b 2e780000')
    assert throw[0x91:0xa3]==bytes.fromhex('11030d')+bytes([0x80])*15
    assert throw[0xbe:0xc2]==bytes.fromhex('2e3c0000') and throw[0xc9]==0x80
    motion=records[36,'LS_0202'][-1][7:]
    assert motion[:0x10]==bytes.fromhex('ac0240061600001401140002ff2b0240')
    bark=records[36,'LS_0204'][-1][7:]
    assert bark[0xf:0x2d]==bytes.fromhex('ac0040013600061600003c02ff ac0140016100061600000e02ff 16640002')
    assert bark[0x51:0x5d]==bytes.fromhex('80804602404402400f00b2ff')
    assert records[36,'EX'][-1][6:]==bytes.fromhex('1a0040000030810040004600404400400500f1ff1a74000a002d030000')
    assert records[53,'EX'][-1][6:]==bytes.fromhex('0c0f171a1b00000000')
    tracks=json.loads((root/'assets/animations/0019.json').read_bytes())['actions']
    for channel in idle:
        layers=tracks[str(channel['pose']*4+2)].values()
        assert max(len(t['frames']) for t in layers if t)==channel['ticks']
    print('LF 36 y 53, lanzamiento, comida, cinco canales, ladridos y salidas verificados')

if '--check' in sys.argv:
    check_dogs()
