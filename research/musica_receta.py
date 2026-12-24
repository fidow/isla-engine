"""Mide los inicios y cortes de AD 115 durante la receta y en las cuevas."""
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_SP
from audio_ad import snapshots
from efectos_medidos import samples
from partituras_ad import ScoreDriver
from reloj_barco import captions
from tiempos_final import Clock, require


def scene(fixed, escape, end_effect, first_loop, pages):
    c = Clock()
    c.add(14, 105, 1, 0x34)
    c.write(0x32d2, 1)  # Dentro de cutscene(1).
    c.write(0x7730+51*2, fixed)
    c.write(0x7730+94*2, 115)
    c.cpu.mem_write(0x40000+8191, b'\x80')
    sound = []
    expiry = 0

    def play(cpu, *_):
        sound.append((3*c.time, cpu.reg_read(UC_X86_REG_AX)))

    # Registrar las órdenes al controlador sin hacer E/S desde el planificador.
    c.cpu.hook_add(UC_HOOK_CODE, play, begin=0x8148, end=0x8148)
    c.cpu.mem_write(0x8148, b'\xcb')
    # Se omiten dibujo, carga de salas y la marcha. Las seis cesiones de
    # la marcha de la cocina ya se han cumplido al llegar a 00C8.
    skip = {0x36:0x5c, 0x5d:0x74, 0x75:0x8c, 0x8d:0xa4, 0xa5:0xb0,
            0xb1:0xb6, 0xb7:0xbc, 0xbd:0xc2, 0xcb:0xce, 0xe8:0x109,
            0x10d:0x119, 0x11d:0x120, 0x1fd:0x1ff, 0x203:0x221, 0x225:0x22a,
            0x237:8191}

    def visit(n, pc, base):
        nonlocal expiry
        if pc in (0x120, 0x17e):
            # El guion observa el fin del texto en el siguiente ciclo.
            key, end = ('faint', 0x17c) if pc == 0x120 else ('courseSoup', 0x1fb)
            expiry = c.time + 1 + (pages[key][1]+5)//6
            c.write(0x7736, 1)
            c.jump(end)
        elif pc == 0xcf:
            c.write(0x7730, int(3*c.time*1470 < end_effect))
            c.jump(0xd3)
        elif pc == 0x22a:
            # La consulta ocurre antes del final de la primera vuelta.
            playing = any(number == 115 and (3*c.time-t)*1470 < first_loop for t, number in sound)
            c.write(0x7730, int(playing))
            c.jump(0x22f)
        elif pc in skip:
            c.jump(skip[pc])

    c.on_instruction = visit
    for i in range(270):
        c.write(0x7736, int(i < expiry))
        if i*3 == escape:
            require(c.word(0x4cc2) == 0xc5, 'salto de 00C3')
            c.run(0x11b0, 0x1202)
            require(c.word(0x6006) == 0xc5, 'destino del salto')
        c.step()
        if c.events[-1][2] == 8191:
            break
    marks = {pc:3*t for t, _, pc in c.events}
    end = escape if escape is not None else 750
    start = min(end, 111) if fixed else end
    require(marks[0xc3] == 24 and marks[0x22a] == marks[0x237] == end, marks)
    if escape is None:
        require([marks[k] for k in (0xd8, 0xdc, 0xe8, 0x10d)] == [93, 111, 174, 237], marks)
    require(sound == [(0, 28), (start, 115)], (fixed, escape, sound))
    return sound[-1][0]


def entries():
    """Ejecutar los tramos sonoros de las entradas y la salida de la cocina."""
    c = Clock()
    # Reservar una ranura como en scene(). En cada caso se instala en ella
    # el bloque EN u OC indicado, en lugar del guion global.
    c.add(14, 105, 1)
    c.cpu.mem_write(0x40000+8191, b'\x80')
    for var, score in ((88, 111), (94, 115), (95, 116)):
        c.write(0x7730+2*var, score)
    output = []

    def sound(cpu, ip, *_):
        value = c.word(cpu.reg_read(UC_X86_REG_SP)+4)
        output.append((c.time*3, value if ip == 0x8148 else -value))

    for addr in (0x8148, 0xf550+0x7c92):
        c.cpu.hook_add(UC_HOOK_CODE, sound, begin=addr, end=addr)
        c.cpu.mem_write(addr, b'\xcb')

    for room, start, stop, skip, expected in (
            (14, 0x29, 0x32, {0x2a:0x2f}, [(3, -115)]),
            (12, 0x2a, 0x37, {0x2a:0x2f}, [(0, 116)]),
            (65, 0x6d, 0x7a, {0x6d:0x72}, [(0, 115)]),
            (70, 0x2c, 0x32, {}, [(0, -111), (0, -115)]),
            (77, 0x27, 0x70, {0x2a:0x6d}, [(0, -115), (0, 111)])):
        block = 'OC_0184' if room == 14 else 'EN'
        c.cpu.mem_write(0x40000, c.records[room, block][2][0 if room == 14 else 6:])

        def visit(n, pc, base):
            # Aislar el gesto de salida, la consulta isSoundRunning y la
            # preparación de objetos y guiones de la cubierta.
            if pc == stop:
                c.jump(8191)
            elif pc in skip:
                c.jump(skip[pc])

        c.on_instruction = visit
        for playing in ([False, True] if room in (12, 65) else [False]):
            c.time = 0
            c.write(0x6006, start)
            c.write(0x7730, int(playing))
            output.clear()
            for _ in range(3):
                c.step()
                if c.events[-1][2] == 8191:
                    break
            require(c.events[-1][2] == 8191 and output == ([] if playing else expected), (room, output))
            print(block, room, 'activo' if playing else 'entrada', output)


def main():
    voices = list(snapshots(28))
    require(len(voices) == 358 and voices[-1] == ' - - -', 'fin del 28')
    effect = samples(len(voices))
    music = ScoreDriver().measure(115)
    require(music[0] == [115, 1282384, 2558058] and music[1][0] == 6802, 'reloj de 115')
    print('AD 28, fin en', effect, 'muestras. AD 115, ataque y vueltas', music[1][0], *music[0][1:])
    pages = captions()
    jumps = [None, 27, 90, 111, 114, 174, 237, 402, 705]
    print('Escape en pasos de guion', jumps)
    for fixed in (1, 0):
        starts = [scene(fixed, t, effect, music[0][1], pages) for t in jumps]
        print('VAR_FIXEDDISK', fixed, 'inicio de 115', starts)

    rec = Clock().records
    ladder = rec[14, 'OC_0184'][2]
    require(ladder[0x25:] == bytes.fromhex('9101000c 80 91010003 c0 bc5e00 246f0009ffffffff00'), 'OC 184')
    entries()
    require(rec[9, 'OC_0111'][2][0x1e:] == bytes.fromhex('24b8000effffffff00'), 'OC 111')
    entry = rec[14, 'EN'][2][6:]
    require(entry[0x3f:] == bytes.fromhex('a833000400 0c825e00 0c0193 0c036e 00'), 'precarga')
    print('OC 184 corta el tema a los 3 pasos. OC 111 y EN de 14 solo precargan el recurso.')


if __name__ == '__main__':
    main()
