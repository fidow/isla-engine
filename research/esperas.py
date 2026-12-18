"""Coteja los delay(N) literales de cobertura.csv con la copia original.

Es un recuento estático de instrucciones, no de ejecuciones ni de segundos.
No incluye delayVariable, esperas de actor o mensaje, ni busca bytes 2E en
datos sin desensamblar. Una rama omitida puede contener pausas verificadas.
"""
import csv
import re
from collections import Counter
from hashlib import sha256
from pathlib import Path

from bloques import index_disks, require


ROOT = Path(__file__).resolve().parents[1]
# EN/EX/SC cuentan desde el final de la cabecera. LS omite además su número.
# En OC las direcciones de los verbos ya cuentan desde el inicio del bloque.
BASE = {'EN': 6, 'EX': 6, 'LS': 7, 'SC': 6, 'OC': 0}
LITERAL = re.compile(rb'([0-9A-Fa-f]+):\s+delay\((\d+)\);')


def inventory(records):
    scripts = {}
    with (ROOT / 'research/cobertura.csv').open(encoding='utf-8-sig', newline='') as stream:
        for row in csv.DictReader(stream):
            key = int(row['sala_de_archivo']), row['bloque']
            require(key not in scripts, ('duplicado', key))
            disk, pos, block = records[key]
            base = BASE[key[1][:2]]
            source = (ROOT / row['origen']).read_bytes()
            # El listado puede estar extraído con CRLF y versionado con LF.
            lf = source.replace(b'\r\n', b'\n')
            require(any(sha256(data).hexdigest() == row['sha256']
                        for data in (lf, lf.replace(b'\n', b'\r\n'))), ('listado', key))
            pauses = {}
            for line in source.splitlines():
                if b'delay(' not in line:
                    continue
                match = LITERAL.fullmatch(line)
                require(match, (key, line))
                offset, ticks = int(match[1], 16), int(match[2])
                require(offset not in pauses, (key, offset))
                address = base + offset
                require(block[address:address+4] == b'\x2e' + ticks.to_bytes(3, 'little'),
                        (key, line, disk, pos + address))
                pauses[offset] = ticks
            scripts[key] = pauses
    return scripts


def opening(records, scripts):
    watch = 38, 'LS_0203'
    title = 96, 'LS_0200'
    for key in (watch, title):
        labels = [f'{pc:04X} delay({n})' for pc, n in scripts[key].items()]
        print(*key, ', '.join(labels) or 'sin delay literal')

    h = bytes.fromhex
    # El override 0007 salta a 02C9. El primer delay precede al sonido y
    # la caminata a (257,92). Los tres de 30 separan acciones 246, 7, 8 y 5.
    code = records[watch][2][7:]
    require(scripts[watch] == {0x0a: 60, 0x20: 30, 0x28: 30, 0x30: 30, 0x24d: 60}, watch)
    require(code[:0x38] == h('40010100ff 5801 18bf02 2e3c0000 9c5500 9e010001015c00 ae810100 '
                            '910100f6 2e1e0000 91010007 2e1e0000 91010008 2e1e0000 91010005'),
            '38 LS 203 comienzo')
    # Tras esperar el mensaje y girar al vigía hacia el protagonista hay dos
    # cesiones sucesivas, 00D7 y 00D8. La última pausa sigue al paseo a (244,106).
    require(code[0xd1:0xd9] == h('ae02 49020100 80 80'), '38 LS 203 dos breakHere')
    require(code[0x23f:0x255] == h('9e0100f4006a00 1102f4 ae810100 2e3c0000 910100f4'),
            '38 LS 203 regreso')

    # Var[81] es el sonido. 000C cede antes de cada consulta en 000D.
    # El salto relativo -11 desde 0017 vuelve a 000C mientras siga sonando.
    # Esc (override 0006) va directo a detenerlo en 0017. Ambas rutas
    # devuelven el control y cargan la sala 33 por 435, destino (346,133).
    code = records[title][2][7:]
    require(not scripts[title], title)
    require(code[:0xc] == h('2c04 2c02 5801 180e00 9c5100'), '96 LS 200 sonido')
    require(code[0xc:0x17] == h('80 fc00005100 280000f5ff'), '96 LS 200 espera')
    require(code[0x17:] == h('bc5100 5800 2c03 2c01 24b301215a018500 a0'), '96 LS 200 salida')


if __name__ == '__main__':
    records = index_disks(ROOT / 'MONKEY')
    scripts = inventory(records)
    counts = Counter()
    for (_, name), pauses in scripts.items():
        counts[name[:2]] += len(pauses)
    print(len(scripts), 'bloques revisados,', sum(map(bool, scripts.values())), 'con delay literal.')
    print(sum(counts.values()), 'instrucciones 2E.', ', '.join(f'{k} {counts[k]}' for k in BASE))
    opening(records, scripts)
    print('Verificados los dos breakHere de 38 y el bucle de sonido de 96.')
