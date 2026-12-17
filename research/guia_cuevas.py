"""Comprueba los saltos de la elección de destino en los bloques físicos de LF 39."""
import json
from pathlib import Path
from struct import unpack_from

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

    def jump(pc, expected):
        check(choose, pc, '18')
        target = pc + 3 + unpack_from('<h', choose, pc+1)[0]
        require(target == expected, (hex(pc), hex(target), hex(expected)))

    # Los cuatro objetos móviles vuelven al sorteo si son la entrada o
    # su estado es cero. El quinto llega a la consulta de LS 208 directamente.
    for index, obj in enumerate((509, 510, 507, 508, 538)):
        pc = 0xaf + 25*index
        check(choose, pc, f'48 64 00 {index+1:02x} 00')
        check(choose, pc+12, '1a 00 40')
        require(unpack_from('<H', choose, pc+15)[0] == obj, obj)
        jump(pc+22, 0x142 if obj == 538 else 0x12f)
    check(choose, 0x12f, 'c8 00 40 09 01 03 00')
    jump(0x136, 0x28)
    check(choose, 0x139, '8f 00 40 00 03 00')
    jump(0x13f, 0x28)
    check(choose, 0x142, '1a 69 00 00 00 0a d0 81 00 40 ff')
    check(choose, 0x157, 'a8 69 00 08 00 9a a3 00 00 40')
    jump(0x164, 0x28)
    check(choose, 0x4b, '9a a3 00 09 01 62 00')

    # LS 208 compara la distancia entre los actores auxiliares con 8.
    check(walk, 0x42, '76 09 00 40 ae 01 09 34 00 00 08 00 09 00')
    check(walk, 0x50, '78 00 00 08 00 08 00 1a 69 00 01 00')
    # LS 205 comprueba el acierto con la cabeza antes del retorno al vestíbulo.
    check(exit_room, 0, 'a8 aa 81 13 00 c8 00 40 a3 00 06 00 18 0c 00')
    check(exit_room, 0x1b, '46 08 01 38 08 01 06 00')
    check(exit_room, 0x35, 'c8 00 40 09 01 0b 00 24 dc 02 41 ac 03 65 00')
    # En la pieza 14, la posición de llegada y la proyección del destino
    # de la cueva fija quedan en la misma línea horizontal sin obstáculos.
    rooms = ROOT / 'game/rooms'
    layout = json.loads((rooms / 'laberinto.json').read_text('utf8'))
    scene = json.loads((rooms / '0039.json').read_text('utf8'))
    fixed = next(obj for obj in scene['objects'] if obj['id'] == 538)
    require(fixed['approach'] == [612, 53] and 57 in layout[13]['areas'], '538 y pieza 14')
    require(scene['areas'][57]['corners'] == [[512,53],[512,53],[611,53],[611,53]], 'zona 57')
    print('LF 39 verificado. Las cuatro cuevas móviles pasan por 012F y la 538 salta a 0142.')


if __name__ == '__main__':
    verify()
