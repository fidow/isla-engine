"""LS 204 de la sala 70, desde el menú hasta la llamada del rescate.

Se preparan el estado al abrir cada menú y las posiciones de entrada.
El planificador mide las esperas, la rutina de marcha resuelve los trayectos
y los trajes se ejecutan por separado. Véase research/bob.md.
"""
from struct import pack, unpack
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_DI

from reloj_mirador import DS, message_clock, require
from tiempos_final import Clock, times
from tiempos_cuevas import cliff_route, compare, sequence


def reading():
    """A422 y 0423 con el texto del verbo 121 del segundo menú."""
    cpu, records, run, word, glyphs = message_clock(face=2)
    label = records[70, 'LS_0204'][2][7+0x39c+9:].split(b'\0')[0]
    glyphs.clear()
    for addr in (0x5108, 0x3e92):
        cpu.mem_write(DS+addr, pack('<H', 110))
    cpu.mem_write(DS+0x3246, b'\1')
    cpu.mem_write(DS+0x6156, b'\0')
    cpu.mem_write(DS+0x2fd2, label+b'\0\0')
    run(0xa422, 0xa4f2)
    rendered = bytes(cpu.mem_read(DS+0x2fd2,len(label)))
    require(rendered.replace(b'\r',b' ')==label and rendered.replace(b'\r',b'')==glyphs,
            (label, glyphs, rendered))
    for cycles in range(1, 100):
        cpu.reg_write(UC_X86_REG_DI, 6)
        run(0x423, 0x42f)
        if not word(0x5978):
            # SC 14, tras WaitForMessage se ejecutan dos breakHere antes
            # de comunicar la elección a LS 204 mediante la variable 193.
            return cycles + times(10, 14, 0x100, 0x105, {0x102:0x105})[0x105]
    raise AssertionError(label)


def menu(pc, wait, initial, extra):
    """Desde el primer getRandomNr(1) en una ranura, sin gestos simultáneos."""
    c = Clock()
    c.add(70, 204, 1, pc)
    c.cpu.mem_write(0x40000+8191, b'\x80')
    registers = (0x544c, 0x5564)
    for addr, value in zip(registers, initial):
        c.cpu.mem_write(DS+addr, pack('<I', value))
    c.write(0x7730+193*2, 0)
    c.write(0x7730+278*2, 0)
    selected = []

    def state():
        return tuple(unpack('<I', c.cpu.mem_read(DS+a, 4))[0] for a in registers)

    def visit(script, at, base):
        if at in (0x41e, 0x453, 0x49d, 0x4c1):
            selected.append(at)
            c.jump(8191)

    c.on_instruction = visit
    for _ in range(wait):
        c.step()
    before = state()
    if pc != 0x3f0:
        return before
    for _ in range(extra):
        c.step()
    c.write(0x7730+193*2, 121)
    c.step()
    require(len(selected) == 1 and sum(at == pc for _, _, at in c.events) == wait+extra,
            (pc, wait, selected, c.events[-6:]))
    return (*before, extra*3, selected[0], c.word(0x7730+278*2), *state())


def menus(exe):
    duration = reading()
    expected = {}
    seeds = ((0xa943de35, 0x37a9ed27), (7, 32), (14325, 49632))
    for index, pc in enumerate((0x1d1, 0x3f0, 0x633, 0x862)):
        for seed in seeds:
            waits = range(16) if pc == 0x3f0 else (1, 2, 11, 34)
            for wait in waits:
                expected[(index, wait, *seed)] = menu(pc, wait, seed, duration)
    commands = ''.join('bobMenu '+' '.join(map(str, key))+'\n' for key in expected)
    output = subprocess.check_output([exe], input=commands, text=True).splitlines()
    for (key, reference), line in zip(expected.items(), output, strict=True):
        actual = tuple(map(int, line.split()))
        require(actual == reference, (key, actual, reference))
    replies = [row[3] for row in expected.values() if len(row) > 2]
    require(set(replies) == {0x41e, 0x453, 0x49d, 0x4c1}, replies)
    print(len(expected), 'esperas en cuatro menús,', len(replies), 'protestas,',
          len(set(replies)), 'ramas. Lectura y cesiones en', duration*3, 'pasos.')


def reaction():
    """De 0B38 a 0BD1. Se dejan avanzar los bucles y el cálculo de las escalas."""
    c = Clock()
    c.add(70, 204, 1, 0xb38)
    c.cpu.mem_write(0x40000+8191, b'\x80')
    skip = {0xb38:0xb3c, 0xb3e:0xb40, 0xb40:0xb46, 0xb46:0xb4a,
            0xb55:0xb59, 0xb5d:0xb61, 0xb69:0xb6d, 0xb71:0xb74, 0xb78:0xb7c,
            0xb94:0xb9a, 0xb9a:0xba0, 0xbab:0xbb0, 0xbb0:0xbb3, 0xbb6:0xbb9,
            0xbb9:0xbbd, 0xbc1:0xbc5, 0xbcb:0xbd1, 0xbd1:8191}
    scales = {}
    events = {}

    def visit(script, pc, base):
        if pc == 0xb94:
            scales[c.time] = c.word(base+4)
        if pc in skip:
            events[pc] = c.time
            c.jump(skip[pc])

    c.on_instruction = visit
    for _ in range(110):
        c.step()
        if c.events[-1][2] == 8191:
            break
    require(len(scales) == 11 and 0xbd1 in events, (events, scales))
    scales[events[0xbab]] = 255
    scales[events[0xbb6]] = -1
    code = c.records[70, 'LS_0204'][2][7:]
    poses = {events[pc]:code[pc+3] for pc in (0xb46, 0xb55, 0xb5d, 0xb69, 0xb78, 0xbb9, 0xbc1)}
    bob = {0:3, events[0xb71]:code[0xb73], events[0xbb0]:code[0xbb2]}
    stop = events[0xbd1]
    hero_layers = list(sequence(101, 1, poses, stop))
    bob_layers = list(sequence(54, 1, bob, events[0xbb6]))
    scale = 255
    for cycle in range(stop):
        scale = scales.get(cycle, scale)
        hero = (*hero_layers[cycle], -1) if cycle >= events[0xb46] else ()
        other = (*bob_layers[cycle], -1) if scale >= 0 else ()
        for _ in range(3):
            yield (*hero, scale, *other)


def paths():
    # 022D y 02D5. En ambas amenazas se separa la duración de las réplicas.
    before = times(70, 204, 0x22d, 0x24c, {0x22d:0x233, 0x233:0x237})[0x24c]
    after = times(70, 204, 0x2d5, 0x2e9, {0x2d9:0x2dd, 0x2e3:0x2e9})
    for _ in range(2):
        poses = {0:6, before+after[0x2d9]:11}
        for row in sequence(101, 1, poses, before+after[0x2e9]):
            for _ in range(3):
                yield (*row, -1)

    def walk(start, target):
        for t, (x, y, *_) in enumerate(cliff_route(start, target, 1), 1):
            yield (3*t, x, y)

    for protests in (False, True):
        for herman in (False, True):
            target = (87 if herman else 124, 98)
            if protests:
                yield from walk((110, 96), (92, 98))
                if not herman:
                    yield from reaction()
                yield from walk((92, 98), target)
            else:
                yield from walk((110, 96), target)


if __name__ == '__main__':
    menus(sys.argv[1])
    print(compare(sys.argv[1], 'bobReaction', paths()), 'muestras de trajes, escala y marcha.')
