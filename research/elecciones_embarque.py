"""Ejecuta los bucles y las ramas de LS 200 en la copia de referencia."""
from struct import pack
from reloj_mirador import message_clock, DS
from bloques import require

cpu, records, run, word, _ = message_clock()
script = records[83, 'LS_0200'][2][7:]
cpu.mem_write(0x40000, script)


def step(pc):
    cpu.mem_write(DS + 0x6f5a, pack('<HH', pc, 0x4000))
    run(0x64fe, 0x652a)
    return word(0x6f5a)


def select(value):
    cpu.mem_write(DS + 0x7730 + 193*2, pack('<H', value))


def state():
    return tuple(int.from_bytes(cpu.mem_read(DS+a, 4), 'little') for a in (0x544c, 0x5564))


run(0xe4a, 0xe62)
require(state() == (0xa943de35, 0x37a9ed27), 'semillas')
expected = iter([(0x43de35f7, 0x3da4f63e), (0xde35f788, 0x9ec7d1bb),
                 (0x35f788c4, 0xfa3768d2), (0xf788c4bc, 0xed1a4396)])
for start, destinations in [(0x76a, (0x7ed, 0x7a2, 0x7ed, 0x7a2)),
                            (0x9fb, (0xa5c, 0xa5c, 0xa5c, 0xa33))]:
    select(0)
    for _ in range(2):
        require(script[start:start+5] == bytes.fromhex('16 6400 01 80'), 'sorteo y cesión')
        require(step(start) == start+4 and state() == next(expected), 'sorteo')
        require(step(start+4) == start+5 and step(start+5) == start, 'bucle de espera')
    for index, target in enumerate(destinations):
        select(120+index)
        before = state()
        pc = step(start+5)
        for _ in range(6):
            if pc in destinations:
                break
            pc = step(pc)
        require(pc == target and state() == before, (start, index, pc))
        if start == 0x9fb:
            require(step(0x83d) == 0x83f and not word(0x4cbe), 'fin del salto de Stan')
            # Se omite la impresión y la espera. Ejecutar el salto de la réplica.
            if index == 3:
                require(step(0xa56) == 0xa82 and not word(0x4cbe), 'réplica sin salto')
            else:
                require(step(pc) == 0xa61 and word(0x4cbe) == 0xa5e, 'registro del salto')
                require(step(word(0x4cbe)) == 0xc23, 'destino del salto')
            require(step(0xc23) == 0xc25 and not word(0x4cbe), 'fin de la escena')
print('DOS confirmó los dos bucles, ocho respuestas y tres registros de salto')
