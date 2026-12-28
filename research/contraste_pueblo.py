"""Compara los fondos de LF 36 y 31 y los trajes completos de los caniches y del vertido."""
from argparse import ArgumentParser
from pathlib import Path
from struct import pack, unpack_from
from subprocess import check_output, run
from tempfile import TemporaryDirectory

from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_SP

from bloques import children, require, root, transform
from capas_marcha import atlas, costume
from marcha import prepare
from objetos_dos import Sprite
from objetos_sueltos import Room, script
from pasos import Original
from planos_vga import unpack_pixels
from profundidad import table
from reloj_pueblo import Clock, DS, Parallel
from seleccion_dos import SeleccionDOS


def background(room):
    data = {tag: body for _, tag, body in children(SeleccionDOS(room).room, 6)}
    size = unpack_from('<HH', data[b'HD'], 6)
    colors = data[b'PA'][8:]
    require(size == (320, 144) and len(colors) == 768, ('sala', room))
    palette = [colors[i:i+3] + b'\xff' for i in range(0, 768, 3)]
    return palette, unpack_pixels(data[b'BM'][6:], *size)


def idle():
    yard = Parallel(36, 'LS_0202', ((4, 7), (5, 15), (6, 11), (7, 14), (8, 12)))
    for _ in range(96):
        yard.draws.clear()
        yard.cycle()
        yield tuple(yard.draws)


def sequence(*durations):
    for pose, count in durations:
        yield (pose,)
        for _ in range(count-1):
            yield ()


class PlainMeal(Clock):
    """LS 201 entrega la carne normal y arranca cinco LS 202 en el mismo ciclo."""

    def __init__(self):
        super().__init__(36, 'LS_0201', 0x10, ['LS_0202'])

    def dispatch(self, uc, *args):
        slot = uc.mem_read(DS+0x6000, 1)[0]
        n = self.word(0x60ca+2*slot)
        pc = self.word(0x6f5a)-1
        if n == 201:
            if pc in (0x4d, 0x54, 0x5b):
                self.draws.append(self.scripts[n][pc+2])
            # Escena, consulta de clase, cinco arranques concurrentes y cierre.
            if pc in (0x10, 0x62, 0x1b0, 0x1b9, 0x1c2, 0x1cb, 0x1d4, 0x1dd, 0x1e7):
                self.events.append((self.tick, n, pc))
                return
        if n == 202:
            if pc in (0, 0x1d):
                return
            if pc == 0x10:
                self.draws.append(self.word(0x6240+34*slot))
        super().dispatch(uc, *args)


def plain_meal():
    yard = PlainMeal()
    commands = []
    for _ in range(73):
        yard.draws.clear()
        yard.cycle()
        commands.append(tuple(yard.draws))
    for pc in (0x62, 0x1b0, 0x1b9, 0x1c2, 0x1cb, 0x1d4, 0x1e7):
        require(yard.at(201, pc) == [61], ('LS 201', hex(pc)))
    changes = [(i, poses) for i, poses in enumerate(commands) if poses]
    require(changes == [(18, (9,)), (29, (10,)), (40, (11,)), (65, (4, 7)),
                        (67, (8,)), (68, (5, 6))], changes)
    dogs = Sprite(36, 19, 68, 142, 2)
    for cycle, page in enumerate(frames(dogs, commands)):
        if cycle >= 61:
            yield page


def delays():
    """Probar las duraciones, al margen de qué sorteos las producen en una partida."""
    dogs = prepare(68, 142, 2, 36, 0)
    paint = costume(dogs, 19, 2)
    cpu = dogs.cpu

    def pose(n):
        cpu.mem_write(DS+0x2e92, b'\x01')
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.mem_write(0x3f004, pack('<H', 4*n+2))
        dogs.run(0xd80a, 0xd928)

    def frame(old):
        redraw = cpu.mem_read(DS+0x7713, 1)[0]
        _, cells = paint()
        if not redraw:
            return old
        layers = [-1]*16
        for layer, value in cells:
            layers[layer] = value
        return layers

    previous = None
    for cmd, count in ((9, 11), (10, 11), (11, 21)):
        pose(cmd)
        for _ in range(count):
            previous = frame(previous)

    # Mismo estado del traje al reanudar las cinco instancias de LS 202.
    state = cpu.context_save()
    data = bytes(cpu.mem_read(DS, 0x10000))
    for key in range(1024):
        cpu.mem_write(DS, data)
        cpu.context_restore(state)
        visible = previous
        for cycle in range(8):
            for i in range(5):
                if cycle == 4+((key >> (2*i)) & 3):
                    pose(4+i)
            visible = frame(visible)
            yield [key, 3*cycle, *visible]


def frames(actor, commands):
    # La sonda Sprite dibuja sobre una página vacía para poder comparar el alfa.
    # Con 7713 a cero se mantiene la página previa, aunque el reloj siga avanzando.
    vm = actor.actor
    page = None
    for poses in commands:
        for pose in poses:
            vm.cpu.mem_write(vm.DS+0x2e92, b'\x01')
            actor.pose(pose)
        redraw = vm.cpu.mem_read(vm.DS+0x7713, 1)[0]
        rendered = actor.draw()
        if redraw:
            page = rendered
        require(page is not None, 'primer dibujo')
        yield page


