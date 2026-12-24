"""Ejecuta la selección y la impresión de SC, LS y OC sin imponer una fuente.

La máquina se inicia de nuevo para las dos entradas del prólogo. Solo se
despachan los opcodes indicados, con los recursos de fuente y pantalla ya en
memoria. Las posiciones anteriores a cada print se dan como datos de entrada.
"""
import argparse
from struct import pack
import subprocess
import sys

from PIL import Image
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_BP, UC_X86_REG_CS, UC_X86_REG_DI,
                               UC_X86_REG_DS, UC_X86_REG_IP, UC_X86_REG_SI,
                               UC_X86_REG_SP, UC_X86_REG_SS)

from analizar import ROOT, unpack
from bloques import children, index_disks, read_block, require, transform

DS = 0x197B0
sys.path.insert(0, str(ROOT / 'tests'))
from tipografia import speech_pattern


def reunion_targets(records):
    """Distancia de walkActorToActor y límite de las cajas originales de LF 83."""
    from marcha import prepare, order
    script = records[83, 'LS_0201'][2][7:]
    hero, lady = 245, 40
    positions = {}
    for at, message in ((0x40c, 0x415), (0x42d, 0x435), (0x44a, 0x453), (0x464, 0x46c),
                        (0x480, 0x489), (0x496, 0x49e), (0x4b6, 0x4bf), (0x4cf, 0x4d7)):
        # Para probar la rutina se usan dos ranuras 1 y 2, sin cargar trajes.
        command = script[at:at+4]
        ego = command == bytes.fromhex('8d01000a')
        require(ego or command == bytes.fromhex('4d0a0100'), ('acercamiento', at))
        source, target = (hero, lady) if ego else (lady, hero)
        vm = prepare(source, 121, 0 if ego else 1, 83, None)
        vm.cpu.mem_write(vm.DS + 0x3d1e, pack('<H', target))
        vm.cpu.mem_write(vm.DS + 0x3d92, pack('<H', 121))
        vm.cpu.reg_write(UC_X86_REG_SI, 1)
        vm.cpu.reg_write(UC_X86_REG_DI, 2)
        vm.cpu.reg_write(UC_X86_REG_BP, 0xe000)
        vm.cpu.mem_write(0x3dffe, pack('<H', script[at+4]))
        vm.run(0x8295, 0x82e6)
        destination = vm.read(0x563a), vm.read(0x59e2)
        frames = order(vm, *destination)
        require(frames[-1][:2] == destination, ('llegada', at, destination))
        positions[message] = destination[0]
        if ego:
            hero = destination[0]
        else:
            lady = destination[0]
    return positions


