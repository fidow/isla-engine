"""Contrasta los sorteos de los listados con los bloques físicos de los ocho discos."""
import argparse
import csv
import hashlib
import re
from collections import Counter
from pathlib import Path
from struct import pack

from bloques import index_disks, require, root

DRAW = re.compile(r'getRandomNr\(([^)]+)\)')
CALL = re.compile(r'\b(?:start|chain)Script\(([^,]+),')
ADDRESS = re.compile(r'^([0-9A-F]{4}):')


def variable(name):
    if name == 'VAR_RESULT':
        return b'\0\0'
    kind, index = re.fullmatch(r'(Var|Local)\[(\d+)\]', name).groups()
    return pack('<H', int(index) + (0x4000 if kind == 'Local' else 0))


def opcode(target, limit):
    if limit.isdecimal():
        return b'\x16' + variable(target) + bytes([int(limit)])
    return b'\x96' + variable(target) + variable(limit)


def inventory():
    records = index_disks(root / 'MONKEY')
    blocks = {}
    with (root / 'research/cobertura.csv').open(encoding='utf8') as stream:
        for record in csv.DictReader(stream):
            key = int(record['sala_de_archivo']), record['bloque']
            data = (root / record['origen']).read_bytes()
            require(hashlib.sha256(data).hexdigest() == record['sha256'], key)
            require(key not in blocks, key)
            blocks[key] = data.decode('utf8').splitlines()
    require(len(blocks) == 1649, len(blocks))
    draws = []
    for key, lines in blocks.items():
        disk, offset, raw = records[key]
        # Los objetos usan posiciones desde el principio de OC.
        base = 0 if key[1].startswith('OC_') else len(bytes.fromhex(lines[0][7:]))
        instructions = [(int(m[1], 16), line) for line in lines if (m := ADDRESS.match(line))]
        found = 0
        for (start, line), (end, _) in zip(instructions, instructions[1:]):
            cursor = base + start
            for limit in DRAW.findall(line):
                expr = line[6:].startswith('Exprmode ')
                target = 'VAR_RESULT' if expr else line[6:].split(' = ')[0]
                pattern = opcode(target, limit)
                if expr:
                    # 06 introduce una subexpresión que escribe en VAR_RESULT.
                    pos = raw.find(b'\x06' + pattern, cursor, base + end) + 1
                    require(pos > cursor, (key, line, limit))
                else:
                    pos = cursor
                    require(raw[pos:base+end] == pattern, (key, line, limit))
                draws.append((*key, f'{start:04X}', f'{pos-base:04X}', target, limit,
                              disk, offset + pos))
                cursor = pos + len(pattern)
                found += 1
        require(found == sum(line.count('getRandomNr(') for line in lines), key)
    return blocks, draws


def calls(blocks, room):
    globals_ = {int(name[3:]): (n, name) for n, name in blocks if name.startswith('SC_')}
    pending = [(n, name) for n, name in blocks if n == room and not name.startswith('SC_')]
    visited = set()
    while pending:
        key = pending.pop()
        if key in visited:
            continue
        visited.add(key)
        for line in blocks[key]:
            for number in CALL.findall(line):
                require(number.isdecimal(), (key, line))
                index = int(number)
                target = globals_[index] if index < 200 else (room, f'LS_{index:04}')
                pending.append(target)
    return visited


def compare(draws, executable):
    import subprocess
    from reloj_mirador import DS, message_clock

    def address(name):
        index = int.from_bytes(variable(name), 'little')
        return 0x6240 + 2*(index-0x4000) if index >= 0x4000 else 0x7730 + 2*index

    cpu, records, run, word, _ = message_clock()
    run(0xe4a, 0xe62)
    requests, expected = [], []
    for row in draws:
        room, block, _, _, target, limit, _, offset = row
        _, base, raw = records[room, block]
        size = len(opcode(target, limit))
        cpu.mem_write(0x40000, raw[offset-base:offset-base+size])
        # En las variantes indirectas se controla la entrada del operador.
        for maximum in ([int(limit)] if limit.isdecimal() else [0, 1, 4, 232, 255]):
            if not limit.isdecimal():
                cpu.mem_write(DS+address(limit), pack('<H', maximum))
            cpu.mem_write(DS+0x6f5a, pack('<HH', 0, 0x4000))
            run(0x64fe, 0x652a)
            require(word(0x6f5a) == size, row)
            state = tuple(int.from_bytes(cpu.mem_read(DS+a, 4), 'little')
                          for a in (0x544c, 0x5564))
            requests.append(str(maximum+1))
            expected.append((row, (word(address(target)), *state)))
    output = subprocess.check_output([executable], input=' '.join(requests), text=True)
    for (row, result), line in zip(expected, output.splitlines(), strict=True):
        require(tuple(map(int, line.split())) == result, (row, result, line))
    print(f'{len(expected)} resultados y pares de registros coinciden con DOS')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--csv', type=Path)
    parser.add_argument('--comparar', type=Path)
    args = parser.parse_args()
    blocks, draws = inventory()
    counts = Counter((room, name) for room, name, *_ in draws)
    require((len(draws), len(counts)) == (333, 134), counts)
    print(f'{len(draws)} sorteos en {len(counts)} bloques')
    expected = {(39, 'EN'): 1, (39, 'LS_0200'): 4, (39, 'LS_0201'): 4,
                (39, 'LS_0204'): 1, (39, 'LS_0206'): 2}
    for room in (39, 65):
        scope = calls(blocks, room)
        local = {k: counts[k] for k in sorted(scope) if counts[k]}
        require(local == (expected if room == 39 else {}), (room, local))
        print(f'Sala {room}, {sum(local.values())} sorteos, globales',
              sorted(name for _, name in scope if name.startswith('SC_')))
    if args.comparar:
        compare(draws, args.comparar)
    if args.csv:
        with args.csv.open('w', encoding='utf8', newline='') as stream:
            out = csv.writer(stream)
            out.writerow(('sala_de_archivo', 'bloque', 'sentencia_hex', 'opcode_hex',
                          'destino', 'maximo_inclusivo', 'disco', 'posicion_en_disco'))
            out.writerows(draws)


if __name__ == '__main__':
    main()
