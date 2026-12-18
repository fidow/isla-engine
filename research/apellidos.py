"""Reproduce SC 141 del disco. Argumento opcional: tabla ASCII de índices y apellido de C++."""
from itertools import product
from pathlib import Path
from struct import unpack_from
import sys

from bloques import index_disks, require


def original(code, draws):
    # Cadena 30. Mantener los @ hasta el final para no desplazar las escrituras.
    require(code[:14] == b'\x27\x01\x1eThreepwood\0', 'SC 141 inicio')
    name = bytearray(code[3:13])
    pc, count = 14, 0
    while pc < len(code):
        op = code[pc]
        if op == 0x16:  # getRandomNr con máximo inclusivo
            variable, limit = unpack_from('<HB', code, pc+1)
            require(count < 4 and limit == (7, 5, 3, 3)[count], ('sorteo', pc))
            require(variable == (0x4000 if count < 3 else 100), ('destino', pc))
            value = draws[count]
            count += 1
            pc += 4
        elif op == 0x48:  # unless (Local[0] == n)
            variable, n, delta = unpack_from('<HHh', code, pc+1)
            require(variable == 0x4000 and count in (1, 2, 3) and delta > 0, pc)
            pc += 7 + (0 if value == n else delta)
        elif op == 0x28:  # unless (!Var[100])
            variable, delta = unpack_from('<Hh', code, pc+1)
            require(variable == 100 and count == 4 and delta == 5, pc)
            pc += 5 + (delta if value else 0)
        elif op == 0x27:
            require(code[pc:pc+3] == b'\x27\x03\x1e', ('SetStringChar', pc))
            name[code[pc+3]] = code[pc+4]
            pc += 5
        elif op == 0x18:
            delta, = unpack_from('<h', code, pc+1)
            require(delta >= 0, ('salto', pc))
            pc += 3 + delta
        else:
            require(op == 0xa0 and pc == len(code)-1 and count == 4, ('fin', pc))
            return name.replace(b'@', b'').decode('ascii')
    raise ValueError('SC 141 sin fin')


def check_calls(records):
    # Tras startScript(141,[]) ambos actores imprimen la misma cadena 30.
    watch = records[38, 'LS_0202'][2][7:]
    hall = records[53, 'LS_0217'][2][7:]
    h = bytes.fromhex
    # El menú del vigía cede sin sortear. El override salta a 0EAB.
    require(watch[0x316:0x329] == h('1a c100 0000 80 a8 c100 faff 5801 18 850b 11 02 fa'),
            '38 LS 202 espera y override')
    # La espera de ¡Socorro! termina antes de evaluar Bit 108. Sin él se salta a 0373.
    require(watch[0x329:0x33d] == h('14 02 0f') + '¡Socorro!'.encode('cp850')
            + h('00 ae02 a8 6c80 3600'), '38 LS 202 espera 0336 y Bit 108')
    require(watch[0x35a:0x35c] == h('ae02'), '38 LS 202 espera del apellido')
    # La opción 125 consume el sorteo al acabar «Ah, sí.», incluso si omite la réplica.
    require(watch[0xdb7:0xdcb] == h('48 c100 7d00 3500 14 02 0f')
            + 'Ah, sí.'.encode('cp850') + h('00 ae02'), '38 LS 202 espera 0DC9')
    require(watch[0xdcb:0xdf0] == h('16 0000 01 a8 0000 1900 14 02 0f')
            + '¿No dije eso mismo?'.encode('cp850') + h('00 ae02 18 33fc'),
            '38 LS 202 sorteo 0DCB y regreso a 0A23')
    # Var 193 se pone a cero. Mientras falta una respuesta se repiten
    # getRandomNr(1), breakHere y la comprobación de Var 193.
    wait = bytes.fromhex('1a c100 0000 16 6400 01 80 a8 c100 f6ff')
    for offset in (0x6a1, 0xc71):
        require(watch[offset:offset+len(wait)] == wait, ('espera LS 202', offset))
    require(watch[0xdcb:0xdd4] == bytes.fromhex('16 0000 01 a8 0000 1900'), 'réplica al corregir')
    for code, start, end, actor, text, mark in (
        (watch, 0x33d, 0x35a, 2, 'Ah, tú de nuevo, ', b'.'),
        (hall, 0x3b, 0x62, 9, '¿A dónde te crees que vas, ', b'?'),
    ):
        prefix = bytes((0x0a, 141, 0xff, 0x14, actor, 0x0f))
        line = text.encode('cp850') + bytes.fromhex('ff 07 1e00') + mark + b'\0'
        require(code[start:end] == prefix + line, ('llamada SC 141', actor, start))

    # LS 217. Antes del apellido, dos cesiones y espera de la caminata a (100,105).
    require(hall[:0x14] == h('1a 2000 0e00 0a11 01 0500 ff 2c02 2c04 5801 18 1803'),
            '53 LS 217 override 000F a 032C')
    require(hall[0x14:0x3b] == h('0a19 01 7902 ff 1309 0a 0117 0e0c ff 1109fa 2d0935 '
                                  '0109 5900 5e00 80 80 9e 0100 6400 6900 ae81 0100'),
            '53 LS 217 caminata y espera 0037')
    require(hall[0x62:0x6b] == h('91 0100 f7 ae02 0a20ff'), '53 LS 217 espera 0066')
    # Al interrumpir se apagan los verbos 120..128 y se comprueba la espada.
    require(hall[0x32c:0x35a] == h('a8 0500 2700 1a 6400 7800 fa 6400 07 ff 46 6400 '
                                   '44 6400 8000 f1ff 10 0000 9201 c8 0000 0100 0400 '
                                   '29 9201 0e 18 0200 5800'), '53 LS 217 salida override')
    require(hall[0x35a:] == h('1a 2000 0400 0a11 01 0200 ff 2c01 2c03 29 7403 00 '
                              '1a 1401 0100 24 5e03 53 ffff ffff a0'), '53 LS 217 salida a 83')

    # Los dos menús sortean antes de ceder, incluso en la primera vuelta.
    dock = records[83, 'LS_0203'][2][7:]
    for code, start in ((hall, 0x1df), (dock, 0x3bd)):
        require(code[start:start+20] == h('1a c100 0000 16 6400 01 80 a8 c100 f6ff 48 c100 7800'),
                ('bucle de menú Var 193', start))


def compare(path, expected):
    seen = set()
    for line, row in enumerate(path.read_text('ascii').splitlines(), 1):
        a, b, c, d, name = row.split()
        key = tuple(map(int, (a, b, c, d)))
        require(key in expected and key not in seen, ('índices', line, key))
        require(name == expected[key], ('apellido', line, key, name, expected[key]))
        seen.add(key)
    require(len(seen) == len(expected), ('filas C++', len(seen)))
    print('Coinciden los 768 resultados de C++.')


if __name__ == '__main__':
    records = index_disks(Path(__file__).resolve().parents[1] / 'MONKEY')
    check_calls(records)
    script = records[10, 'SC_0141'][2][6:]
    cases = product(range(8), range(6), range(4), range(4))
    expected = {key: original(script, key) for key in cases}
    require(len(set(expected.values())) == 272, 'apellidos distintos')
    print('SC 141 y llamadas en salas 38 y 53 verificadas. 768 casos y 272 apellidos.')
    if len(sys.argv) > 1:
        compare(Path(sys.argv[1]), expected)
