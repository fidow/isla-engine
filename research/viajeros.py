"""Coteja los nombres del mapa y la conversación de los viajeros con los guiones españoles."""
import ast
import csv
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
with (root/'research/cobertura.csv').open(encoding='utf8') as file:
    files = {(int(row['sala_de_archivo']),row['bloque']):root/row['origen']
             for row in csv.DictReader(file)}
lines = json.loads((root/'game/dialogues/esgrima.json').read_bytes())

def compare(room, block, marker, keys):
    script = files[room, block].read_text('utf8')
    entries = [line for line in script.splitlines() if marker in line]
    assert len(entries)==len(keys), (room,block,len(entries))
    for key, entry in zip(keys,entries):
        pages = [ast.literal_eval('b'+quoted).decode('cp850')
                 for quoted in re.findall(r'"[^"]*"',entry)]
        assert pages==lines[key], (key,entry[:4],pages,lines[key])
    print(room,block,len(keys),'intervenciones verificadas')
    return script

def ordered(block,*tokens):
    script=files[85,block].read_text('utf8')
    pos=0
    for token in tokens:
        pos=script.index(token,pos)+len(token)

ordered('EN','startSound(Var[89])','startScript(24,[])','Var[354] = VAR_EGO','delay(120)','Var[354] = 0')
ordered('EX','Var[354] = 0','Costume(1),WalkSpeed(8,2)','stopScript(24)','SetScreen(0,144)',
        'putActorInRoom(8,0)','putActorInRoom(9,0)','putActorInRoom(10,0)','stopSound(Var[89])')
ordered('SC_0111','loadRoom(49)','startScript(70,','putActorInRoom(VAR_EGO,85)','actorFollowCamera(VAR_EGO)')
route = compare(85,'LS_0202','Name(',['dirty','smelly','bloody','ugly'])
talk = compare(49,'LS_0200','Text(',[
    'gutter','risk','leaveRoad','important','night','speech','roads','challenge','coins','sorry',
    'hope','pirateTalk','tired','spare','mints','obvious','liar','never','apprentice','lastCoin'])
assert re.findall(r'Local\[3\] = (\d+);',route)==['868','866','867','865']
assert re.findall(r'Local\[4\] = (\d+);',route)==['0','868','866','867','865','871']
assert re.findall(r'Palette\(4,(\d+)\)',route)==['3','9','12','14']
for condition in ('Bit[19]','Var[194] < 2','VAR_RESULT != 1','Bit[420]'):
    assert f'unless ({condition})' in talk
assert '02B0: VAR_RESULT = getObjectOwner(409);' in talk
assert '0545: startObject(497,250,[2,0]);' in talk
assert '((Var[194] + Local[0]) - Local[1])' in files[38,'OC_0497'].read_text('utf8')
print('Destinos, colores y préstamo de dos doblones verificados')
