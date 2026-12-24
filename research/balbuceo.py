"""Iglesia y altar. Fuentes, mensajes, menú, bucle de texto de 0573 y primer clic."""
import json
from struct import pack
import subprocess
import sys

from unicorn import UC_HOOK_CODE
from tiempos_final import Clock, DS, ROOT, require


def prepare(c, rows=None):
    # La sonda genérica precarga 1. Dejar que SC 1 y SC 17 escojan entre
    # ambos recursos, con sus respectivas tablas de colores.
    c.byte(0x563f, 0)
    for face, segment in ((1, 0x4800), (2, 0x4c00)):
        resource = (ROOT/f'MONKEY/90{face}.LFL').read_bytes()
        c.write(0x6f92+4*face, 0)
        c.write(0x6f94+4*face, segment)
        c.cpu.mem_write(segment*16+6, resource[21:])
        c.cpu.mem_write(DS+0x73d9+16*face, resource[6:21])

    def instruction(room, script, pc, end):
        code = c.records[room, f"{'LS' if script>=200 else 'SC'}_{script:04}"][2][7 if script>=200 else 6:]
        c.cpu.mem_write(0x46000, code)
        if pc == 0x802:
            # SC 1. Omitir solo la asignación del nombre, que usa el gestor de memoria.
            require(code[pc+7:pc+18] == b'\x0fGuybrush\0\xff', 'nombre')
            c.cpu.mem_write(0x46000+pc+7, b'\xff')
        c.segments[0] = 0x4600
        c.byte(0x6000, 0)
        c.write(0x7704, 0)
        c.write(0x7706, 0x4600)
        c.write(0x6f5a, pc)
        c.write(0x6f5c, 0x4600)
        c.run(0x64fe, 0x652a)
        require(c.word(0x6f5a) == end, ('instrucción', room, script, hex(pc)))

    # Pantalla ya elegida. Sin avisos de región sucia ni animación de boca.
    c.cpu.mem_map(0x50000, 0x20000)
    c.cpu.mem_write(0xacb2, b'\xeb\x27')
    c.cpu.mem_write(0xe4c6, b'\xcb')
    c.cpu.mem_write(0xd80a, b'\xcb')
    c.write(0x3b9c, 144)
    c.write(0x6f70, 0x5000)
    c.write(0x6f90, 0x6000)
    c.write(0x1ff6, 1)
    c.cpu.mem_write(DS+0xf000, pack('<HH', 0xa5c6, 0))
    # Limpiar después de retirar el rótulo previo y antes de dibujar cada página.
    def blank(cpu, *_):
        if not c.first:
            return
        c.first = False
        cpu.mem_write(0x50006, b'\xfe'*46080)
        cpu.mem_write(0x60006, bytes(5760))
    c.first = True
    c.cpu.hook_add(UC_HOOK_CODE, blank, begin=0xacaa, end=0xacaa)

    c.on_instruction = lambda *_: None
    c.byte(0x4f78, 78)
    c.run(0xa4e, 0xa54)
    instruction(10, 1, 0x5b, 0x5e)
    require(c.word(0x742a) == 2, 'SC 1')
    instruction(10, 1, 0x802, 0x80a)
    instruction(10, 7, 0xa, 0x16)
    instruction(78, 201, 0xe, 0x16)
    if rows is not None:
        read_pages(c, instruction, rows, 78, 201, 0x4a, 0xdc, 159, 40, 2)
    c.segments.clear()
    c.add(78, 201, 1, 0xf1)
    c.add(10, 17)
    c.cpu.mem_write(0x40000+8191, b'\x80')
    faces = []

    def config(script, pc, base):
        if script == 17 and pc in (0xc7, 0xca, 0x151, 0x154):
            faces.append(c.word(0x742a))
        if script == 201 and pc == 0xf7:
            c.jump(8191)

    c.on_instruction = config
    c.step()
    require(faces == [2,1,1,2] and c.word(0x742a) == 2, 'SC 17(5) y SC 17(1)')
    require(c.cpu.mem_read(DS+0x769d,9) == bytes(range(120,129)), 'verbos')
    require(c.cpu.mem_read(DS+0x5981,9) == b'\1'*9, 'fuente del menú')
    c.cpu.ctl_flush_tb()
    c.on_instruction = lambda *_: None
    if rows is not None:
        read_pages(c, instruction, rows, 78, 201, 0x231, 0x254, 159, 40, 2)
    c.byte(0x4f78, 45)
    instruction(45, 200, 0x2ab, 0x2b3)
    instruction(45, 200, 0x304, 0x309)
    for actor, x, y, color in ((1,110,132,15), (9,178,132,11), (10,220,124,13)):
        require(c.word(0x3db4+actor) & 255 == 0, ('fuente propia', actor))
        require(c.word(0x5359+actor) & 255 == color, ('color', actor))
        c.byte(0x5be7+actor, 45)
        c.write(0x3d1a+actor*2, x)
        c.write(0x3d8e+actor*2, y)
    for addr in (0x21dc, 0x3950, 0x30d2):
        c.write(addr, 160)
    return instruction


