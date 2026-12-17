"""Coteja la entrada de la bodega y sus dos series de imágenes con la copia local."""
import ast
import json
import re
import struct

from bloques import index_disks, require, root


def verify_bit(records):
    # La palabra 8141 también se forma en fronteras entre operandos e instrucciones.
    hits = set()
    for (room, name), (_, _, block) in records.items():
        if name.startswith('OI_'):
            continue
        code = block[7 if name.startswith('LS_') else 6:]
        for match in re.finditer(b'\x41\x81', code):
            hits.add((room, name, match.start()))
    require(hits == {(8, 'EN', 0x39), (8, 'EN', 0x3E), (41, 'LS_0215', 0x5A),
                     (41, 'SC_0066', 0x163), (65, 'LS_0202', 0x20)}, 'referencias a 8141')

    direct = []
    indexed = set()
    for file in (root / 'src/salas').rglob('*.sc'):
        source = file.read_text('utf8')
        for base, offset in re.findall(r'Bit\[(\d+)(?: \+ (\d+|\w+\[\d+\]))?\] = ', source):
            if offset and not offset.isdecimal():
                indexed.add((int(base), offset))
            elif int(base) + int(offset or 0) == 321:
                direct.append(file)
    require(direct == [root / 'src/salas/DISK_0005/LE/LF_0008/RO/EN.sc'], 'escritura 321')
    expected = {'Local[0]': [83,181,263,521], 'Local[1]': [222],
                'Local[2]': [29,37,44], 'Local[3]': [29,37,44,52],
                'Var[100]': [384,460], 'Var[206]': [52],
                'Var[239]': [140,181,263], 'Var[240]': [222]}
    require(indexed == {(b, v) for v, bases in expected.items() for b in bases},
            'revisar las escrituras indexadas')


def main():
    records = index_disks(root / 'MONKEY')
    folder = root / 'src/salas/DISK_0005/LE/LF_0008/RO'
    disk, _, block = records[8, 'EN']
    require(disk == 5 and records[8, 'EX'][2][6:] == b'\x00', 'LF8')
    en = block[6:]
    colors = b''.join(bytes.fromhex('483100040006003302') + struct.pack('<HH', a, b)
                      for a, b in [(3,4), (5,6), (15,7), (5,8)])
    require(en[:0x42] == colors + bytes.fromhex('2ac8ff80a84181b3001a41810100'), 'entrada')
    var, jump = struct.unpack_from('<Hh', en, 0x39)
    require(var == 0x8000 | 321 and 0x3D + jump == len(en)-1 == 0xF0, 'A8')
    source = (folder / 'EN.sc').read_text('utf8')
    require('0038: unless (Bit[321]) goto 00F0;' in source and '003D: Bit[321] = 1;' in source,
            'listado EN')
    line = next(s for s in source.splitlines() if s.startswith('0042: printEgo'))
    parts = [ast.literal_eval(s).encode('latin1') for s in re.findall(r'"[^"]*"', line)]
    require(len(parts) == 4 and en[0x42:] == b'\xd8\x0f' + b'\xff\x03'.join(parts) + b'\0\0',
            'texto y esperas EN')
    dialogue = json.loads((root / 'game/dialogues/camarote.json').read_text('utf8'))
    require(dialogue['holdSmell'] == [p.decode('cp850') for p in parts], 'holdSmell')
    verify_bit(records)

    ls = records[8, 'LS_0200'][2][7:]
    listing = (folder / 'LS_0200.sc').read_text('utf8').splitlines()
    require(records[10, 'SC_0001'][2][6+0x760:6+0x765] == bytes.fromhex('1a13000600'),
            'SC1 VAR_TIMER_NEXT')
    sound = bytes.fromhex('48300003003d00 ac640001030001010003ff ac640006960000640001010002ff'
                          ' 486400010005001c41181800 486400020005001c3f180c00 486400030005001c40180000 80')
    for i in range(3):
        pc = i * 0x53
        draws = b''
        for j, (obj, x, y) in enumerate([(99+i,248,88), (102+i,64,112)]):
            draws += struct.pack('<BHHH', 5, obj, 255, 255)
            oc = records[8, f'OC_{obj:04}'][2]
            require((oc[9]*8, (oc[10]&127)*8, oc[11]*8, oc[17]&248) == (x,y,16,16), obj)
            require(f'{pc+7*j:04X}: drawObject({obj},255,255);' in listing, obj)
        require(ls[pc:pc+0x53] == draws + sound, f'LS200 fase {i}')
        require(f'{pc+0x52:04X}: breakHere();' in listing, 'cesión')
    require(ls[0xF9:] == bytes.fromhex('1804ffa0'), 'bucle LS200')
    print('LF8 EN, EX, Bit[321], cuatro páginas holdSmell y tres fases LS200 verificadas.')


if __name__ == '__main__':
    main()
