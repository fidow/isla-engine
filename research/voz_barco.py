"""Coteja las voces y los mensajes de la travesía con prueba_sopa --voz."""

import argparse
import subprocess
from pathlib import Path
from struct import pack, unpack_from

from reloj_barco import timeline
from reloj_mirador import DS, message_clock, require


def interruptions():
    # Algunas órdenes entre cesiones solo preparan el gesto o el corte.
    # El reloj sigue ejecutando los saltos y las demoras de LS 200.
    def pause(start, end, skip=None):
        skip = skip or {}
        events = timeline(19, 'LS_0200', start, end, keep=skip, skip=skip)
        return events[-1][1]

    pauses = {0: pause(8, 0x13, {9: 0x11}), 5: pause(0x160, 0x174),
              9: pause(0x25d, 0x26c, {0x263: 0x266}), 12: pause(0x3b9, 0x3ba),
              13: pause(0x3cc, 0x3d0)}
    require(list(pauses.values()) == [9, 60, 36, 3, 33], pauses)
    return pauses


def original():
    cpu, records, run, word, _ = message_clock(draw=True, face=2)
    cpu.mem_map(0x50000, 0x20000)

    def w(k, v):
        cpu.mem_write(DS + k, pack('<H', v))

    # Igual que en texto_actores.py. Se usan el trazador y la máscara,
    # sin la llamada de carga de fuente ni el aviso de área sucia.
    cpu.mem_write(0xacb2, b'\xeb\x27')
    cpu.mem_write(0xe4c6, b'\xcb')
    w(0x3b9c, 144)
    w(0x6f70, 0x5000)
    w(0x6f90, 0x6000)
    w(0x1ff6, 1)
    w(0x7762, 1)
    run(0xa4e, 0xa54)
    w(0x742a, 2)
    w(0x7732, 1)
    # A2DD y A300 aplazan la impresión durante el movimiento de cámara.
    for k in (0x21dc, 0x3950, 0x30d2):
        w(k, 160)
    cpu.mem_write(DS + 0x6000, b'\1')

    def clear():
        w(0x4ec2, 0xffff)
        cpu.mem_write(DS + 0x3246, b'\0')
        cpu.mem_write(DS + 0x6156, b'\0')
        cpu.mem_write(0x50006, bytes([254]) * 46080)
        cpu.mem_write(0x60006, bytes(5760))

    def pixels():
        ink = {i: c for i, c in enumerate(cpu.mem_read(0x50006, 46080)) if c != 254}
        mask = bytearray(5760)
        for i in ink:
            mask[i // 8] |= 128 >> (i % 8)
        require(ink and mask == cpu.mem_read(0x60006, 5760), 'máscara de texto')
        return ink

    def dispatch(code, pc):
        cpu.mem_write(0x40000, code)
        cpu.mem_write(DS + 0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        return word(0x6f5a)

    def actor_line(line, x, y, color, camera=0):
        clear()
        w(0x7762, 1)
        w(0x3d1c, x)
        w(0x3d90, y)
        w(0x21dc, 160 + camera)
        run(0xa309, 0xa36e)
        w(0x3e92, word(0x5108))
        w(0x3e9e, word(0x536c))
        cpu.mem_write(DS + 0x38bc, bytes([color]))
        cpu.mem_write(DS + 0x2fd2, line + b'\0')
        run(0xa422, 0xa4f2)
        glyphs = bytes(cpu.mem_read(DS + 0x2fd2, len(line))).replace(b'\r', b'')
        require(word(0x5978) == 60 + 3 * len(glyphs), ('reloj', line[:12]))
        return 3 * ((word(0x5978) + 5) // 6), pixels()

    # EN 19. Leer las coordenadas de putActor y los colores de actorOps.
    # Para el protagonista se conserva el color de habla 15.
    entry = records[19, 'EN'][2][6:]
    actors = {}
    for actor in (1, 4, 5, 8):
        put = entry.index(bytes([0x2d, actor, 19, 1, actor]))
        pos = unpack_from('<HH', entry, put + 5)
        color = 15
        if actor != 1:
            op = entry.index(bytes([0x13, actor, 0x0a, 1]))
            require(entry[op + 5] == 0x0e, 'color de voz')
            color = entry[op + 6]
        actors[actor] = (*pos, color)
    code = records[19, 'LS_0200'][2][7:]
    pauses = interruptions()
    tick = 0
    count = 0
    for i, pc in enumerate((0x16, 0x2d, 0x87, 0xfb, 0x129, 0x177, 0x193, 0x1bf,
                            0x225, 0x26f, 0x31c, 0x379, 0x3bd)):
        tick += pauses.get(i, 0)
        require(code[pc - 3:pc:2] == b'\x14\x0f', ('print', pc))
        x, y, color = actors[code[pc - 2]]
        end = code.index(0, pc)
        require(code[end + 1:end + 3] == b'\xae\x02' or
                code[end + 1:end + 7] == b'\x91\x01\0\x05\xae\x02', ('espera', pc))
        for line in code[pc:end].split(b'\xff\x03'):
            steps, frame = actor_line(line, x, y, color)
            yield tick, steps, frame
            tick += steps
            count += 1
    tick += pauses[13]
    require((count, tick) == (22, 1953), ('debate', count, tick))
    yield tick, 0, {}
    # Las coordenadas de marcha y la cámara de LS 206 y 204 se miden
    # por separado en reloj_barco.py y gestos_barco.py.
    samples = []
    for room, script, pc, x, y, camera, ink in (
            (14, 'SC_0105', 0x44, 197, 126, 0, 15),
            (14, 'SC_0105', 0xf3, 197, 136, 0, 15),
            (14, 'LS_0201', 0x39, 197, 136, 0, 15),
            (19, 'LS_0206', 0x1b, 326, 121, 192, 15),
            (19, 'LS_0204', 7 + 0x1e, 114, 125, 0, 15),
            (19, 'LS_0204', 7 + 0x38, 114, 125, 104, 15),
            (19, 'LS_0204', 7 + 0x86, 155, 120, 104, 12)):
        code = records[room, script][2]
        require(code[pc - 2:pc] == b'\xd8\x0f' if ink == 15 else
                code[pc - 3:pc] == b'\x14\x08\x0f', ('actor', script, pc))
        for line in code[pc:code.index(0, pc)].split(b'\xff\x03'):
            samples.append((0, *actor_line(line, x, y, ink, camera)))
    w(0x21dc, 160)
    # LS 202 imprime sin ancla de actor. Los cinco ronquidos se ejecutan
    # por separado. Su orden depende del estado aleatorio de cada partida.
    code = records[14, 'LS_0202'][2][7:]
    for pc in (0x24, 0x3f, 0x5a, 0x77, 0x91):
        clear()
        dispatch(code, pc)
        require((word(0x5108), word(0x536c)) == (162, 105), ('ronquido', pc))
        yield 0, 3 * ((word(0x5978) + 5) // 6), pixels()

    # OC 182. Ejecutar el guion para medir las cesiones y el bucle.
    # Repetir las operaciones de cada vuelta con el estado inicial de
    # ScriptRandom para contrastar las coordenadas y el contenido de la VGA.
    skip = {0xf2: 0x11e, 0x11e: 0x12f, 0x13d: 0x140}
    events = timeline(14, 'OC_0182', 0xeb, 0x144, keep=skip, skip=skip)
    times = [tick for pc, tick, *_ in events if pc == 0x11e]
    require(times == list(range(6, 61, 6)) and [e[1] for e in events[-2:]] == [66, 84], events)
    w(0x3d1c, 98)
    w(0x3d90, 130)
    w(0x4f78, 14)
    w(0x5be8, 14)
    w(0x7740, 13)
    cpu.mem_write(DS + 0x2e92, b'\1')
    cpu.mem_write(DS + 0x544c, pack('<I', 0xa943de35))
    cpu.mem_write(DS + 0x5564, pack('<I', 0x37a9ed27))
    code = records[14, 'OC_0182'][2]
    for tick in times:
        clear()
        require(dispatch(code, 0xf2) == 0x106 and dispatch(code, 0x106) == 0x11e, 'sorteo')
        require(dispatch(code, 0x11e) == 0x12f, 'print(255)')
        yield tick, 6, pixels()

    yield from samples


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sopa', type=Path, nargs='?')
    args = parser.parse_args()
    expected = list(original())
    print('LS 200, 22 páginas hasta el paso 1953. LS 202, 5 ronquidos. OC 182, 10 mensajes hasta el paso 66.')
    print('SC 105 y LS 201, 206 y 204, nueve páginas de la sopa, el avistamiento y el motín.')
    if args.sopa:
        rows = subprocess.check_output([str(args.sopa.resolve()), '--voz']).splitlines()
        require(len(expected) == len(rows), ('filas', len(rows)))
        for i, ((tick, duration, pixels), row) in enumerate(zip(expected, rows)):
            t, d, *raw = map(int, row.split())
            frame = dict(zip(raw[::2], raw[1::2]))
            require((tick, duration) == (t, d), ('reloj', i, tick, duration, t, d))
            require(frame == pixels, ('tinta', i, len(pixels), len(frame)))
        print('Coinciden los plazos y', sum(len(p) for _, _, p in expected), 'píxeles con contorno.')


if __name__ == '__main__':
    main()
