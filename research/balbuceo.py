"""LS 200/201 de la sala 45. Menú, bucle de texto de 0573 y primer clic."""
import json
from struct import pack
import subprocess
import sys

from tiempos_final import Clock, DS, ROOT, require


def trace(route, lines):
    c = Clock()
    c.add(45, 200, 1, 0x445)
    c.add(10, 32)
    c.add(10, 14)
    c.add(45, 201)
    script = c.records[45, 'LS_0200'][2][7:]
    require(script[0x573:0x576] == b'\x14\x09\x0f', 'print del actor 9')
    raw = script[0x576:0x5a0].split(b'\xff\x03')
    require([p.decode('cp850').replace('^', '…') for p in raw] == lines['altar0573'], raw)
    for bit in (467, 543, 544):
        c.byte(0x4d44 + bit//8, 0)
    # LS 201 de la iglesia inicializa el color del actor que llega al altar.
    require(c.records[78, 'LS_0201'][2][7+14:7+22] == bytes.fromhex('13 09 0a 01 20 0e 0b ff'), 'traje 32')
    c.byte(0x4f78, 45)
    c.byte(0x5be7 + 9, 45)
    c.write(0x3d1a + 18, 178)
    c.write(0x3d8e + 18, 132)
    c.byte(0x3db4 + 9, 1)
    c.byte(0x5359 + 9, 11)
    for addr in (0x21dc, 0x3950, 0x30d2):
        c.write(addr, 160)
    # Igual que en texto_actores.py, omitir la selección de pantalla y el
    # aviso de región sucia. Conservar el dibujo completo de la fuente 1.
    c.cpu.mem_map(0x50000, 0x20000)
    c.cpu.mem_write(0xacb2, b'\xeb\x27')
    c.cpu.mem_write(0xe4c6, b'\xcb')
    c.write(0x3b9c, 144)
    c.write(0x6f70, 0x5000)
    c.write(0x6f90, 0x6000)
    c.write(0x1ff6, 1)
    c.run(0xa4e, 0xa54)
    # A2CC tiene dos salidas. Hacer que el retf de A4F6 llegue a la otra.
    c.cpu.mem_write(DS+0xf000, pack('<HH', 0xa5c6, 0))
    c.cpu.mem_write(0x40000+8191, b'\x80')
    menu, answers, repeats = [], [], []
    expected = [120, 126, 121]
    def var(n):
        return c.word(0x7730+2*n)

    def visit(n, pc, base):
        if n == 32 and pc == 0xf:
            # SC 32 ha fijado las coordenadas y teclas. Omitir los verbos de pantalla.
            c.jump(0x41)
        if n == 201 and pc == 0x11:
            require(c.word(0x4d44 + 544//8) & 1, 'bit de cancelación')
            c.jump(0x15)  # giro del actor 9
        if n == 14:
            if pc == 0xaa:
                c.jump(0xe4)
            if pc == 0xf7:
                # Se llegó a printEgo. Simular que la respuesta ya terminó.
                answers.append(c.word(base+2))
                c.byte(0x4ddd, 0)
                c.write(0x5978, 0)
                c.write(0x7736, 0)
                c.jump(0xfe)
            if pc == 0x102:
                c.jump(0x105)
        if n != 200:
            return
        if pc == 0x445:
            menu.clear()
        labels = {0x461:0x488, 0x4b5:0x4ed, 0x510:0x54b}
        if pc in labels:
            title = script[pc+9:].split(b'\0', 1)[0].decode('cp850')
            require(title == lines[f'altar{pc:04X}'][0], title)
            menu.append((var(100), var(228), var(229)))
            c.jump(labels[pc])
        if pc == 0x55f:
            require(menu == [(v, 145+8*i, 49+i) for i, v in enumerate(expected)], menu)
        if pc == 0x573:
            repeats.append(c.time)
        # Tras la elección omitir el override y el diálogo de respuesta.
        # Mantener las condiciones y escrituras de 467, 468 y 469.
        redirects = {0x5ac:0x5b1, 0x5bd:0x641, 0x653:0x6cd, 0x435:0x445, 0x6df:8191}
        if pc in redirects:
            c.jump(redirects[pc])

    c.on_instruction = visit
    frames = []
    first = 80 if route == (121,) else 3
    for cycle in range(first+5*len(route)):
        c.time = cycle
        if cycle:
            c.write(0x2ed0, 24)
            c.run(0x3e8, 0x42f)
            c.run(0x43a, 0x442)
        if cycle >= first and (cycle-first) % 5 == 0:
            verb = route[(cycle-first)//5]
            require(verb in (v for v, _, _ in menu), verb)
            expected.remove(verb)
            # Llamada de verbo válida, ranura 2, argumentos (1, verbo).
            c.byte(0x6054, 2)
            c.byte(0x60b8, 2)
            c.write(0x60ce, 201)
            c.write(0x600a, 0)
            c.write(0x600c, 0)
            c.write(0x6284, 1)
            c.write(0x6286, verb)
        c.cpu.mem_write(0x50006, b'\xfe'*46080)
        c.run(0x649c, 0x64d7)
        if c.events[-1][2] == 8191:
            break
        c.run(0xa2cc, 0xa5c6)
        if cycle < first:
            frame = c.cpu.mem_read(0x50006, 46080)
            if 11 in frame or not c.word(0x5978):
                ink = [i for i, color in enumerate(frame) if color == 11]
                if ink:
                    require((c.word(0x5108), c.word(0x536c)) == (178, 52), 'ancla')
                frames.append([cycle*3, *ink])
    require(c.events[-1][2] == 8191 and tuple(answers) == route, (answers, c.events[-5:]))
    require(repeats == ([0, 78] if first == 80 else [0]), repeats)
    return frames


def main():
    lines = json.loads((ROOT/'game/dialogues/boda.json').read_bytes())
    original = trace((121,), lines)
    require([f[0] for f in original] == [0,39,81,120,159,195,231,234], 'páginas')
    print('Paso y píxeles de tinta 11', [(f[0], len(f)-1) for f in original])
    for route in ((120,121), (126,121), (120,126,121), (126,120,121)):
        require(trace(route, lines) == original[:1], route)
    print('Cinco rutas, fin del bucle tras la primera respuesta y llegada a 06DF.')
    if len(sys.argv) > 1:
        output = subprocess.check_output([sys.argv[1], '--balbuceo'], text=True)
        engine = [list(map(int, row.split())) for row in output.splitlines()]
        require(original == engine, 'píxeles o tiempos del balbuceo')
        print('Coinciden los ocho pasos y la posición de cada píxel de texto.')


if __name__ == '__main__':
    main()
