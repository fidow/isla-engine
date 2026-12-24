"""Coteja SC 10, su selector de Dar y las rutas especiales de la copia local."""
import re
import struct
from bloques import children, index_disks, require, root


def main():
    folder = root / 'MONKEY'
    records = index_disks(folder)
    scripts = root / 'src/salas'
    h = bytes.fromhex

    def body(room, name):
        disk, _, block = records[room, name]
        if room == 10:
            require(disk == 1, name)
        skip = 0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
        return block[skip:]

    def check(room, name, pc, expected):
        data = body(room, name)
        require(data[pc:pc+len(expected)] == expected, (room, name, hex(pc)))

    check(10, 'SC_0001', 0x54b, h('0c090a 0c010a'))
    check(10, 'SC_0001', 0x760, h('1a13000600'))
    check(10, 'SC_0001', 0x794, h('1a21000200 1a20000400'))
    check(10, 'SC_0001', 0x7ae, h('1a6f000a00'))  # Var[111], no Var[116].
    delay = h('2e0f0000')
    transfer = body(10, 'SC_0010')
    require(transfer == h('40010200ff 2803400500 1a03400a00 '
                          'c902400140 c901400240 8080 d101400340') + delay +
            h('d102400340 a800400500 e900400240') + delay +
            h('91014003') + delay + h('91024003 c0 a0'), 'SC 10 completo')
    # El planificador reanuda el guion en el primer ciclo que rebasa
    # cada espera. Ver la ejecución independiente de ordenes_dos.py.
    delta = body(10, 'SC_0001')[0x763]
    cycles = [2]
    for pc in (0x20, 0x33, 0x3b):
        duration = int.from_bytes(transfer[pc+1:pc+4], 'little')
        cycles.append(cycles[-1] + duration//delta + 1)
    steps = [3*c for c in cycles]
    require(cycles == [2, 5, 8, 11] and steps == [6, 15, 24, 33], 'orden de los gestos')

    # SC 2. Del emisor local 3 a la bifurcación por número de destinatario.
    check(10, 'SC_0002', 0x3a, h(
        '9a03400100 4800400300fa00 4402400c005b00 '
        '9d0240018500ff4f00 9000000140 4800000f001a00 9d0140018700ff1100 '
        '790301400240 590b01400000 0a0cff 6200 '
        '2805a001200500 f601000240 ae810100 f4000001000240 04000020000800 '
        'b7024050810140ff 180103 189800'))
    # Actores. Primero se consulta la entrada 3 del objeto, luego la clase del actor.
    check(10, 'SC_0002', 0xa8, h(
        '9000000140 4800000f000300 187901 2805a003600600 cd03400240ff ae810340 '
        'ac074006ec000002400102000501040002ff ec00000340 da07400000 '
        'f4000003400240 84000007404b00 8b000001400300 a800002000 '
        'c902400340 c903400240 9a07000140 b7014003810240ff 0a0bff 188b02 181f00 '
        '9d0240018500ff1000 8a7400810140810340810240ff 180600 4203810040ff 186602'))
    check(10, 'SC_0002', 0x230, h('f9004001400240 590b01400000 186601'))
    check(10, 'SC_0002', 0x3a6, h('0a0cff 1ab400ffff a0'))
    directory, = [b for _, kind, b in children((folder / '000.LFL').read_bytes(), 0) if kind == b'0O']
    recipients = [n for n in range((len(directory)-8)//4) if directory[8+4*n] & 16]
    require(recipients == [164,310,332,350,408,418,475,637,720,770,972], 'clase 5 inicial')
    check(61, 'OC_0720', 0x59, h('0a88810040ff00'))
    require(h('505900') in body(61, 'OC_0720')[19:38], 'entrada 80 de Carla')

    # Asignaciones inmediatas de Var[116]. Cotejar también las posibles llamadas
    # literales y los setClass sobre actores en los listados proporcionados.
    assignments = {
        (1,'EN',0x15d):93, (1,'EX',0x3d):10, (11,'EN',0xac):93, (11,'EX',0x32):10,
        (12,'LS_0209',0xf):93, (12,'EX',0x1c):10, (21,'EN',0x20):202, (21,'EX',0):10,
        (25,'EX',0x74):10, (36,'LS_0201',0x6b):10, (36,'EX',0x14):10,
        (40,'EN',0x8b):93, (40,'EX',0x1c):10, (80,'EN',0x93):93, (80,'EX',0x18):10}
    for (room,name,pc), value in assignments.items():
        check(room, name, pc, h('1a7400') + struct.pack('<H', value))
    expected = {(r,n,pc) for r,n,pc in assignments} | {(10,'SC_0002',0x127)}
    references, classes = set(), set()
    for path in scripts.rglob('*.sc'):
        text = path.read_text('latin1')
        require(not re.search(r'(?:start|chain)Script\(10,', text), path)
        if 'Var[116]' not in text and '133' not in text:
            continue
        room = int(next(p[3:] for p in path.parts if p.startswith('LF_')))
        for line in text.splitlines():
            if 'Var[116]' in line:
                references.add((room, path.stem, int(line[:4],16)))
            match = re.search(r'setClass\((\d+),\[([^]]*)\]', line)
            if match and int(match[1]) <= 12 and '133' in match[2].split(','):
                classes.add((room, path.stem, int(line[:4],16), int(match[1])))
    require(references == expected, ('Var[116]', references ^ expected))
    require(classes == {(1,'LS_0200',0x38,7),(11,'LS_0206',0x44,7),(12,'LS_0209',0x31,7),
                        (40,'LS_0202',0x38,7),(80,'LS_0202',0x51,7),(21,'EN',0x67,2),
                        (51,'LS_0204',0x4c,3),(51,'LS_0204',0x53,4)}, 'actores con clase 5')
    for room,name,pc,actor in classes:
        check(room, name, pc, bytes([0x5d,actor,0,1,133,0]))
    check(20, 'SC_0093', 0x23, h('4800404101dd00'))
    check(20, 'SC_0093', 0x33, h('29410100'))
    check(20, 'SC_0093', 0xbe, h('6915010100'))
    check(21, 'LS_0202', 0x10, h('48004011010900 0acb011101ff'))

    # Circo. LS 207 sustituye el controlador antes de esperar el bit 103.
    check(51, 'EN', 0x4e, h('0accff'))
    check(51, 'EN', 0x72, h('0acfff'))
    check(51, 'LS_0207', 0xdac, h('1a2000c800 0a11010200ff 2c01 2c03 80 a86780faff'))
    check(10, 'SC_0004', 0x3d5, h('486b0003000a00 a86c000500 1a6e008400'))
    check(51, 'LS_0200', 0, h(
        '4800400200df00 486b000300af00 a86c00aa00 d5034014001500 48034003009200 '
        '9e0100f3008700 ae810100 910100f6 8080 486c004d015700'))
    check(51, 'LS_0200', 0x43, h('9301000128ff 91010006 8080808080 2e1e0000'))
    check(51, 'LS_0200', 0x76, h('ae02 91010007 8080808080 9301000101ff c0 1a67800100 181800 '
                                '9403400f') + b'Eso no es un casco.' +
          h('00 0a0bff 0a0cff 6200 180a00 48034004000300 1864ff'))
    check(51, 'LS_0200', 0x10d, h('4805404d011400 486b0008000d00 286e000800 1a6c004d01 18f9fe'))
    check(51, 'LS_0203', 0xcb, h('294d0100'))
    print('SC 10 y SC 2 verificados. Pasos del gesto:', steps)
    print(len(assignments), 'asignaciones de Var[116],', len(classes),
          'altas de clase 5 en actores y ruta del circo verificadas.')


if __name__ == '__main__':
    main()
