"""Mide las cesiones y las demoras de las salas del barco en la edición aportada."""
from struct import pack
import json
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_SP
from cartela_vga import CaptionVGA
from capas_marcha import costume
from marcha import prepare, order, advance, Original
from profundidad import table
from reloj_mirador import ROOT, DS, message_clock, require


def timeline(room, name, start, stop, *, keep=(), skip=None, cycles=300, param=0, local1=0):
    """El planificador, las esperas y los saltos proceden de la imagen DOS.

    Sustituye la carga del recurso por el bloque del disco ya en memoria.
    En las posiciones de skip se omiten efectos externos y se sigue desde
    la dirección indicada. La ejecución acaba antes de despachar stop.
    """
    cpu, records, run, word, _ = message_clock()
    start_byte = {'LS':7, 'SC':6, 'OC':0}[name[:2]]
    code = records[room, name][2][start_byte:]
    cpu.mem_write(0x40000, code)
    skip = skip or {}
    events = []

    def w(at, v):
        cpu.mem_write(DS+at, pack('<H', v))

    def load(uc, *_):
        w(0x7704, 0)
        w(0x7706, 0x4000)
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(uc, *_):
        pc = word(0x6f5a)-1
        if pc in keep or pc == stop:
            events.append((pc, tick, word(0x6262), word(0x6264)))
        if pc == stop:
            uc.reg_write(UC_X86_REG_IP, 0x64d7)
        elif pc in skip:
            w(0x6f5a, skip[pc])
            uc.reg_write(UC_X86_REG_IP, 0x652a)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(DS+0x6052, bytes(20))
    cpu.mem_write(DS+0x6053, b'\2')
    cpu.mem_write(DS+0x60b7, b'\2')
    cpu.mem_write(DS+0x606a, bytes(4))
    cpu.mem_write(DS+0x44e3, b'\0')
    w(0x60cc, int(name[3:]))
    w(0x6006, start)
    w(0x6008, 0)
    w(0x6262, param)
    w(0x6264, local1)
    w(0x7756, 6)
    w(0x7730+2*100, param)
    for tick in range(0, 3*cycles, 3):
        if tick:
            w(0x2ed0, 24)
            run(0x3e8, 0x423)
        run(0x649c, 0x64d7)
        if events and events[-1][0] == stop:
            return events
    raise AssertionError((room, name, start, stop, events[-3:]))


