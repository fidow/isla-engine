"""Cruza los 939 objetos, sus puntos de entrada y el panel C++ con el inventario de salas."""
from pathlib import Path
import json,re
base=Path(__file__).resolve().parents[1]
table=json.loads((base/'research/objetos.json').read_text('utf8'))
objects={o['objeto']:o for o in table['objetos']}
assert len(objects)==len(table['objetos'])==939
seen=set()
for path in (base/'game/rooms').glob('????.json'):
    if not path.stem.isdigit():continue
    for o in json.loads(path.read_bytes())['objects']:
        key=o['id']
        assert key not in seen
        seen.add(key)
        assert objects[key]['sala']==int(path.stem)
        assert objects[key]['nombre']==o['name'].replace('\x0f','™')
assert seen==set(objects)
cpp=(base/'engine/inventory/actions.hpp').read_text('utf8')
buttons=re.findall(r'''\{Verb::\w+,U"([^"]+)",'(\w)'\}''',cpp)
assert len(buttons)==len(table['verbos'])==12
for i,(title,key) in enumerate(buttons):
    assert dict(nombre=title,tecla=key,posicion=[[2,48,100][i//4],153+9*(i%4)]) in table['verbos'].values()
calls=table['aperturas_y_cierres']
assert len(calls)==117
for c in calls:
    if isinstance(c['objeto'],int):assert c['objeto'] in objects
    if isinstance(c['pareja'],int):assert c['pareja'] in objects
for a,b in [(322,437),(323,894),(381,452),(401,446),(473,633),(477,596),(303,314)]:
    for source,target in ((a,b),(b,a)):
        assert {c['accion'] for c in calls if c['objeto']==source and c['pareja']==target}=={'Abrir','Cerrar'}
empty={f"{o['sala']}/OC_{o['objeto']:04d}" for o in objects.values() if not o['acciones']}
assert empty==set(json.loads((base/'research/lotes.json').read_bytes())['sin_instrucciones'])
print(len(seen),'objetos,',len(empty),'sin entrada local,',len(buttons),'verbos y',len(calls),'llamadas')