def verify(image, records, prologue):
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 0x100000)
    cpu.mem_write(0, image)
    cpu.reg_write(UC_X86_REG_DS, DS >> 4)
    cpu.reg_write(UC_X86_REG_SS, DS >> 4)

    def word(address, value=None):
        if value is None:
            return int.from_bytes(cpu.mem_read(DS + address, 2), 'little')
        cpu.mem_write(DS + address, pack('<H', value & 65535))

    def byte(address, value=None):
        if value is None:
            return cpu.mem_read(DS + address, 1)[0]
        cpu.mem_write(DS + address, bytes([value]))

    def run(start, end):
        cpu.reg_write(UC_X86_REG_CS, 0)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.reg_write(UC_X86_REG_BP, 0xf100)
        cpu.emu_start(start, end, count=2000000)
        require(cpu.reg_read(UC_X86_REG_IP) == end, (hex(start), hex(end)))

    def step(room, key, pc):
        header = 0 if key.startswith('OC') else 7 if key.startswith('LS') else 6
        cpu.mem_write(0x40000, records[room, key][2][header:])
        cpu.mem_write(DS + 0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)

    def skip_name(c, address, size, data):
        # ActorOps(Name) usa un bloque temporal. Consumir el argumento.
        pc = word(0x6f5a)
        name = bytes(c.mem_read(0x40000 + pc, 32)).index(0)
        word(0x6f5a, pc + name + 1)
        c.reg_write(UC_X86_REG_IP, 0x99b4)

    cpu.hook_add(UC_HOOK_CODE, skip_name, begin=0x98d0, end=0x98d0)
    # No hay gestor de memoria, redibujado de trajes ni presentación física.
    # CEE conserva la escritura de los rectángulos antes de saltar la reserva.
    for address in (0x56ee, 0xd80a, 0xe4c6):
        cpu.mem_write(address, b'\xcb')
    cpu.hook_add(UC_HOOK_CODE, lambda c, *args: c.reg_write(UC_X86_REG_IP, 0xdcf),
                 begin=0xd31, end=0xd31)
    run(0x8bf, 0x8cb)
    cpu.reg_write(UC_X86_REG_SI, 0)
    run(0x9fd, 0xa54)
    for actor in range(1, 13):
        cpu.mem_write(DS + 0xf004, pack('<HH', actor, 1))
        run(0xa62, 0xaf6)
        require(byte(0x3db4 + actor) == 0, ('Init', actor))
    for face in (1, 2, 4):
        res = (ROOT / f'MONKEY/90{face}.LFL').read_bytes()
        start = 0x80000 + face * 0x2000
        word(0x6f94 + 4*face, start >> 4)
        cpu.mem_write(start + 6, res[21:])
        cpu.mem_write(DS + 0x73d9 + 16*face, res[6:21])
    word(0x6f70, 0x5000)
    word(0x6f80, 0x7000)
    word(0x6f90, 0x6000)
    word(0x4ec2, 65535)
    word(0x7740, 12)
    byte(0x6000, 255)

    def select(script, pc, expected):
        step(10, script, pc)
        require(word(0x742a) == expected, (script, hex(pc), word(0x742a)))

    select('SC_0001', 0x5b, 2)
    for pc in (0x61e, 0x655, 0x65a):
        step(10, 'SC_0001', pc)
    if prologue:
        step(10, 'SC_0001', 0x76c)
        require((word(0x3b98), word(0x3b9c)) == (0, 200), 'pantalla completa')
        for pc, face in ((0x105, 4), (0x1a1, 2), (0x1fe, 4), (0x4c1, 2),
                         (0x55f, 4), (0x6f4, 2), (0x93b, 4), (0xa2b, 2)):
            select('SC_0149', pc, face)
    step(10, 'SC_0001', 0x7a5)
    require((word(0x3b98), word(0x3b9a), word(0x3b9c)) == (0, 320, 144), 'SetScreen')
    select('SC_0022', 0, 1)
    select('SC_0022', 0x33a, 2)
    for pc in (0x7f6, 0x802):
        step(10, 'SC_0001', pc)

    def room(number, camera=0):
        for pc in (5, 10):
            step(10, 'SC_0007', pc)
        cpu.mem_write(DS + 0x4f78, bytes([number, number]))
        for address in (0x3950, 0x21dc, 0x30d2):
            word(address, camera + 160)

    def position(actor, x, y):
        byte(0x5be7 + actor, byte(0x4f78))
        word(0x3d1a + actor*2, x)
        word(0x3d8e + actor*2, y)

    room(38)
    # Las cuarenta columnas BM ocupan el mismo rectángulo desde la fila 0.
    disk = (ROOT / 'MONKEY/DISK01.LEC').read_bytes().translate(transform)
    lf, = (b for _, t, b in children(disk, 6)
           if t == b'LF' and int.from_bytes(b[6:8], 'little') == 38)
    ro = read_block(lf, 8)[1]
    bm = next(i for i, t, _ in children(ro, 6) if t == b'BM')
    cpu.mem_write(0x40000, ro)
    byte(0x227e, 144)
    word(0x394c, 0)
    word(0x4cb8, 1)
    word(0x7742, 11)
    for col in range(40):
        word(0x34b0, col)
        cpu.mem_write(DS + 0xf004, pack('<HHH', bm + 6, 0x4000, col))
        run(0x4566, 0x478a)
    with Image.open(ROOT / 'assets/backgrounds/0038.png') as background:
        for address in (0x50006, 0x70006):
            require(bytes(cpu.mem_read(address, 46080)) == background.tobytes(), 'fondo 38')

    total = frames = 0

    def show(key, pc, actor, x, y, ink):
        nonlocal total, frames
        number = byte(0x4f78)
        cursor = 0
        messages = []
        while True:
            cpu.mem_write(0x50006, b'\xfe' * 46080)
            cpu.mem_write(0x60006, bytes(5760))
            cpu.mem_write(0x70006, b'\xfe' * 46080)
            if not cursor:
                step(number, key, pc)
            else:
                while word(0x5978):
                    cpu.reg_write(UC_X86_REG_DI, 6)
                    run(0x423, 0x42f)
                cpu.ctl_flush_tb()
                run(0xa2cc, 0xa4f6)
                cpu.ctl_flush_tb()
            source = (number, key, hex(pc), cursor)
            if actor != 255:
                require(byte(0x3db4 + actor) == 0, ('selector propio', source))
            require((word(0x742a), word(0x726e), byte(0x563f)) == (2, 2, 2), ('fuente', source))
            state = (word(0x7762), word(0x5108), word(0x536c), byte(0x38bc))
            require(state == (actor, x, y, ink), (source, state))
            end = byte(0x6156)
            data = bytes(cpu.mem_read(DS + 0x2fd2 + cursor, end - cursor))
            more = byte(0x4ddd) == 255
            stop = b'\xff\x03' if more else b'\0'
            require(data.endswith(stop), ('fin', source, data))
            raw = data[:-len(stop)]
            require(word(0x5978) == 60 + 3*len(raw.replace(b'\r', b'')), ('reloj', source))
            pixels = {i: c for i, c in enumerate(cpu.mem_read(0x50006, 46080)) if c != 254}
            text = raw.decode('cp850').replace('\r', ' ')
            expected = {j*320+i: ink if v == 1 else 0
                        for (i, j), v in speech_pattern(text, x, y).items()}
            require(expected == pixels, (source, raw, len(expected), len(pixels)))
            total += len(pixels)
            frames += 1
            messages.append((3*((word(0x5978) + 5)//6), text))
            if prologue and not (key == 'LS_0201' and pc > 0x141):
                print(f'{number} {key} {pc:04X}+{cursor} actor {actor} '
                      f'({x},{y}) tinta {ink} reloj {word(0x5978)} VGA {len(pixels)}')
            if not more:
                return messages
            cursor = end

    step(38, 'LS_0200', 0x18)
    position(1, 154, 106)
    position(2, 107, 106)
    for pc in (0x46, 0x8c, 0xbe, 0xd9, 0xf8, 0x11e, 0x174, 0x1e0, 0x22c, 0x255, 0x296, 0x2a9):
        if pc == 0x255:
            position(1, 244, 106)
        if pc in (0x46, 0xbe, 0xf8, 0x1e0, 0x255, 0x2a9):
            show('LS_0203', pc, 1, 154 if pc < 0x255 else 240, 26, 15)
        else:
            show('LS_0203', pc, 2, 107, 26, 7)
    require(frames == 25, 'apertura')
    select('SC_0017', 0xc7, 1)
    select('SC_0017', 0x151, 2)
    position(1, 154, 106)
    show('LS_0202', 0x329, 2, 107, 26, 7)
    show('LS_0202', 0x6be, 1, 154, 26, 15)

    room(33, camera=144)
    position(1, 268, 132)
    show('OC_0438', 0x10a, 1, 124, 52, 15)
    room(42)
    position(1, 252, 128)
    show('LS_0203', 0x44, 1, 240, 48, 15)
    show('LS_0208', 0x88, 255, 160, 8, 11)
    show('LS_0211', 0x2f, 255, 160, 70, 15)
    room(83)
    step(83, 'SC_0062', 0x16)
    position(9, 176, 121)
    comparison = []
    for pc in (0x4a, 0x7f, 0xbd, 0x120, 0x162, 0x1df):
        for duration, text in show('SC_0062', pc, 9, 176, 41, 12):
            comparison.append((-1, len(comparison), 176, 0, duration,
                               *map(ord, text.replace(chr(15), '™'))))
    require(len(comparison) == 8, 'SC 62')
    from marcha import walk
    sheriff = walk(176, 345, 0)
    require(len(sheriff) == 22, 'salida del sheriff')
    comparison.extend((-2, i, *row[:3]) for i, row in enumerate(sheriff, 1))
    step(83, 'LS_0201', 0x26)
    script = records[83, 'LS_0201'][2][7:]
    destinations = reunion_targets(records)
    for value in range(5):
        word(0x7730 + 2*272, value)
        step(83, 'LS_0201', 0xa9)
        target = word(0x6f5a)
        require(target == (0xb0 if value == 4 else 0xec), ('Var[272]', value, target))
        row = 0
        hero, lady = 245, 20
        for pc in (0x80, target, 0x141, 0x158, 0x16a, 0x199, 0x1cb, 0x224, 0x242, 0x267,
                   0x305, 0x333, 0x391, 0x3e2, *destinations, 0x4ea, 0x4fc, 0x513, 0x522,
                   0x54c, 0x575, 0x5d5, 0x651, 0x683, 0x6a5, 0x6c5, 0x72f, 0x741):
            ego = script[pc] == 0xd8
            require(ego or script[pc:pc+2] == b'\x14\x0a', ('hablante', pc))
            if pc == 0x391:
                lady += 20
            if pc == 0x6c5:
                lady = 200
            if pc == 0x72f:
                hero += 15
            if pc in destinations:
                if ego:
                    hero = destinations[pc]
                else:
                    lady = destinations[pc]
            actor, x, ink = (1, hero, 15) if ego else (10, lady, 13)
            position(actor, x, 121)
            messages = show('LS_0201', pc, actor, max(80, min(x, 240)), 41, ink)
            for duration, text in messages:
                comparison.append((value, row, x, int(ego), duration, *map(ord, text)))
                row += 1
        require(row == 44, ('páginas', value, row))
    # LS 202. Actor 10 se desplaza una unidad después de cada cesión.
    run(0xe4a, 0xe62)
    for pc in (0x8, 0xe):
        step(83, 'LS_0202', pc)
    position(10, 75, 58)
    for pc in (0x25, 0x2a):
        step(83, 'LS_0202', pc)
    for cycle in range(1, 92):
        for pc in (0x2f, 0x35, 0x3a, 0x3f, 0x46):
            step(83, 'LS_0202', pc)
        require(word(0x3d1a + 20) == (75-cycle) % 65536, ('barco', cycle, word(0x3d1a + 20)))
        require(word(0x38c2 + 20) == 256-cycle, ('escala', cycle, word(0x38c2 + 20)))
        require(word(0x6f5a) == (0x4d if cycle == 91 else 0x2f), ('fin', cycle))
    step(83, 'LS_0203', 0x30)
    position(2, 60, 121)
    show('LS_0203', 0xff, 2, 80, 41, 7)
    select('SC_0017', 0x1fe, 1)
    select('SC_0017', 0x2b2, 2)
    word(0x7730 + 2*193, 120)
    for pc, target in ((0x255, 0x25a), (0x3cc, 0x3d3), (0x3d3, 0x3d8),
                       (0x406, 0x252), (0x255, 0x2bb)):
        step(83, 'LS_0203', pc)
        require(word(0x6f5a) == target, ('Bit 448', hex(pc), hex(word(0x6f5a))))
    show('LS_0203', 0x3d8, 2, 80, 41, 7)
    step(83, 'LS_0200', 0x4d)
    position(3, 168, 121)
    show('LS_0200', 0xfe, 3, 168, 41, 13)
    step(83, 'LS_0200', 0x264)
    show('LS_0200', 0x269, 255, 160, 8, 13)
    step(83, 'LS_0204', 7)
    position(7, 210, 121)
    show('LS_0204', 0x211, 7, 210, 41, 11)
    show('LS_0205', 0xd, 1, 130, 50, 15)
    # La siguiente tirada de LS 201 no elimina el texto. A2CC lo retira
    # al agotarse el contador, cuatro ciclos después de la décima cesión.
    room(35, 160)
    byte(0x6000, 0)
    word(0x7734, 320)
    step(35, 'LS_0201', 0x2e)
    show('LS_0201', 0x39, 255, 152, 70, 10)
    for cycle in range(1, 16):
        cpu.reg_write(UC_X86_REG_DI, 6)
        run(0x423, 0x42f)
        if cycle <= 10:
            step(35, 'LS_0201', 0x4b + cycle)
        if cycle == 10:
            step(35, 'LS_0201', 0x56)
            step(35, 'LS_0201', 0x00)
            step(35, 'LS_0201', 0x04)
        cpu.ctl_flush_tb()
        run(0xa2cc, 0xa5ca)
        cpu.ctl_flush_tb()
        pixels = sum(x != 254 for x in cpu.mem_read(0x50006, 46080))
        require(word(0x5978) == max(0, 84-6*cycle), ('reloj del vendedor', cycle))
        require(pixels == (376 if cycle < 14 else 0), ('graznido', cycle, pixels))
    return frames, total, comparison


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--comparar', help='Ejecutable de prueba pueblo')
    args = parser.parse_args()
    image, _ = unpack((ROOT / 'MONKEY/MONKEY.EXE').read_bytes())
    records = index_disks(ROOT / 'MONKEY')
    frames, total, expected = verify(image, records, True)
    require(verify(image, records, False) == (frames, total, expected), 'entrada sin prólogo')
    if args.comparar:
        out = subprocess.check_output([args.comparar, '--muelle-83'], text=True)
        for actual, ref in zip(out.splitlines(), expected, strict=True):
            require(tuple(map(int, actual.split())) == ref, (actual, ref))
        print('Coinciden 8 páginas del sheriff, 22 ciclos de su marcha y 220 páginas de la reunión con C++')
    print(f'Dos entradas, cada una con {frames} páginas y {total} píxeles VGA. Fondo de 46080 píxeles en ambas páginas.')


if __name__ == '__main__':
    main()
