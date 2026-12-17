from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'research'))
from lotes import analyse, instructions, transition, only_stop

sample = 'header\n# nombre\n001D: loadRoomWithEgo(441,34,-1,-1);\n0025: halt();\n0026:'
assert transition(instructions(sample))==dict(sala_destino=34,entrada=441,posicion=None)
for extra in ['unless (Bit[1]) goto 0025;', 'startScript(1,[]);', 'opcode desconocido']:
    assert transition(instructions(sample.replace('001D:', '001A: '+extra+'\n001D:'))) is None
halt='header 07 00 00 00 45 58\n# sala / EX\n0000: halt();\n0001:'
assert only_stop(halt)
assert not only_stop(halt.replace('07','08'))
assert not only_stop(halt.replace('halt();','breakHere();'))
assert not only_stop(halt.replace('0001:', '0001: halt();'))
report=analyse()
totals=report['resumen']
assert totals['pendientes']==totals['con_logica_por_revisar']
assert len(report['sin_instrucciones'])==466 and len(report['solo_fin'])==31
assert totals['solo_recursos']==len(report['solo_recursos'])==10
assert '33/LS_0203' in report['solo_recursos'] and '44/EN' not in report['solo_recursos']
remaining=set(report['individuales']).union(*(g['bloques'] for g in report['familias']))
assert len(remaining)==totals['pendientes']
assert remaining.isdisjoint(report['sin_instrucciones']+report['solo_fin'])
assert not set(report['solo_fin']).intersection(report['sin_instrucciones'])
doors=report['transiciones']
assert all(d['entrada_catalogada'] for d in doors)
for d in doors:
    assert d['posicion'] is None or all(n>=0 for n in d['posicion'])
    assert d['sala']!=d['sala_destino']
assert any(d['sala_destino']==218 and d['archivo_destino']==58 for d in doors)
edges={(d['sala'],d['objeto']):(d['sala_destino'],d['entrada'],d['posicion']) for d in doors}
assert edges[34,440]==(36,474,None) and edges[36,474]==(34,440,None)
assert edges[85,868]==(38,496,[228,141])
assert edges[32,433]==(34,441,None)
print(len(edges),'transiciones contrastadas con el inventario de salas')
