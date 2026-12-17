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
