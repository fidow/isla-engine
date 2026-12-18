"""Órdenes loadRoomWithEgo de los discos y trayectos de entrada a la explanada y al poblado."""
import json
from struct import pack, unpack_from
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_DI, UC_X86_REG_BP

from marcha import Original, ROOT, prepare, begin_order, order, require
from profundidad import table
from reloj_mirador import DS, message_clock
from sonda_cuevas import project


def first_line(walk_ticks):
    cpu, records, run, word, _ = message_clock()
    segments = {214: 0x4000, 213: 0x4100}
    for script, segment in segments.items():
        cpu.mem_write(segment*16, records[25, f'LS_{script:04}'][2][7:])

    def number():
        return word(0x60ca+2*(word(0x6000) & 255))

    def load(uc, *_):
        cpu.mem_write(DS+0x7704, pack('<HH', 0, segments[number()]))
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    # Se omiten el plano, la colocación ya medida y el dibujo del texto.
    # El planificador ejecuta la espera, el lanzamiento de LS 213 y sus pausas.
    heard = []

    def dispatch(uc, *_):
        pc = word(0x6f5a)-1
        key = number(), pc
        if key == (213, 7):
            heard.append(tick)
            uc.reg_write(UC_X86_REG_IP, 0x64d7)
            return
        skip = {(214, 7): 0x43, (214, 0x46): 0x47, (213, 0): 5}
        if key in skip:
            cpu.mem_write(DS+0x6f5a, pack('<H', skip[key]))
            uc.reg_write(UC_X86_REG_IP, 0x652a)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(DS+0x6052, bytes(20))
    for addr, value in ((0x6053, 2), (0x60b7, 2), (0x4e00, 200), (0x4f78, 25), (0x4dcf, 2)):
        cpu.mem_write(DS+addr, bytes([value]))
    for addr, value in ((0x60cc, 214), (0x6006, 6), (0x6008, 0), (0x32d2, 1),
                        (0x7756, 6), (0x7740, 13), (0x7732, 1)):
        cpu.mem_write(DS+addr, pack('<H', value))
    for tick in range(0, 150, 3):
        cpu.mem_write(DS+0x4dd3, bytes([2 if tick < 3+walk_ticks else 0]))
        run(0x649c, 0x64d7)
        if heard:
            return heard[0]
    raise ValueError('LS 213 no habló')


def transitions():
    cpu, records, run, word, _ = message_clock()
    cpu.mem_write(DS+0x7732, pack('<H', 1))
    rows = json.loads((ROOT/'research/conexiones.json').read_bytes())
    direct = [r for r in rows if r.get('directo')]
    require(len(direct) == 26, len(direct))
    count = dynamic = 0
    for row in rows:
        if 'entrada' not in row:
            continue
        name = row['bloque']
        raw = records[row['archivo'], name][2]
        pc = int(row['posicion'], 16) + {'OC': 0, 'SC': 6, 'LS': 7}[name[:2]]
        variable = not isinstance(row['entrada'], int)
        if variable:
            require((name, row['entrada'], row['destino']) ==
                    ('SC_0118', 'Local[0]', 'Local[1]'), row)
        require(raw[pc] == (0xe4 if variable else 0x24), row)
        cpu.mem_write(0x40000, raw[pc:pc+9])
        for case in (direct if variable else [row]):
            entry, room = case['entrada'], case['destino']
            if variable:
                cpu.mem_write(DS+0x6000, bytes(1))
                cpu.mem_write(DS+0x6240, pack('<HH', entry, room))
                dynamic += 1
            else:
                count += 1
            cpu.mem_write(DS+0x6f5a, pack('<HH', 0, 0x4000))
            # Detener 7B16 antes de cargar otra sala. DI y [BP-6] son la marcha posterior.
            run(0x64fe, 0x7b87)
            bp = cpu.reg_read(UC_X86_REG_BP)
            target = [cpu.reg_read(UC_X86_REG_DI), word(bp-6)]
            require(word(0x777c) == entry and cpu.mem_read(DS+0x5be8, 1)[0] == room
                    and target == (row['caminar'] or [65535, 65535]), (row, target))
            physical = 58 if room >= 200 else room
            obj = records[physical, f'OC_{entry:04}'][2]
            scene = json.loads((ROOT/f'game/rooms/{physical:04}.json').read_bytes())
            door = next(o for o in scene['objects'] if o['id'] == entry)
            require(tuple(door['approach']) == unpack_from('<hh', obj, 13)
                    and door['facing'] == obj[17] & 3, (room, entry))
    require((count, dynamic) == (156, 26), (count, dynamic))
    print('OK 156 viajes fijos y 26 pares de entrada y sala en SC 118')
    # SC 43 espera ocho ciclos antes de comprobar si Guybrush sigue en la sala.
    companion = records[21, 'SC_0043'][2][6:]
    require(companion[0x180:0x188] == bytes([0x80])*8, 'espera del mono')
    require(companion[0x1a1:0x1a8] == bytes.fromhex('2d 02 0c 0e 02 8b 00'), 'entrada por 139')
    cpu.mem_write(0x40000, companion)
    for room, expected in ((12, 0x194), (5, 0x1a8)):
        cpu.mem_write(DS+0x5be8, bytes([room]))
        cpu.mem_write(DS+0x6f5a, pack('<HH', 0x188, 0x4000))
        for _ in range(2):
            run(0x64fe, 0x652a)
        require(word(0x6f5a) == expected, ('SC 43', room, word(0x6f5a)))
    welcome = records[25, 'LS_0214'][2][7:]
    require(welcome[:8] == bytes.fromhex('0c 09 65 0c 01 65 80 40'), 'inicio LS 214')
    require(welcome[0x3c:0x47] == bytes.fromhex('9e 01 00 b5 01 88 00 ae 01 05 c0'),
            'destino de Guybrush y espera del actor 5')
    require(records[25, 'LS_0213'][2][12:14] == bytes([0x80])*2, 'inicio LS 213')
    hosts = []
    # LS 214 coloca a los tres anfitriones antes de darles las órdenes.
    for index in range(3):
        actor = 5-index
        put = 0x0f+9*index
        walk = 0x2a+6*index
        require(welcome[put:put+5] == bytes([0x2d, actor, 25, 1, actor]), ('posición', actor))
        require(welcome[walk:walk+2] == bytes([0x1e, actor]), ('orden', actor))
        start = unpack_from('<hh', welcome, put+5)
        goal = unpack_from('<hh', welcome, walk+2)
        frames = list(march(25, actor, start, 1, goal))
        require(len(frames) == 20 and frames[-1][2:4] == goal, (actor, frames))
        for facing in (0, 2, 3):
            alternate = list(march(25, actor, start, facing, goal))
            require([f[:4] for f in frames] == [f[:4] for f in alternate], (actor, facing))
        hosts.append(frames)

    require(welcome[0x47:0x4a] == bytes.fromhex('0a d5 ff'), 'inicio de LS 213')
    require(records[25, 'LS_0213'][2][14:16] == bytes([0x14, 5]), 'voz del portavoz')
    speech = first_line(hosts[0][-1][1])
    return [r for r in direct if r['destino'] in (12, 25)], hosts, speech


