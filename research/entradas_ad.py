"""Censo de llamadas AD de efectos, incluidos controles ligados a trajes."""
from collections import defaultdict
from pathlib import Path
import csv
import json
import re
from argparse import ArgumentParser

from bloques import index_disks, require
from audio_ad import numbers

ROOT = Path(__file__).resolve().parents[1]
# Valores posibles de las llamadas indirectas. Local[4] controla tanto la
# asignación al traje como la variante directa fuera del plano.
INDIRECT = {
    (88, 'SC_0098', 'Var[100]'): (38, 39, 40, 41),
    (53, 'LS_0208', 'Local[2]'): (24, 25, 13, 8, 33, 34, 26, 27),
    (75, 'LS_0205', 'Local[0]'): (54, 55, 56),
    (78, 'SC_0159', 'Local[4]'): (17, 18, 19, 20),
}


def score_calls(records):
    # La tabla de temas y las 73 llamadas de inicio o parada se validan
    # también en los discos. Los listados se cotejan en temas.py.
    data = json.loads((ROOT/'research/temas.json').read_bytes())
    mapping = {int(k): v for k, v in data['variables'].items()}
    code = records[10, 'SC_0001'][2][6:]
    for offset in range(0x485, 0x4e4, 5):
        number = code[offset + 1]
        require(code[offset:offset+5] == bytes([0x1a, number, 0, mapping[number], 0]), offset)
    calls = data['llamadas']
    require(len(calls) == 73 and len(mapping) == 19, 'referencias de música')
    for call in calls:
        room, name = call['sala'], call['bloque']
        pc = int(call['posicion'], 16)
        start = pc + (0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6)
        action = {'startSound': 0x1c, 'stopSound': 0x3c}[call['accion']]
        song = call['partitura']
        variable = call['variable']
        if variable is None:
            op = bytes([action, song])
        else:
            require(mapping[variable] == song, call)
            op = bytes([action | 128, variable, 0])
        require(records[room, name][2][start:].startswith(op), call)


def controls():
    records = index_disks(ROOT/'MONKEY')
    score_calls(records)
    for room, script, pc, n in [(81, 'SC_0089', 0xec4, 14), (14, 'SC_0105', 0x30, 66)]:
        require(records[room, script][2][6+pc:8+pc] == bytes([0x3c,n]), (room, n))
    ids = set(numbers())
    refs = defaultdict(list)
    with (ROOT/'research/cobertura.csv').open(encoding='utf-8') as file:
        blocks = list(csv.DictReader(file))
    for block in blocks:
        room, name = int(block['sala_de_archivo']), block['bloque']
        text = (ROOT/block['origen']).read_text('latin1')
        for line in text.splitlines():
            for m in re.finditer(r'\b(startSound|Sound)\(([^)]+)\)', line):
                action, source = m.groups()
                if source.isdigit():
                    chosen = (int(source),)
                    if source in ('0','53'):
                        continue
                elif source.startswith('Var[') and (75 <= int(source[4:-1]) <= 97 or source == 'Var[163]'):
                    continue  # Música, incluidas las dos elecciones del cartel.
                else:
                    chosen = INDIRECT[room, name, source]
                pc = int(line[:4], 16)
                at = pc + (0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6)
                code = records[room, name][2][at:]
                if source.isdigit():
                    word = bytes([int(source)])
                else:
                    word = (int(source.split('[')[1][:-1]) + (0x4000 if source.startswith('Local') else 0)).to_bytes(2,'little')
                if action == 'startSound':
                    prefix = b'\x1c' if source.isdigit() else b'\x9c'
                    require(code.startswith(prefix+word), (room, name, line))
                else:
                    prefix = b'\x05' if source.isdigit() else b'\x85'
                    require(code[0] in (0x13, 0x93) and prefix+word in code[:48], (room,name,line))
                for n in chosen:
                    require(n in ids, n)
                    refs[n].append(f'{room}/{name}/{pc:04X}'+(' A' if action == 'Sound' else ''))
    sources = defaultdict(list)
    for path in sorted((ROOT/'game').rglob('*.hpp')):
        for n in set(int(v) for v in re.findall(r'\beffect(\d{4})\b', path.read_text('utf-8'))):
            sources[n].append(path.relative_to(ROOT).as_posix())
    require(ids-set(refs) == {1,14,57,66}, sorted(ids-set(refs)))
    require(ids-set(sources) == {1,14,57,66,68,71}, sorted(ids-set(sources)))
    return sorted(ids), refs, sources


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--check', action='store_true')
    args = parser.parse_args()
    ids, refs, sources = controls()
    rows = [['AD', 'sala/bloque/PC (A = asignación al actor)', 'cabeceras con referencia directa']]
    rows.extend([[str(n), ' '.join(refs[n]), ' '.join(sources[n])] for n in ids])
    path = ROOT/'research/fidelidad/eventos.csv'
    if args.check:
        with path.open(encoding='utf-8', newline='') as source:
            require(list(csv.reader(source)) == rows, 'referencias de eventos AD')
    else:
        with path.open('w', encoding='utf-8', newline='') as dest:
            csv.writer(dest, lineterminator='\n').writerows(rows)
    print(len(ids), 'efectos,', sum(bool(refs[n]) for n in ids), 'con llamada o asignación en los guiones,',
          sum(bool(sources[n]) for n in ids), 'con referencia en el juego')


if __name__ == '__main__':
    main()
