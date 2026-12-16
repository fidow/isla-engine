"""Interacciones a distancia en las salas 15, 28, 35, 39, 48 y 72, solo para investigación."""
from pathlib import Path
import csv,json,struct
root=Path(__file__).resolve().parents[1]
directory=(root/'MONKEY/000.LFL').read_bytes()
pos=0
while pos<len(directory):
    size,tag=struct.unpack_from('<I2s',directory,pos)
    assert 6<=size<=len(directory)-pos
    if tag==b'0O':break
    pos+=size
else:raise AssertionError('Falta el directorio 0O')
count=struct.unpack_from('<H',directory,pos+6)[0]
assert count==1000 and size==8+4*count
def flags(number):
    start=pos+8+4*number
    return int.from_bytes(directory[start:start+3],'little')
with (root/'research/cobertura.csv').open(encoding='utf8') as src:
    paths={(int(r['sala_de_archivo']),r['bloque']):root/r['origen'] for r in csv.DictReader(src)}
def script(room,name,*checks):
    source=paths[room,name].read_text('utf8')
    for item in checks:assert item in source,item
script(10,'SC_0002','02B2: unless (classOfIs(Local[4],[136])) goto 02BF;',
       '02BB: breakHere();','02BC: goto 0316;','02D9: walkActorToObject(Local[3],Local[4]);')
script(72,'LS_0201','unless (VAR_RESULT < 180)')
script(72,'OC_0301','0024: Var[181] = 9;','002A: printEgo','0061: printEgo')
script(15,'EN','00BA: unless (!Bit[542]) goto 00E0;')
script(15,'OC_0194','0036: Bit[542] = 1;','0067: Bit[542] = 1;')
for room,number in [(72,301),(15,194)]:
    data=json.loads((root/f'game/rooms/{room:04}.json').read_bytes())
    obj=next(o for o in data['objects'] if o['id']==number)
    assert flags(number)&128 and obj['interactAtDistance'] is True
    print(room,number,hex(flags(number)),obj['name'])
assert not flags(759)&128
texts=json.loads((root/'research/textos.json').read_bytes())
play=json.loads((root/'game/dialogues/playa.json').read_bytes())
assert texts['072:OC#0301']==[[line] for line in play['captainRoom301']]
assert texts['015:OC#0194']==[play['sunWalk'],play['sunGlare']]
assert texts['015:EN#0015']==[play['riverHeat']]

# La clase 8 se aplica también a órdenes que inician su propia marcha.
assert {n for n in range(count) if flags(n)&128}=={194,301,328,334,457,602,603,604,605,905,906}
script(28,'OC_0328','001B: startObject(334,10,[]);','0021: halt();')
script(28,'OC_0334','unless (VAR_RESULT < 320)','walkActorTo(VAR_EGO,330,137);','walkActorTo(VAR_EGO,310,137);')
script(48,'LS_0204','setClass(Local[0],[136]);')
script(48,'LS_0205','setClass(Local[0],[8]);')

for number in (905,906):
    script(39,f'OC_{number:04}','001B: walkActorTo(VAR_EGO,VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y);','0023: halt();')
script(39,'LS_0202','0037: unless (VAR_RESULT < Local[0])','0045: panCameraTo(160);',
       '004D: walkActorTo(VAR_EGO,304,Local[1]);','006A: unless (VAR_RESULT > Local[0])',
       '0078: panCameraTo(480);','0080: walkActorTo(VAR_EGO,336,Local[1]);')
script(39,'LS_0203','0000: WaitForCamera();','0009: WaitForActor(VAR_EGO);','0017: WaitForActor(VAR_EGO);')

# El reloj no camina y cuenta visitas, no clics.
script(35,'OC_0457','0026: startScript(210,[]);')
script(35,'LS_0210','unless (VAR_RESULT < 257)','Var[100] = getRandomNr(5);','00AB: Var[163] = 1;')
script(35,'EX','unless (Var[163])','Var[247] += 1;')
script(48,'OC_0602','unless (Local[1] == 8)','unless (Local[0] == 391)',
       '0069: walkActorTo(VAR_EGO,VAR_VIRT_MOUSE_X,VAR_VIRT_MOUSE_Y);','unless (classOfIs(606,[24]))')
script(48,'OC_0603','0a 24 00','0024: halt();')
for number in (603,604,605):
    script(48,f'OC_{number:04}','startObject(602,Local[1],[Local[0],Local[1]]);')
script(48,'OC_0606','0042: startObject(596,Local[1],[]);')
script(48,'LS_0207','doSentence(10,599,0);','doSentence(10,598,0);','startScript(203,[]);')
town=json.loads((root/'game/dialogues/vudu.json').read_bytes())
assert texts['035:LS#0210']==[town[f'streetClock{i}'] for i in range(4)]
assert texts['048:OC#0602']==[town[f'shoreCable{i}'] for i in range(2)]
for number,key in [(598,'shorePole'),(599,'shorePole'),(600,'shoreSign'),(606,'shoreHouse')]:
    assert texts[f'048:OC#{number:04}']==[town[key]]