def hatch():
    vm = Room(31)
    init = script(31, 'LS_0201')
    require(init[0x36:0x40] == bytes.fromhex('5d0400019600019500ff'), 'clases de Otis')
    otis = Sprite(31, 13, 54, 125, 1)
    # La zona tiene profundidad cero. LS 201 activa 22 y 21 en el actor 4,
    # representado en la primera ranura, y B917 elige el plano de recorte.
    actor = otis.actor
    for action in (150, 149):
        actor.cpu.reg_write(UC_X86_REG_SI, 1)
        actor.cpu.reg_write(UC_X86_REG_DI, action)
        actor.run(0x9a58, 0x9aa9)
    code = script(31, 'LS_0209')
    require(code[0x5a4:0x5b5] == bytes.fromhex('80 07a30101 11040a 808080 1304070c0dff'), 'LS 209')
    for cycle in range(5):
        if cycle == 0:
            page = vm.draw()
            actor.cpu.mem_write(0x60006+5760, page[1])
        elif cycle == 1:
            require(vm.dispatch(code, 0x5a5) == 0x5a9, 'abrir la mirilla')
            page = vm.draw()
            require(vm.orders == [419], 'objeto 419')
            actor.cpu.mem_write(0x60006+5760, page[1])
            otis.pose(10)
        elif cycle == 4:
            otis.pose(12)
        indices = otis.draw()
        require(indices[320*101+61] == otis.empty and page[0][320*101+61] == 38, 'barrote')
        yield bytes(a if a != otis.empty else b for a, b in zip(indices, page[0], strict=True))


def check(source, label, colors, pages, empty=None, width=320):
    table = colors.copy()
    if empty is not None:
        table[empty] = bytes(4)
    opaque = count = 0
    different = []
    for count, page in enumerate(pages, 1):
        require(len(page) == 320*144, 'dimensiones')
        expected = b''.join(map(table.__getitem__, page))
        found = source.read(len(expected))
        require(len(found) == len(expected), (label, 'página incompleta', count))
        if width < 320:
            # La mirilla ocupa la zona izquierda. La primera antorcha empieza en X=96.
            expected = b''.join(expected[i:i+width*4] for i in range(0, len(expected), 320*4))
            found = b''.join(found[i:i+width*4] for i in range(0, len(found), 320*4))
        opaque += width*144 if empty is None else len(page)-page.count(empty)
        if found != expected:
            positions = [i for i in range(0, len(found), 4) if found[i:i+4] != expected[i:i+4]]
            first = positions[0]
            y, x = divmod(first//4, width)
            different.append((count, len(positions), (x, y), expected[first:first+4].hex(),
                              found[first:first+4].hex()))
    require(not different, (label, len(different), 'página, diferencias, (x,y), DOS, Isla', different[:4]))
    print(label, count, f'× {width}×144 RGBA,', opaque, 'píxeles opacos')


def compare(source):
    for disk, suits in ((3, (13, 47)), (4, (19,))):
        data = (root/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
        for suit in suits:
            require(atlas(suit)[0] in data, ('traje original', suit))
    colors, bg = background(36)
    check(source, 'Fondo LF 36', colors, [bg])
    dogs = Sprite(36, 19, 68, 142, 2)
    check(source, 'Reposo', colors, frames(dogs, idle()), dogs.empty)
    meal = sequence((9, 11), (10, 11), (11, 21), (13, 15))
    check(source, 'Comida y sueño', colors, frames(dogs, meal), dogs.empty)
    check(source, 'Carne sin pétalo', colors, plain_meal(), dogs.empty)
    colors, bg = background(31)
    check(source, 'Fondo LF 31', colors, [bg])
    sa = next(b for _, tag, b in children(SeleccionDOS(31).room, 6) if tag == b'SA')
    scales = table(Original(), unpack_from('<hhhh', sa, 6))
    require((scales[127], scales[120]) == (238, 207), 'escalas de la cárcel')
    grog = Sprite(31, 47, 98, 127, 0, scale=scales[127])
    pour = sequence((3, 9), (6, 3), (7, 22))
    check(source, 'Vertido', colors, frames(grog, pour), grog.empty)
    code = script(31, 'SC_0067')
    require(code[0x32b:0x337] == bytes.fromhex('930100012fff 80 91010006 80'), 'pose 6')
    require(code[0x348:0x35a] == bytes.fromhex('1104f5 80 07a30101 11040a 808080 91010007'), 'pose 7')
    grog = Sprite(31, 47, 194, 120, 0, scale=scales[120])
    pour = sequence((3, 1), (6, 5), (7, 31))
    check(source, 'Segunda celda', colors, frames(grog, pour), grog.empty)
    check(source, 'Mirilla', colors, hatch(), width=96)
    require(not source.read(1), 'páginas adicionales')


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('sonda', type=Path, help='ejecutable de research/contraste_pueblo.cpp')
    parser.add_argument('--esperas', action='store_true', help='solo las 1.024 combinaciones de LS 202')
    args = parser.parse_args()
    if args.esperas:
        rows = check_output([args.sonda.resolve(), '--esperas'], text=True).splitlines()
        for expected, line in zip(delays(), rows, strict=True):
            require(expected == list(map(int, line.split())), ('LS 202', expected, line))
        print('LS 202, 1.024 combinaciones, 8.192 ciclos de capas y 22.528 recargas de los canales')
        return
    with TemporaryDirectory(dir=args.sonda.resolve().parent) as tmp:
        output = Path(tmp)/'paginas.rgba'
        run([args.sonda.resolve(), output], check=True)
        with output.open('rb') as source:
            compare(source)


if __name__ == '__main__':
    main()
