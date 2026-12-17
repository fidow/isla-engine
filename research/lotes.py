"""Agrupa formas de scripts y extrae transiciones simples fuera del motor."""
from collections import defaultdict
from pathlib import Path
import csv, hashlib, json, re, sys

from bloques import DATA, STOP, CACHE

base = Path(__file__).resolve().parent
pending = 'sin revisar'

def instructions(text):
    # Conservar una línea desconocida impide tomar una rama compleja por una puerta simple.
    return tuple(s for line in text.splitlines()[2:]
                 if (s := re.sub(r'^[\dA-F]{4}:\s*', '', line).strip()))

def only_stop(text):
    rows=text.splitlines()
    if len(rows)!=4 or rows[2] not in ('0000: halt();','0000: stopObjectCode();') or rows[3]!='0001:':
        return False
    if not rows[0].startswith('header '):return False
    header=bytes.fromhex(rows[0][7:])
    kind=header[4:6]
    return (kind in (b'SC',b'LS',b'EN',b'EX') and len(header)==(7 if kind==b'LS' else 6)
            and int.from_bytes(header[:4],'little')==len(header)+1)

def shape(code):
    return tuple(re.sub(r'"(?:\\.|[^"\\])*"|(?<!\w)\d[\dA-F]*\b', '?', line)
                 for line in code)

def transition(code):
    if len(code) != 2 or code[1] != 'halt();':
        return None
    match = re.fullmatch(r'loadRoomWithEgo\((\d+),(\d+),(-?\d+),(-?\d+)\);', code[0])
    if not match:
        return None
    entry, room, x, y = map(int, match.groups())
    return dict(sala_destino=room, entrada=entry, posicion=None if (x,y)==(-1,-1) else [x,y])

def analyse():
    with (base/'cobertura.csv').open(encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    keys = {(int(r['sala_de_archivo']),r['bloque']) for r in rows}
    families = defaultdict(list)
    empty, doors, stops, resources = [], [], [], []
    for r in rows:
        path = base.parent/r['origen']
        source = path.read_bytes()
        if hashlib.sha256(source).hexdigest() != r['sha256']:
            raise ValueError(f'Inventario desactualizado en {path}')
        code = instructions(source.decode('latin1'))
        room = int(r['sala_de_archivo'])
        name = r['bloque']
        ref = f'{room}/{name}'
        state=r['estado']
        if state==STOP:
            if not only_stop(source.decode('latin1')):raise ValueError(ref)
            stops.append(ref)
        elif state==CACHE:
            if code and code[0].startswith('VAR_RESULT = isScriptRunning('):
                end=f'{14+3*(len(code)-4):04X}'
                if (not re.fullmatch(r'VAR_RESULT = isScriptRunning\([0-9]+\);',code[0])
                    or code[1:3]!=tuple(f'unless ({var}) goto {end};' for var in ('VAR_RESULT','VAR_FIXEDDISK'))):
                    raise ValueError(ref)
                code=code[3:]
            if len(code)<2 or code[-1] not in ('halt();','stopObjectCode();') or not all(
                re.fullmatch(r'Resource[.](?:load|lock|unlock)(?:Costume|Script|Room|Sound)[(][0-9]+[)];',s)
                for s in code[:-1]):raise ValueError(ref)
            resources.append(ref)
        elif state==DATA:
            if code or not name.startswith('OC_'):raise ValueError(ref)
            empty.append(ref)
        elif state in (pending,'parcial'):
            if not code or only_stop(source.decode('latin1')):raise ValueError(ref)
            if state==pending:families[shape(code)].append(ref)
        else:
            raise ValueError(f'Estado desconocido en {ref}: {state}')
        edge = transition(code)
        if edge and name.startswith('OC_'):
            # Las veinte variantes del bosque comparten los objetos de LF_0058.
            dest = edge['sala_destino']
            archive = 58 if 201 <= dest <= 220 else dest
            target = archive, 'OC_%04d' % edge['entrada']
            doors.append(dict(sala=room, objeto=int(name[3:]), estado=r['estado'],
                              **edge, archivo_destino=archive, entrada_catalogada=target in keys))
    groups = sorted((dict(forma=k,bloques=v) for k,v in families.items() if len(v)>1),
                    key=lambda g:-len(g['bloques']))
    repeated = sum(len(g['bloques']) for g in groups)
    individual = [v[0] for v in families.values() if len(v)==1]
    unique = len(individual)
    partial=sum(r['estado']=='parcial' for r in rows)
    logical=len(rows)-len(empty)-len(stops)
    totals = dict(listados=len(rows), con_logica=logical, parciales=partial, solo_recursos=len(resources),
                  pendientes=sum(r['estado']==pending for r in rows),
                  sin_instrucciones=len(empty), solo_fin=len(stops), con_logica_por_revisar=repeated+unique,
                  formas_repetidas=len(groups),
                  bloques_agrupados=repeated, forma_unica=unique,
                  transiciones_directas=len(doors),
                  transiciones_pendientes=sum(d['estado']==pending for d in doors))
    assert totals['pendientes']==repeated+unique
    assert partial+len(resources)+totals['pendientes']==logical
    return dict(resumen=totals,solo_recursos=resources,transiciones=doors,familias=groups,individuales=individual,sin_instrucciones=empty,solo_fin=stops)

def report(check):
    data = analyse()
    report = base/'lotes.json'
    result = json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    if check:
        if result != report.read_text('utf8'):
            raise SystemExit('Los lotes han cambiado')
    else:
        report.write_text(result,encoding='utf8',newline='')
    print(data['resumen'])
    totals=data['resumen']
    for label,count,total in [
        ('Listados con alguna revisión',totals['listados']-totals['pendientes'],totals['listados']),
        ('Bloques con instrucciones y asociación parcial',totals['parciales'],totals['con_logica']),
        ('Datos o terminaciones verificados',totals['sin_instrucciones']+totals['solo_fin'],totals['listados'])
    ]:
        print(f'{label}  {count}/{total}  {100*count/total:.2f} %')
    print('La equivalencia funcional total no se ha medido.')
    print('Entradas sin OC local:', [d for d in data['transiciones'] if not d['entrada_catalogada']])

if __name__ == '__main__':
    report('--check' in sys.argv)