def walk_in(row, welcome=False):
    scene = row['destino']
    room = json.loads((ROOT/f'game/rooms/{scene:04}.json').read_bytes())
    door = next(o for o in room['objects'] if o['id'] == row['entrada'])
    return march(scene, row['objeto'], door['approach'], door['facing'] ^ 1,
                 row['caminar'], welcome)


def march(scene, actor_id, start, facing, target, welcome=False):
    room = json.loads((ROOT/f'game/rooms/{scene:04}.json').read_bytes())
    x, y = start
    vm = prepare(x, y, facing, scene, 0)
    cpu = vm.cpu
    cpu.mem_write(vm.DS+0x2e92, bytes([1]))
    if scene == 12:
        for i in range(9, 13):
            cpu.mem_write(0x42001+20*i+17, bytes([128 if actor_id == 64 else 0]))
    cpu.mem_write(0x43006, table(Original(), room['scaling'][0]))
    cpu.mem_write(vm.DS+0x6fb2, pack('<HH', 0, 0x4300))
    x, y, zone = project(vm, x, y)
    for address in (0x4f55, 0x3109, 0x3123):
        cpu.mem_write(vm.DS+address, bytes([zone]))
    for address, value in ((0x3d1c, x), (0x3d90, y), (0x38c4, room['areas'][zone]['scale']),
                           (0x4fc2, 8), (0x4ffe, 2)):
        cpu.mem_write(vm.DS+address, pack('<H', value))
    yield actor_id, 0, x, y, facing
    if welcome:
        # advance llama al observador después del primer ciclo de marcha.
        redirected = False

        def redirect():
            nonlocal redirected
            if not redirected:
                redirected = True
                begin_order(vm, 437, 136)

        frames = order(vm, *target, paint=redirect)
    else:
        frames = order(vm, *target)
    for tick, frame in enumerate(frames, 1):
        yield actor_id, 3*tick, *frame[:3]


if __name__ == '__main__':
    entries, hosts, speech = transitions()
    if len(sys.argv) > 1:
        result = subprocess.check_output([sys.argv[1], '--entradas-plaza'], text=True)
        expected = [frame for row in sorted(entries, key=lambda e: e['objeto']) if row['destino'] == 12 for frame in walk_in(row)]
        require(len(expected) == 25, len(expected))
        village, = [r for r in entries if r['objeto'] == 78]
        result += subprocess.check_output([sys.argv[1], '--entradas-aldea'], text=True)
        for welcome, cycles in ((False, 27), (True, 34)):
            frames = list(walk_in(village, welcome))
            require(len(frames) == cycles+1, (welcome, len(frames)))
            for frame in frames:
                expected.append(frame)
                tick = frame[1]
                if welcome and tick:
                    for path in hosts:
                        actor, _, x, y, _ = path[min(tick//3-1, len(path)-1)]
                        expected.append((actor, tick, x, y, int(tick >= speech)))
        for frame, line in zip(expected, result.splitlines(), strict=True):
            require(frame == tuple(map(int, line.split())), (frame, line))
        print('OK cuatro entradas y tres anfitriones, muestras', len(expected), 'primera frase', speech)
