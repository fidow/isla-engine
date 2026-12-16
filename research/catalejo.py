"""Contrasta las vistas, el cambio de clase y los textos del catalejo."""
import csv
import json
import re
from pathlib import Path

root=Path(__file__).resolve().parents[1]
with (root/'research/cobertura.csv').open(encoding='utf8') as file:
    scripts={(int(r['sala_de_archivo']),r['bloque']):root/r['origen'] for r in csv.DictReader(file)}
scene=scripts[16,'SC_0154'].read_text('utf8')
obj=scripts[80,'OC_0843'].read_text('utf8')
assert re.findall(r'Var\[241\] == (\d+)\) goto',scene[scene.index('009E:'):])==list('1234567')
assert re.findall(r'walkActorToObject\(VAR_EGO,(\d+)\)',scene)==['248','123']
assert scene.count('Bit[436]')==3
assert 'setClass(843,[6,130])' in obj and obj.count('pickupObject(')==1
for room in (11,16):
    assert 'Var[242] = 154;' in scripts[room,'EN'].read_text('utf8')
    assert 'Var[242] = 0;' in scripts[room,'EX'].read_text('utf8')
original=json.loads((root/'research/textos.json').read_bytes())
edited=json.loads((root/'game/dialogues/playa.json').read_bytes())
turn=scripts[16,'LS_0200'].read_text('utf8')
assert 'Var[241] = 2;' in scripts[10,'SC_0001'].read_text('utf8')
assert 'animateCostume(11,Var[241]);' in scripts[16,'EN'].read_text('utf8')
assert 'Var[241] >= 7' in turn and 'Var[241] <= 1' in turn
assert turn.count('breakHere();')==6 and 'Var[241] += Local[0];' in turn
for side,deltas,verbs in ((248,['1','-1'],['7','6','9']),(249,['-1','1'],['6','7','9'])):
    art=scripts[16,f'OC_{side:04}'].read_text('utf8')
    assert re.findall(r'startScript\(200,\[(-?1)\]\)',art)==deltas
    assert re.findall(r'Var\[181\] = (\d+);',art)==verbs
assert edited['terraceLimit']==original['016:LS#0200'][0]
views='Ocean DebrisRight ShipRight Debris Ship DebrisLeft ShipLeft TreeRight Tree JungleTree Jungle Lookout'
assert [edited['scope'+name] for name in views.split()]==original['016:SC#0154']
lines=original['080:OC#0843']
assert [edited[k] for k in ('opticOpen','lensName','opticUse','opticLook','lensLook')]==[
    *lines[:3],lines[3]+lines[4],lines[5]]
print('OK catalejo, siete vistas, doce entradas de paisaje y cinco del objeto')
