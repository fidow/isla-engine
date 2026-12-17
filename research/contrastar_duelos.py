"""Contrasta el vocabulario de los duelos con los guiones del material de referencia."""
import csv
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with (root/'research/cobertura.csv').open(encoding='utf8') as file:
    scripts = {row['bloque']: root/row['origen'] for row in csv.DictReader(file)
               if int(row['sala_de_archivo']) == 88}

def strings(script, slot):
    text = scripts[script].read_text('utf8')
    ids = re.findall(r'unless \(Local\[0\] == (\d+)\)', text)
    raw = re.findall(r'PutCodeInString\('+str(slot)+r',"([^"]*)"\)', text)
    assert list(map(int, ids)) == list(range(1, len(raw)+1))
    return [re.sub(r'\\x([a-fA-F0-9]{2})', lambda m: bytes.fromhex(m[1]).decode('cp850'), line)
            for line in raw]

data = json.loads((root/'game/duelos.json').read_bytes())
topics = 'saludo plumero portero aliento perro vomito carrera granjero cicatriz panales soplon inteligencia modales asiento palabras simios'.split()
def group(key):
    return [data['pairs'][topic][key][0] for topic in topics]

attacks = group('pirate')+group('master')+data['unresolvedMaster']
attacks += [row[0] for row in data['defaultAttacks']]+data['yieldAttack']
replies = group('reply')+[row[0] for row in data['defaultReplies']]+data['yieldReply']
for script, slot, expected, size in [('SC_0082',24,attacks,37),('SC_0083',25,replies,21)]:
    original = strings(script,slot)
    assert len(original) == len(expected) == size
    for index, (a,b) in enumerate(zip(original,expected),1):
        assert a == b,(script,index,a,b)
    print(script, len(original), 'frases verificadas')
