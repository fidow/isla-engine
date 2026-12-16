"""Contrasta candidatos de navegación con los puntos de entrada y sus llamadas."""
from pathlib import Path
import json,re,sys
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root/'research'))
from rutas import analyse,load

data=analyse()
assert data==json.loads((root/'research/rutas.json').read_bytes())
routes=data['rutas']
src=load()
def path(oid,verb):
    return [r for r in routes if (r['objeto'],r['verbo'])==(oid,verb)]
for r in routes:
    nodes=[p.split('@') for p in r['ruta']]
    assert nodes[0][0]==f"OC_{r['objeto']:04}"
    for i,(name,offset) in enumerate(nodes):
        script=src[r['archivo'],name]
        line=next(s for s in script.splitlines() if s.startswith(offset+':'))
        if i+1==len(nodes):
            assert f"loadRoomWithEgo({r['entrada']},{r['destino']}," in line
        else:
            target=nodes[i+1][0]
            prefix='startObject' if target.startswith('OC_') else '(?:startScript|chainScript)'
            assert re.search(prefix+r'\('+str(int(target[3:]))+',',line)
for oid,to,entry in [(185,16,247),(246,11,122)]:
    for verb in (8,10):
        candidate,=path(oid,verb)
        assert candidate['retorno_por_la_misma_entrada']
        assert (candidate['destino'],candidate['entrada'])==(to,entry)
        assert len(candidate['ruta'])==2
        reverse,=path(entry,10)
        assert reverse['entrada']==oid and reverse['destino']==candidate['archivo']
    assert not path(oid,9)
assert {r['destino'] for r in path(507,10)}=={65,70}
assert path(864,10)[0]['ruta']==['OC_0864@001C','OC_0865@001D']
print(data['resumen'])
