"""Compara el diálogo editable de Bob con LS 204 y sus verbos con SC 14 y 32."""
import csv
import json
import re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
with (root/'research/cobertura.csv').open(encoding='utf8') as file:
    sources = {(int(r['sala_de_archivo']), r['bloque']): root/r['origen']
               for r in csv.DictReader(file)}

def script(room, key):
    return sources[room, key].read_text('utf8')

bob = script(70, 'LS_0204')
reset = script(10, 'SC_0032')
inputs = script(10, 'SC_0014')
lines = json.loads((root/'game/dialogues/playa.json').read_text('utf8'))

def letter(match):
    code = int(match[1], 16)
    return '™' if code == 15 else bytes([code]).decode('cp850')

verbs = {}
texts = {}
for line in bob.splitlines():
    offset = line[:4]
    assignment = re.search(r'Exprmode Var\[100\] = \(\(120 \+ (\d+)\) - 1\)', line)
    if assignment:
        verb = 119 + int(assignment[1])
    if 'VerbOps(' in line:
        verbs[offset] = verb
    if 'Text(' in line:
        texts[offset] = [re.sub(r'\\x([0-9A-Fa-f]{2})', letter, part).replace("^", "…")
                         for part in re.findall(r'"([^"]*)"', line)]
        assert lines['returnGhost'+offset] == texts[offset], (offset, texts[offset], lines['returnGhost'+offset])

assert 'Local[0] = 120;' in reset and 'VerbOps(Local[0],[Off()]);' in reset
assert 'setVarRange(Var[249],9,[0,0,0,0,0,0,0,0,0]);' in reset
assert 'unless (Var[249 + Local[6]] == 1)' in inputs
assert 'Exprmode Local[1] = (120 + Local[6]);' in inputs
assert 'Var[193] = Local[1];' in inputs
assert {k:v for k,v in verbs.items() if k<'0336'} == {'0076':120,'00BD':121,'0125':122,'017F':123}
assert {k:v for k,v in verbs.items() if k>'06BD'} == {'06D9':120,'0715':121,'075C':123,'07B8':124,'0825':122}
assert '06C0: unless (!Bit[441]) goto 074D;' in bob
assert '06C5: unless (!Bit[440]) goto 0706;' in bob
assert '0946: unless (!Bit[440]) goto 0993;' in bob
assert '0797: Exprmode Var[100] = (4 - 1);' in bob
assert bob.count('Var[249 + Var[100]] = 1;') == 1
assert [k for k,v in verbs.items() if v==124] == ['07B8']
print(f'{len(texts)} intervenciones y {len(verbs)} opciones contrastadas con LS 204.')
