"""Importación inicial de los textos de la carpa. El motor sólo usa circo.json."""
import json,re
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
(root/'game/dialogues/circo.json').write_text(json.dumps(lines,ensure_ascii=False,indent=2)+'\n','utf8')
