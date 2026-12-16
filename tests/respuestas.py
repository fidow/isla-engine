"""Contrasta respuestas simples y descarta rutas con acciones adicionales."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'))
from respuestas import audit,direct

header=bytearray(19)
header[4:6]=b'OC'
header.extend([9,26,0,0,65,66,0])
sample=['header '+header.hex(),'# objeto','001A: printEgo([Text("Uno" + wait() + "Dos")]);','0030: halt();']
assert list(direct(sample))==[(9,26,('Uno','Dos'))]
for action in ['0025: breakHere();','instrucción sin reconocer','0025: goto 0030;']:
    assert not list(direct([*sample[:-1],action,sample[-1]]))
assert not list(direct([*sample[:2],sample[2].replace('"Dos"','Var[0]'),sample[3]]))
rows=audit()
expected={(98,1):'emptyBarrelsOpen',(98,9):'emptyBarrelsLook',
          (106,1):'rustedChestsOpen',(106,9):'rustedChestsLook',
          (108,1):'wineOpen',(108,2):'wineClose',(108,9):'wineLook'}
for (obj,verb),key in expected.items():
    matches=[r for r in rows if (r['sala'],r['objeto'],r['verbo'])==(8,obj,verb)]
    assert len(matches)==1 and 'camarote.'+key in matches[0]['claves'],(obj,verb,key)
for number in range(1,4):
    entries=[r for r in rows if (r['sala'],r['objeto'])==(83,858+number)]
    assert [(r['verbo'],r['inicio']) for r in entries]==[(v,'002E') for v in (1,8,9)]
    assert all(f'zarpar.leaflet{number}' in r['claves'] for r in entries)
print('OK siete entradas de bodega, nueve de folletos y exclusión de instrucciones adicionales')