def timers():
    # SC 105, desde las parejas de cambios de paleta hasta el salto.
    changes = {0x45:0x5c, 0x5d:0x74, 0x75:0x8c, 0x8d:0xa4, 0xa5:0xb0,
               0xb1:0xb6, 0xb7:0xbc, 0xbd:0xc2}
    marks = timeline(14, 'SC_0105', 0x45, 0xc3, keep=changes, skip=changes)
    require([t for _, t, *_ in marks] == list(range(0, 25, 3)), marks)
    print('SC 105 · cambio de paleta o escala', [t for _, t, *_ in marks[:-1]])
    for room, script, start, stop, ticks, skip in (
            (14, 'SC_0105', 0xd8, 0xdc, 18, {}),
            (14, 'SC_0105', 0xe4, 0xe8, 63, {}),
            (14, 'SC_0105', 0x109, 0x10d, 63, {}),
            (14, 'SC_0105', 0x119, 0x11d, 33, {}),
            (14, 'SC_0105', 0x1ff, 0x203, 18, {}),
            (14, 'SC_0105', 0x221, 0x225, 123, {}),
            (14, 'LS_0200', 0xe, 0xf, 3, {}),
            (14, 'LS_0200', 0x1d, 0, 3, {}),
            (14, 'LS_0201', 0x17, 0x30, 48, {0x23:0x2c}),
            (14, 'LS_0202', 0, 4, 18, {}),
            (19, 'LS_0206', 5, 6, 3, {}),
            (19, 'LS_0251', 0xb, 0x2a, 135, {0x23:0x26}),
            (19, 'SC_0104', 0x2f, 0x59, 117, {0x37:0x3a}),
            (63, 'SC_0120', 0x14a, 0x14b, 3, {}),
            (63, 'SC_0120', 0x161, 0x175, 60, {}),
            (63, 'SC_0120', 0x23b, 0x244, 15, {0x23c:0x240}),
            (97, 'SC_0119', 0xc, 0x10, 33, {}),
            (97, 'SC_0119', 0x25, 0x29, 93, {}),
            (97, 'SC_0119', 0x114, 0x118, 243, {})):
        event = timeline(room, script, start, stop, skip=skip)[-1]
        require(event[1] == ticks, (room, script, hex(start), event, ticks))
        print(f'{room:02} {script} {start:04x}–{stop:04x} · {ticks} pasos')
    waits = [timeline(14, 'LS_0202', 0xbd, 0xc0, param=120+16*n)[-1][1] for n in range(16)]
    require(waits == [3*((120+16*n)//6+1) for n in range(16)], waits)
    print('LS 202 · demoras tras el mensaje', waits)
    # El bucle original calcula y, escala, incrementos y condición final.
    events = timeline(19, 'SC_0104', 0x80, 0xdd, keep=(0x94,0xcf),
                      skip={0x94:0x9a,0xcf:0xd5})
    poses = [(t, y, scale) for (_, t, y, _), (_, t2, _, scale)
             in zip(events[::2], events[1::2]) if t == t2 and t < 60]
    require(events[-1][:2] == (0xdd, 60) and len(poses) == 20, events)
    require([t for t, _, _ in poses] == list(range(0, 60, 3)), poses)
    print('SC 104 · (paso, y, escala)', poses)
    return poses


def animation(number, face, commands, sound=0):
    """Ejecuta la selección de capas y la consulta de sonido posterior al dibujo."""
    vm = prepare(100, 100, face, 19, 0)
    cpu = vm.cpu
    paint = costume(vm, number, face)
    cpu.mem_write(DS+0x44c8, bytes([sound]))
    cpu.mem_write(DS+0x51e0, bytes(13))
    frames, sounds = [], []

    def emit(uc, *_):
        sp = uc.reg_read(UC_X86_REG_SP)
        sounds.append((3*len(frames), int.from_bytes(uc.mem_read(0x30000+sp+4, 2), 'little')))

    # La orden de inicio se registra antes de la reproducción física.
    cpu.hook_add(UC_HOOK_CODE, emit, begin=0x8148, end=0x8148)
    cpu.mem_write(0x8148, b'\xcb')
    for pose, cycles in commands:
        cpu.mem_write(0x3f004, pack('<H', pose*4+face))
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.mem_write(DS+0x7713, b'\1')
        vm.run(0xd80a, 0xd928)
        for _ in range(cycles):
            layers = paint()[1]
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            vm.run(0xbc60, 0xbcac)
            # Al terminar un traje estático no se vuelve a pintar.
            frames.append(layers or frames[-1])
    return frames, sounds


def costumes():
    cases = [(49, 0, [(9, 31)]), (83, 2, [(6, 20)]), (80, 2, [(6, 8), (7, 31)]),
             (68, 0, [(6, 21), (7, 4)]), (68, 1, [(6, 21), (7, 4)]),
             (84, 2, [(6, 60)]), (110, 2, [(3, 12)]), (81, 2, [(6, 24), (7, 21)])]
    result = {}
    for number, face, moves in cases:
        frames, sounds = animation(number, face, moves, 29 if number == 80 else 0)
        require(sounds == ([(99, 29)] if number == 80 else []), (number, sounds))
        if number == 80:
            require(frames[33:35] == [((0,23),), ((0,24),)], frames)
        if number == 49:
            require(all(row == ((2, (3,4,5,6,1)[i%5]),) for i, row in enumerate(frames)), frames)
        if number == 83:
            require(all(row == ((0,i%2),) for i, row in enumerate(frames)), frames)
        if number == 68:
            require(frames[12:22] == [((0,2),(1,3))]*10 and
                    frames[-3:] == [((0,9),),((0,9),),((0,6),)], (number,face,frames))
            if face:
                require(result[number] == frames, 'Lectura hacia la izquierda o derecha')
        result[number] = frames
        print(f'CO {number} · {len(frames)} ciclos, sonidos {sounds}')
    return result


def captions():
    vga = CaptionVGA()
    result = {}
    for key, x in [('sailing',20), ('plan',20), ('faint',10), ('courseSoup',20), ('days',20)]:
        room, name, book = ((97, 'SC_0119', 'zarpar') if key in ('sailing','plan')
                            else (14, 'SC_0105', 'sopa'))
        text = json.loads((ROOT/f'game/dialogues/{book}.json').read_bytes())[key][0]
        raw = text.replace('{continuar}', '').encode('cp850')
        code = vga.records[room, name][2][6:]
        require(raw in code, key)
        lines, timer, pixels = vga.draw(raw, x, 20, 14, 320-x)
        require(timer == 60 + 3*sum(map(len, lines)), key)
        result[key] = (lines, timer, pixels)
        print(key, [len(t) for t in lines], timer, len(pixels))
    return result


def interrupted_fuse(pose, count):
    """Reproducir la salida y el regreso que llaman 2D5C y 3248.

    Se usa la primera ranura para el actor inmóvil de clase 150/148, con
    el recurso de traje ya en memoria. Solo se omite su carga en 35F4.
    """
    vm = prepare(252,82,2,19,6,True)
    cpu = vm.cpu
    paint = costume(vm,81,2)
    cpu.mem_write(DS+0x6233, b'\1')
    cpu.mem_write(DS+0x4d40, pack('<H',0x5a00))
    cpu.mem_write(DS+0x5a51, b'\1')
    cpu.mem_write(0x35f4, b'\xcb')
    cpu.mem_write(DS+0x2e92, b'\1')
    cpu.mem_write(0x3f004, pack('<H',pose*4+2))
    cpu.reg_write(UC_X86_REG_SP,0xf000)
    vm.run(0xd80a,0xd928)
    for _ in range(count):
        paint()
    for addr, target in ((0xbb80,0), (0xbaf6,1)):
        cpu.mem_write(0x3f000, pack('<HHH',0x7000,0,1))
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(addr,0x7000,limit=50000)
        require(cpu.mem_read(DS+0x6233,1)[0] == target, hex(addr))
    result = []
    for _ in range(12):
        action, layers = paint()
        require(action == pose, action)
        result.append(layers[0][1] if layers else result[-1])
    return tuple(result)


def movement(room, x, y, zone, face, tx, ty):
    """Carga la tabla de escala original antes de iniciar la marcha."""
    vm = prepare(x, y, face, room, zone)
    paint = costume(vm, 1, face)
    data = json.loads((ROOT/f'game/rooms/{room:04}.json').read_bytes())
    vm.cpu.mem_write(vm.DS+0x3123, bytes([zone]))
    for i, row in enumerate(data['scaling']):
        if row[1] == row[3]:
            continue
        scale = table(Original(), row)
        segment = 0x4300+i*0x10
        vm.cpu.mem_write(segment*16+6, scale)
        vm.cpu.mem_write(vm.DS+0x6fb2+i*4, pack('<HH', 0, segment))
    vm.cpu.mem_write(vm.DS+0x38c4, pack('<H', data['areas'][zone]['scale']))
    return order(vm, tx, ty, paint)


def sun_directions():
    """OC 194, 0036–0043. Girar a 246 y activar la pose 3 antes de la frase."""
    _, records, *_ = message_clock()
    for face in range(4):
        vm = prepare(164,137,face,15,10)
        paint = costume(vm,1,face)
        cpu = vm.cpu
        cpu.mem_write(DS+0x7740,pack('<H',13))
        cpu.mem_write(DS+0x7732,pack('<H',1))
        cpu.mem_write(DS+0x6000,b'\1')
        cpu.mem_write(0x40000,records[15,'OC_0194'][2])
        cpu.mem_write(DS+0x7713,b'\1')
        for pc, next_pc in ((0x36,0x3b),(0x3b,0x3f),(0x3f,0x43)):
            cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
            vm.run(0x64fe,0x652a,limit=50000)
            require(cpu.mem_read(DS+0x6f5a,2) == pack('<H',next_pc), pc)
        frames = advance(vm,paint)
        require([f[2] for f in frames] == ([2,2],[2,2],[2],[0,2,2])[face], (face,frames))
        for i in range(3):
            yield (face,3*(1+i),*frames[min(i,len(frames)-1)][:3])


def compare(exe, captions, flight):
    output = subprocess.check_output([exe, '--mar'], text=True).splitlines()
    trace = {}
    for row in output:
        key, *data = row.split()
        trace.setdefault(key, []).append(tuple(map(int, data)))
    count = 0
    for key, (_, _, pixels) in captions.items():
        values, = trace.pop(key)
        actual = dict(zip(values[::2], values[1::2], strict=True))
        require(actual == pixels, (key, len(actual.items() ^ pixels.items())))
        count += len(pixels)
    print(f'{count} píxeles VGA idénticos en {len(captions)} cartelas, incluida la tinta del contorno')
    for key, args in [('galley', (14,197,126,1,3,197,136)), ('deck', (19,164,79,6,3,326,121))]:
        steps = movement(*args)
        native = trace.pop(key)
        for i, (frame, sample) in enumerate(zip(steps, native, strict=True), 1):
            require(sample[:5] == (3*i, *frame[:4]), (key, i, sample, frame))
            require(sample[5] == (0 if key == 'galley' else min(192, 8*i)), (key, i, sample))
        print(f'{key} · {len(steps)} ciclos de posición, orientación y zona idénticos')
    require(trace.pop('land') == [(105,)], 'retorno de LS 206')
    require(trace.pop('sun') == list(sun_directions()), 'OC 194, orientación al mirar de frente')
    print('OC 194 · cuatro giros desde (164,137) coinciden tras la cesión de SC 2')
    restored = trace.pop('fuse')
    require(len(restored) == 45, 'interrupciones de la mecha')
    for i, row in enumerate(restored, 1):
        pose, count = (6,i) if i<=24 else (7,i-24)
        require(row == interrupted_fuse(pose,count), (pose,count,row))
    print('CO 81 · 45 interrupciones y 540 celdas idénticas al reaparecer en cubierta')
    require(trace.pop('flight') == [(t+i, y, scale) for t, y, scale in flight for i in range(3)],
            'vuelo')
    require(not trace, trace.keys())
    print('SC 104 · los 20 pares de altura y escala se mantienen los 60 pasos previstos')


if __name__ == '__main__':
    flight = timers()
    costumes()
    pages = captions()
    if len(sys.argv) > 1:
        compare(sys.argv[1], pages, flight)