def pixels(c, index, center, top, ink):
    require((c.word(0x5108), c.word(0x536c)) == (center, top), ('ancla', index))
    require(c.word(0x563f) & 255 == 2, ('fuente', index))
    buf = c.cpu.mem_read(0x50006, 46080)
    require(set(buf) == {0, ink, 254}, ('contorno y tinta', index))
    mask = bytearray(5760)
    result = [index, 3*((c.word(0x5978)+5)//6)]
    for i, color in enumerate(buf):
        if color == 254:
            continue
        mask[i//8] |= 128 >> (i%8)
        result.append(16*i + color)
    require(mask == c.cpu.mem_read(0x60006, 5760), ('máscara', index))
    c.first = True
    return result


def read_pages(c, instruction, rows, room, script, pc, end, center, top, ink):
    # Avanzar al medir el contador sin incluir las acciones entre intervenciones.
    instruction(room, script, pc, end)
    while True:
        rows.append(pixels(c, len(rows)-13, center, top, ink))
        c.write(0x5978, 0)
        if c.word(0x4ddd) & 255 != 255:
            break
        c.run(0xa2cc, 0xa5c6)


def introduction():
    c = Clock()
    rows = []
    instruction = prepare(c, rows)
    for pc, end, center, top, ink in ((0x30d,0x31f,110,52,15), (0x327,0x338,178,52,11),
                                     (0x33a,0x353,160,20,2), (0x355,0x365,178,52,11),
                                     (0x367,0x3e8,220,44,13), (0x3ea,0x433,220,44,13)):
        read_pages(c, instruction, rows, 45, 200, pc, end, center, top, ink)
    require(len(rows) == 13, 'presentación')
    return rows


def trace(route, lines):
    c = Clock()
    prepare(c)
    c.segments.clear()
    c.events.clear()
    c.cpu.mem_write(DS+0x6052,bytes(20))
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
            if c.word(0x5978) == 0:
                frames.append([cycle*3, 3])
            elif 11 in c.cpu.mem_read(0x50006, 46080):
                frames.append(pixels(c, cycle*3, 178, 52, 11))
    require(c.events[-1][2] == 8191 and tuple(answers) == route, (answers, c.events[-5:]))
    require(repeats == ([0, 78] if first == 80 else [0]), repeats)
    return frames


def main():
    lines = json.loads((ROOT/'game/dialogues/boda.json').read_bytes())
    intro = introduction()
    print('Presentación, pasos y píxeles', [(f[1], len(f)-2) for f in intro])
    original = trace((121,), lines)
    require([f[0] for f in original] == [0,39,81,120,159,195,231,234], 'páginas')
    print('Paso, píxeles de tinta 11 y contorno', [(f[0], sum(i%16==11 for i in f[2:]), sum(i%16==0 for i in f[2:])) for f in original])
    for route in ((120,121), (126,121), (120,126,121), (126,120,121)):
        require(trace(route, lines) == original[:1], route)
    print('Cinco rutas, fin del bucle tras la primera respuesta y llegada a 06DF.')
    if len(sys.argv) > 1:
        output = subprocess.check_output([sys.argv[1], '--balbuceo'], text=True)
        engine = [list(map(int, row.split())) for row in output.splitlines()]
        for original_frame, rendered in zip(intro+original, engine, strict=True):
            require(original_frame == rendered, ('píxeles o tiempos', original_frame[0]))
        print('Coinciden las 21 muestras en duración y posición de cada píxel de tinta y contorno.')


if __name__ == '__main__':
    main()
