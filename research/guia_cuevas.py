"""Comprueba los saltos de la elección de destino en los bloques físicos de LF 39."""
import json
from pathlib import Path
from struct import pack, unpack_from

from bloques import index_disks, require

ROOT = Path(__file__).resolve().parents[1]


def verify():
    records = index_disks(ROOT / 'MONKEY')

    def local(number):
        block = records[39, f'LS_{number:04}'][2]
        require(block[4:7] == b'LS' + bytes([number]), number)
        return block[7:]

    choose, walk, exit_room = map(local, (206, 208, 205))

    def check(code, offset, pattern):
        raw = bytes.fromhex(pattern)
        require(code[offset:offset+len(raw)] == raw, (hex(offset), pattern))

    def branch(pc, opcode, expected, code=choose):
        check(code, pc, opcode)
        end = pc + len(bytes.fromhex(opcode)) + 2
        target = end + unpack_from('<h', code, end-2)[0]
        require(target == expected, (hex(pc), hex(target), hex(expected)))

    # EN conserva el grupo previo en Var[100], pero reinicia ambas piezas.
    # El rechazo vuelve al sorteo de 0..2 sin sobrescribir el valor previo.
    entry = records[39, 'EN'][2][6:]
    check(entry, 0x34, '1aa9000000 1a89810000 1aa6000000 1aa7000000 1aa3000000 '
                       '9a64000701 ac0701061600000201000002ff')
    branch(0x5f, '8807016400', 0x52, entry)
    check(entry, 0x66, '0ac8ff 0ac9ff 0accff 0acaff 2aa9ff 2aaaff 0aabff '
                       '1000003701 c8000001000600 0acfff 0aceff 0ad4ff 00')

    rooms = ROOT / 'game/rooms'
    layout = json.loads((rooms / 'laberinto.json').read_text('utf8'))
    require(len(layout) == 18, 'piezas del laberinto')
    doors = (509, 510, 507, 508)
    for script, start, previous, groups, reset in (
        (200, 0x1c8, 166, ((1,3),(4,8),(9,10)), (509,507)),
        (201, 0x1f9, 167, ((11,12),(13,16),(17,18)), (510,508,538)),
    ):
        code = local(script)
        for i, obj in enumerate(reset):
            check(code, 0x24+12*i, '48 0901 '+pack('<H',obj).hex()+' 0500 1a09010000')
        # Cada grupo usa su propio máximo inclusivo y desplazamiento.
        compare = start+0x75
        for group, (first,last) in enumerate(groups):
            pc = start+23*group
            branch(pc, f'48 0701 {group:02x}00', pc+23, code)
            check(code, pc+7, f'ac004006160000 {last-first:02x} 01 {first:02x}00 02ff')
            branch(pc+20, '18', compare, code)
            require(all(layout[n-1]['group']==group for n in range(first,last+1)), (script,group))
        # Rama residual: sortea toda la mitad y deduce el grupo por los cortes.
        first, last = groups[0][0], groups[-1][1]
        check(code, start+69, f'ac004006160000 {last-first:02x} 01 {first:02x}00 02ff')
        for group in range(2):
            pc = start+82+15*group
            branch(pc, f'04 0040 {groups[group][1]:02x}00', pc+15, code)
            check(code, pc+7, f'1a0701 {group:02x}00')
            branch(pc+12, '18', compare, code)
        check(code, compare-5, '1a07010200')
        branch(compare, f'c8 0040 {previous:02x}00', compare+13, code)
        branch(compare+7, '18', start, code)
        branch(compare+10, '18', compare+18, code)
        check(code, compare+13, f'9a {previous:02x}00 0040')
        # Seguir los saltos de las 18 ramas y comprobar qué puertas se dibujan.
        pc = compare+18
        for n in range(first,last+1):
            check(code, pc, f'48 0040 {n:02x}00')
            end = pc+7+unpack_from('<h',code,pc+5)[0]
            require(pc+7 < end <= len(code), (script,n,end))
            found = []
            for i in range(pc+7,end-6):
                if code[i] == 5:
                    obj,x,y = unpack_from('<HHH',code,i+1)
                    if obj in doors:
                        found.append([obj,x*8,y*8])
            require(found == [layer for layer in layout[n-1]['layers'] if layer[0] in doors],
                    ('puertas de la pieza',n,found))
            pc = end

    # LS 204 sondea 509 antes que 510, pero el sorteo invierte ese orden.
    arrival = local(204)
    for i, obj in enumerate(doors):
        branch(6*i, '0f'+pack('<H',obj).hex()+'00', 0x1b, arrival)
    check(arrival, 0x18, '0a6aff 16640004')
    # Si faltan las cuatro puertas, SC 106 recarga la sala pasando por la 0.
    require(records[39,'SC_0106'][2][6:] == bytes.fromhex('40010200ff 9a00400400 7200 80 c0 f20040 a0'),
            'SC 106')
    for i, obj in enumerate((510,509,507,508)):
        pc = 0x1f+40*i
        ident = pack('<H',obj).hex()
        branch(pc, f'48 6400 {i:02x}00', pc+40, arrival)
        branch(pc+7, f'0f {ident} 01', pc+34, arrival)
        check(arrival, pc+13, f'ad010027 8e0100{ident} 910100fa 1a0901{ident}')
        branch(pc+31, '18', pc+37, arrival)
        branch(pc+34, '18', 0x1b, arrival)
        branch(pc+37, '18', 0xde, arrival)
    # La opción 4 no consulta el estado de 538 ni espera la llegada a (585,53).
    branch(0xbf, '48 6400 0400', 0xde, arrival)
    check(arrival, 0xc6, 'ad010027 8e01001a02 1a09011a02 9e010049023500 180000 a0')
    require(unpack_from('<hh',records[39,'OC_0538'][2],13) == (612,53), 'posición de 538')

    def jump(pc, expected):
        branch(pc, '18', expected)

    # Las marcas se ponen a cero una sola vez. Cada rechazo vuelve a 0028.
    # Mientras quede una marca vacía se sortea sobre TODO el grupo, incluso
    # si ya se intentó el candidato elegido. No hay un máximo de siete sorteos.
    check(choose, 0, '1a a3 00 00 00')
    for slot in range(1, 8):
        check(choose, 5*slot, f'1a {slot:02x} 40 00 00')
        branch(0x28+5*(slot-1), f'a8 {slot:02x} 40', 0x96 if slot <= 5 else 0x52)
    # Agotados los dos grupos, Var[163] recupera la entrada Var[265].
    check(choose, 0x4b, '9a a3 00 09 01 62 00')
    for pc, count in ((0x96, 5), (0x52, 2)):
        # Var[100] = count - 1; luego getRandomNr(Var[100]) + 1.
        check(choose, pc, f'ac 6400 01 {count:02x}00 01 0100 03 ff')
        check(choose, pc+11, 'ac 6400 06 96 0000 6400 01 0100 02 ff')

    # Los pasos no modifican Bit[172] ni comprueban entrada o estado.
    for index, obj in enumerate((905, 906)):
        pc = 0x6b + 20*index
        branch(pc, f'48 6400 {index+1:02x}00', pc+20)
        check(choose, pc+7, '1a 0040')
        require(unpack_from('<H', choose, pc+10)[0] == obj, obj)
        check(choose, pc+12, f'1a {index+6:02x}40 0100')
        jump(pc+17, 0x93)
    jump(0x93, 0x142)

    # Los cuatro objetos móviles vuelven al sorteo si son la entrada o
    # su estado es cero. El quinto llega a la consulta de LS 208 directamente.
    for index, obj in enumerate((509, 510, 507, 508, 538)):
        pc = 0xaf + 25*index
        branch(pc, f'48 6400 {index+1:02x}00', pc+25 if index<4 else 0x12f)
        check(choose, pc+7, f'1a {index+1:02x}40 0100')
        check(choose, pc+12, '1a 00 40')
        require(unpack_from('<H', choose, pc+15)[0] == obj, obj)
        check(choose, pc+17, f'1a ac80 {int(obj in (510,508,538)):02x}00')
        jump(pc+22, 0x142 if obj == 538 else 0x12f)
    jump(0x12c, 0x12f)
    check(choose, 0x12f, 'c8 00 40 09 01 03 00')
    jump(0x136, 0x28)
    check(choose, 0x139, '8f 00 40 00 03 00')
    jump(0x13f, 0x28)
    check(choose, 0x142, '1a 69 00 00 00 0a d0 81 00 40 ff')
    check(choose, 0x14d, '80 680000d0')
    branch(0x152, '28 0000', 0x14d)
    check(choose, 0x157, 'a8 69 00 08 00 9a a3 00 00 40')
    jump(0x161, 0x167)
    jump(0x164, 0x28)
    require(choose[0x167:] == b'\xa0', 'fin LS 206')

    # LS 208 compara la distancia entre los actores auxiliares con 8.
    check(walk, 0x28, '2d0827 4e080040 c38c000100 a38d000100 2d0927 61098c008d00')
    check(walk, 0x42, '76 09 00 40 ae 01 09 34 00 00 08 00 09 00')
    check(walk, 0x50, '78 00 00 08 00 08 00 1a 69 00 01 00')
    check(walk, 0x5c, '180500 1a69000000 a0')
    # LS 205 comprueba el acierto con la cabeza antes del retorno al vestíbulo.
    check(exit_room, 0, 'a8 aa 81 13 00 c8 00 40 a3 00 06 00 18 0c 00')
    check(exit_room, 0x1b, '46 08 01 38 08 01 06 00')
    check(exit_room, 0x35, 'c8 00 40 09 01 0b 00 24 dc 02 41 ac 03 65 00')
    # En la pieza 14, la posición de llegada y la proyección del destino
    # de la cueva fija quedan en la misma línea horizontal sin obstáculos.
    scene = json.loads((rooms / '0039.json').read_text('utf8'))
    for obj, y in ((905, 53), (906, 117)):
        oc = records[39, f'OC_{obj:04}'][2]
        step = next(o for o in scene['objects'] if o['id'] == obj)
        require(list(unpack_from('<hh', oc, 13)) == step['approach'] == [320,y], obj)
    fixed = next(obj for obj in scene['objects'] if obj['id'] == 538)
    require(fixed['approach'] == [612, 53] and 57 in layout[13]['areas'], '538 y pieza 14')
    require(scene['areas'][57]['corners'] == [[512,53],[512,53],[611,53],[611,53]], 'zona 57')
    print('EN 39, LS 200 y 201 verificados. LS 204 sortea 510, 509, 507, 508 y 538.')
    print('LF 39 verificado. Las cuatro cuevas móviles pasan por 012F y la 538 salta a 0142.')
    print('LS 206 verificado. Sorteos con repetición entre cinco cuevas y después entre 905 y 906.'
          ' Con las siete marcas y sin acierto se vuelve a la entrada.')


if __name__ == '__main__':
    verify()
