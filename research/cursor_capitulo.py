"""Sala 96. Ejecuta las órdenes de entrada y puntero y ambas salidas de la espera."""
from struct import pack
from reloj_mirador import DS, message_clock, require


def verify():
    cpu, records, run, word, _ = message_clock()

    def install(room, key):
        data = records[room, key][2][7 if key.startswith('LS_') else 6:]
        cpu.mem_write(0x40000, data)
        return data

    def write(address, value):
        cpu.mem_write(DS+address, pack('<H', value))

    def step(pc):
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        return word(0x6f5a)

    install(10, 'SC_0001')
    for card, theme in ((3, 104), (4, 154)):
        write(0x7730+48*2, card)
        pc = step(0x41c)
        for _ in range(5):
            pc = step(pc)
        require(word(0x7730+81*2) == theme, ('tema', card))
    print('SC 1, temas 104 y 154')

    require(install(96, 'EN') == bytes.fromhex('0a11010100ff 33030000c800 0ac8ff00'), 'entrada')
    setup = install(10, 'SC_0017')
    require(setup[0x8a:0x9b] == bytes.fromhex('ab01010d01 ab01656c05 ab01646401 6217'), 'verbos')
    # Sin verbo resaltado. Se comprueba el camino sobre una tabla vacía.
    write(0x6240, 1)
    write(0x7730+182*2, 0)
    pc = 0
    for target in (0x42, 0x61, 0x68, 0x6d, 0x8a, 0x8f, 0x94, 0x99, 0x9b, 0x2b8):
        pc = step(pc)
        require(pc == target, ('SC 17', hex(pc)))
    require(word(0x7730+180*2) == 0xffff, 'reset 180')
    print('SC 17(1), grupos 1–13, 101–108 y 100, parada de SC 23')

    code = install(96, 'LS_0200')
    require(code[4:12] == bytes.fromhex('5801 180e00 9c5100'), 'salto y sonido')
    require(code[12:18] == bytes.fromhex('80 fc00005100'), 'consulta de sonido')
    require(code[0x17:0x1c] == bytes.fromhex('bc5100 5800'), 'salida')
    require(code[0x20:] == bytes.fromhex('24b30121 5a018500 a0'), 'entrada al muelle')

    def check(pc, user, cursor):
        require(step(pc) == pc+2, hex(pc))
        require((word(0x779a), word(0x7798)) == (user, cursor), ('variables', hex(pc)))
        require(cpu.mem_read(DS+0x4fde, 1)[0] == user, ('control', hex(pc)))
        require(cpu.mem_read(DS+0x622e, 1)[0] == cursor, ('cursor', hex(pc)))

    # Arrancar con ambas opciones activas. No se toca el dispositivo de audio.
    step(0x1c)
    step(0x1e)
    check(0, 0, 1)
    check(2, 0, 0)
    for result, target in ((1, 0x0c), (0, 0x17)):
        write(0x7730, result)
        require(step(0x12) == target, ('isSoundRunning', result))
    check(0x1c, 1, 0)
    check(0x1e, 1, 1)
    print('LS 200, entrada y cursor 01, 00, 10, 11. Salidas de la consulta 000C y 0017')


if __name__ == '__main__':
    verify()
