from pathlib import Path
import json,re,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'research'))
from conexiones import reachable,load
data=json.loads((root/'research/conexiones.json').read_bytes())
source=load()
assert len(data)==sum(len(re.findall(r'(?<!\.)\bloadRoom(?:WithEgo)?\(',s)) for s in source.values())==296
assert len({(d['archivo'],d['bloque'],d['posicion']) for d in data})==len(data)
assert len([d for d in data if isinstance(d.get('entrada'),int)])==156
assert {d['bloque'] for d in data if isinstance(d['destino'],str)}=={'SC_0118','SC_0125','SC_0106'}
assert all(d['acciones_posibles'] for d in data if 'objeto' in d)
assert sum(d.get('directo',False) for d in data)==26
for door,target in [(437,322),(322,437)]:
    rows=[d for d in data if d.get('objeto')==door and d.get('entrada')==target]
    assert len(rows)==1 and rows[0]['acciones_posibles']==['Ir a'] and not rows[0]['directo']
assert next(d for d in data if d.get('objeto')==771)['acciones_posibles']==['Usar','Ir a']
woods=json.loads((root/'game/rooms/bosque.json').read_bytes())
paths={666:'fondo',668:'derecha',669:'izquierda'}
routes={(e['origen'],paths[e['objeto']]):(e['destino'],e['entrada'],e['caminar'] or [-1,-1])
        for e in data if e['archivo']==58}
assert len(routes)==47
assert routes=={(int(s),side):(link['room'],link['entry'],link['walk'])
                for s,room in woods.items() for side,link in room['paths'].items()}
assert reachable({'0000':'unless (x) goto 0008;','0004':'goto 0000;','0006':'halt();','0008':'halt();'},'0000')=={'0000','0004','0008'}
print('OK 296 cambios, 26 salidas directas, 47 caminos y 3 destinos dinámicos')
