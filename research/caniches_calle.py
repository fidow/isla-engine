"""EN 36 quita la clase 24 de OC 968 al conocer el jardín, incluso con los perros dormidos."""
from struct import pack
import json
import subprocess
import sys

from reloj_mirador import DS, ROOT, message_clock, require
from seleccion_dos import SeleccionDOS


def samples():
    cpu, records, run, word, _ = message_clock()
    street = SeleccionDOS(34)
    require(street.ids[:2] == (968, 440), street.ids)
    base = DS + 0x228a + 3*968
    initial = bytes(street.cpu.mem_read(base, 3))
    require(initial == bytes.fromhex('000080'), 'Clase de 968 en 0O')
    objects = json.loads((ROOT/'game/rooms/0034.json').read_bytes())['objects']
    for number in (440, 968):
        raw = records[34, f'OC_{number:04}'][2]
        obj, = [o for o in objects if o['id'] == number]
        require(raw[raw[18]:raw.index(0, raw[18])].decode('cp850') == obj['name'], number)
        require(obj['approach'] == [82, 47] and obj['verbs'] == [10], obj)

    cpu.mem_write(0x40000, records[36, 'EN'][2][6:])

    def step(pc):
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        return word(0x6f5a)

    def visit(before, asleep):
        cpu.mem_write(base, before)
        cpu.mem_write(DS+0x4d44+15//8, bytes([128*asleep]))
        pc = step(0x0d)
        require(pc == 0x14 and step(pc) == (0x19 if asleep else 0x38), ('EN 36', asleep))
        after = bytes(cpu.mem_read(base, 3))
        require(after == bytes(3), (before, asleep, after))
        return after

    # Se transfiere la clase a la sala cargada por separado. Sin simular
    # la entrada física de Guybrush, se consulta findObject en todo OC 440.
    awake = visit(initial, False)
    sleeping = visit(awake, True)
    require(visit(initial, True) == sleeping, 'La clase no depende del bit 15')
    for stage, classes in enumerate((initial, awake, sleeping)):
        street.cpu.mem_write(base, classes)
        for y in range(0, 56, 8):
            for x in range(0, 88, 8):
                yield stage, x, y, street.hit(x+4, y+4)


def compare(exe):
    actual = subprocess.check_output([exe, '--caniches-calle'], text=True).splitlines()
    count = [0, 0, 0]
    for expected, line in zip(samples(), actual, strict=True):
        require(tuple(map(int, line.split())) == expected, (expected, line))
        count[expected[0]] += expected[-1] == 968
    require(count == [0, 6, 6], count)
    print(len(actual), 'selecciones. Cuadros de 968 antes de entrar, al volver y tras dormirlos', count)


if __name__ == '__main__':
    compare(sys.argv[1])
