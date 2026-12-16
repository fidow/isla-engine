"""Importación inicial de los textos de la carpa. El motor sólo usa circo.json."""
import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
catalog=json.loads((root/'research/textos.json').read_text('utf8'))
lines={}
def group(key,first,last=None,script=207):
    entries=catalog[f'051:LS#{script:04}']
    for i in range(first,(first if last is None else last)+1):
        name=key if last is None else key+str(i-first+1)
        lines[name]=[re.sub(r' *\{espacio\} *',' ',p).replace('{numero_100}','{pago}') for p in entries[i]]
group('discussion',0,9)
group('attention',10,14)
group('welcome',15,16)
group('pitch',17,43)
for i,name in enumerate('accept price refuse payment offer deal decline helmet noHelmet haveHelmet'.split(),45):
    group(name,i)
group('request',55,59)
group('need',60,64)
group('follow',66,67)
group('ready',68,70)
group('relief',72,73)
group('question',74,75)
group('dazed',76,77)
group('answer',78,79)
group('reward',80,83)
group('valid',1,script=200)
group('invalid',2,script=200)
group('echo',0,1,202)
group('argument',0,22,205)
group('farewell',0,9,206)
output=root/'game/dialogues/circo.json'
if '--check' in sys.argv:
    if json.loads(output.read_bytes())!=lines:
        raise SystemExit('Los diálogos difieren de la extracción de la carpa')
    room=root/'src/salas/DISK_0005/LE/LF_0051/RO'
    def script(number):
        listing=(room/f'LS_{number:04}.sc').read_text('utf8')
        return dict(re.findall(r'^([0-9A-F]{4}): (.+)$',listing,re.M))
    give=script(200)
    assert give['0021']=='walkActorTo(VAR_EGO,243,135);'
    assert give['0028']=='WaitForActor(VAR_EGO);'
    assert give['0032']=='unless (Var[108] == 333) goto 0090;'
    assert give['0090'].startswith('print(Local[3],')
    assert give['0052']=='delay(30);' and give['0056'].startswith('print(4,')
    assert give['0076']=='WaitForMessage();'
    costume=json.loads((root/'assets/animations/0040.json').read_bytes())['actions']
    for action,offset in [(6,0x49),(7,0x78)]:
        assert give[f'{offset:04X}']==f'animateCostume(VAR_EGO,{action});'
        assert all(give[f'{offset+i:04X}']=='breakHere();' for i in range(4,9))
        track=costume[str(4*action+2)]['0']
        assert not track['loop'] and track['frames']==list(range(5))[::1 if action==6 else -1]
    actors=script(204)
    assert actors['005D']=='putActor(3,100,110);' and actors['0066']=='putActor(4,115,110);'
    print('OK diálogos, actores y prueba de la cacerola')
else:
    output.write_text(json.dumps(lines,ensure_ascii=False,indent=2)+'\n','utf8')
