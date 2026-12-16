"""Relaciona llamadas de audio con las partituras AD y sus ubicaciones originales."""
from pathlib import Path
import csv, json, re, sys

base=Path(__file__).resolve().parent
root=base.parent
with (base/'cobertura.csv').open(encoding='utf8') as src:
    blocks={(int(r['sala_de_archivo']),r['bloque']):(root/r['origen']).read_text('latin1')
            for r in csv.DictReader(src)}
setup=blocks[10,'SC_0001']
setup=setup[setup.index('0485:'):setup.index('04E4:')]
tracks={int(k):int(v) for k,v in re.findall(r'Var\[(\d+)\] = (\d+);',setup)}
songs={int(p.stem) for p in (root/'assets/music').glob('*.json')}
assert set(tracks.values()) == songs-{53}
calls=[]
for (room,name),source in blocks.items():
    for m in re.finditer(r'^([0-9A-F]+): (startSound|stopSound)\((?:Var\[(\d+)\]|(\d+))\);',source,re.M):
        offset,action,key,literal=m.groups()
        song=tracks.get(int(key)) if key else int(literal)
        if song in songs:
            calls.append(dict(sala=room,bloque=name,posicion=offset,accion=action,
                              variable=int(key) if key else None,partitura=song))
# Cruzar los enlaces nuevos con la rama del controlador elegida, sin reproducir scripts.
generator=(root/'tools/recursos.py').read_text('utf8')
for room,block,offset,key,name in [
    (97,'SC_0119','0015',82,'voyageTitleMusic'),
    (19,'LS_0200','0009',77,'crewMusic'),
    (58,'EN','004E',86,'forestMusic'),
    (34,'LS_0202','0013',93,'trailMusic'),
    (83,'SC_0140','0000',96,'endingMusic'),
    (83,'SC_0140','000E',97,'creditsMusic'),
    (83,'LS_0203','071E',97,'creditsMusic'),
    (29,'LS_0200','0021',94,'mysteryMusic'),
    (14,'SC_0105','00E1',94,'mysteryMusic'),
    (14,'SC_0105','0234',94,'mysteryMusic')]:
    assert dict(sala=room,bloque=block,posicion=offset,accion='startSound',
                variable=key,partitura=tracks[key]) in calls
    assert f"music('{tracks[key]:04d}','{name}')" in generator
assert tracks[93] == 114 and json.loads((root/'assets/music/0114.json').read_bytes())['loop']
assert {(c['sala'],c['bloque'],c['posicion']) for c in calls
        if c['variable']==93 and c['accion']=='stopSound'} == {
    (30,'EN','0075'), (30,'SC_0064','0360'), (34,'EX','001C'),
    (34,'LS_0201','001B'), (61,'SC_0121','0005')}
for key,offset,loop in [(96,'0002',False),(97,'0005',True)]:
    assert dict(sala=33,bloque='EX',posicion=offset,accion='stopSound',
                variable=key,partitura=tracks[key]) in calls
    score=json.loads((root/f'assets/music/{tracks[key]:04d}.json').read_text('utf8'))
    assert score['loop'] is loop
for room,block in [(29,'EX'),(14,'OC_0184')]:
    assert any(c['sala']==room and c['bloque']==block and c['accion']=='stopSound'
               and c['variable']==94 for c in calls)
report=base/'temas.json'
result=json.dumps(dict(variables=tracks,llamadas=calls),indent=2)+'\n'
if '--check' in sys.argv:
    assert report.read_text('utf8')==result
else:
    report.write_text(result,encoding='utf8')
print(len(calls),'llamadas directas con partitura identificada,',len(set(c['partitura'] for c in calls)),'temas')
