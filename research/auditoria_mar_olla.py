"""Cacerola de LF 14. Comparar ambos órdenes con auditoria_mar.cpp --olla."""
import argparse
from collections import Counter
from pathlib import Path
import subprocess

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from contraste_mar import Machine, SeleccionDOS, clear, hover, press, install
from ordenes_barco import DS, children, require
from reloj_barco import animation, timeline

POT = 176
ROUTES = {80: 0x3b, 81: 0x4e, 175: 0xe7, 88: 0x29, 105: 0x2b, 251: 0x38,
          182: 0x30, 108: 0x32, 409: 0x81, 391: 0xf4, 904: 0x27}
ITEMS = (88, 105, 251, 182, 108, 409, 391, 904)


def prepare():
    scene = SeleccionDOS(14)
    require(scene.hit(196, 94) == POT, 'clic en cacerola')
    m = Machine()
    bx, = [b for _, tag, b in children(scene.room, 6) if tag == b'BX']
    m.cpu.mem_write(0x42000, bx[6:])
    m.value(0x2fce, 0x5100)
    m.value(0x5100, 0)
    m.value(0x5102, 0x4200)
    m.byte(0x4f78, 14)
    m.byte(0x5be8, 14)
    m.byte(0x6233, 1)
    m.var(1, 1)
    m.var(8, 13)
    n = len(scene.ids)
    for at, size in ((0x3eac, 1), (0x4126, 2*n), (0x446d, n),
                     (0x3fc8, 2*n), (0x4054, 2*n), (0x40df, n)):
        m.cpu.mem_write(DS+at, bytes(scene.cpu.mem_read(DS+at, size)))
    m.load(14, 'EN')
    for j in range(4):
        m.step(0x1d+7*j)
    # setOwnerOf pide volver a cargar el bloque. Ya se encuentra en 4000.
    m.value(0x7704, 0)
    m.value(0x7706, 0x4000)
    def resident(cpu, *_):
        cpu.reg_write(UC_X86_REG_IP, 0x65a6)
    m.cpu.hook_add(UC_HOOK_CODE, resident, begin=0x65b8, end=0x65b8)
    return m


def select(m, obj, reverse):
    room, = [r for r, k in m.records if k == f'OC_{obj:04}']
    install(m, room, obj, 0)
    pot = install(m, 14, POT, 1)
    m.load(10, 'SC_0002')
    m.local(0, 8)
    m.local(1, POT)
    require(m.step(0x16a) == 0x171 and m.var(0) == 0xad, 'verbo OC 176')
    m.value(0x34c6, 0)
    m.byte(0x456a+POT, 15)
    m.var(134, obj)
    clear(m)
    if reverse:
        require(press(m, 1, 101) is None and m.var(110) != 0, ('objeto primero', obj))
        hover(m, POT)
        require(press(m, 2) == (8, obj, POT), ('clic en la cacerola', obj))
    else:
        hover(m, POT)
        require(press(m, 2) is None and m.var(110) == 130, 'cacerola pendiente')
        require(press(m, 1, 101) == (8, POT, obj), ('clic en la bolsa', obj))
    for first, second, a, b in ([(obj, POT, 1, 15)] if reverse else [])+[(POT, obj, 15, 1)]:
        require(m.route(first, second, a, b) == (0x2d9, POT), ('marcha', obj))
        require(m.step(0x2d9) == 0x2de, 'walkActorToObject')
        feet = m.word(0x2eea), m.word(0x2efe)
        m.value(0x3d1c, feet[0])
        m.value(0x3d90, feet[1])
        require(m.step(0x2e2) == 0x2e9 and m.var(0) == 0, ('distancia', obj))
        pc = m.until(0x2e9, {0x382, 0x39a, 0x2f0})
        if first == obj:
            require(pc == 0x39a and m.var(7) == obj, ('despacho', obj))
            m.local(0, POT)
            m.load(room, f'OC_{obj:04}')
            # El verbo de la cacerola ya se comprobó. Registrar la orden
            # de reenvío en el bloque de cada objeto de inventario.
            require(m.sentence(ROUTES[obj]) == (8, POT, obj), ('reenvío', obj))
        else:
            require(pc == 0x382, ('gesto ausente', obj))
            pose = m.local(6)
            require(m.step(0x395) == 0x39a and m.var(7) == POT, 'VAR_ME')
    return pose, pot[17] & 3, *feet

def response(m, obj, before, known):
    def bit(i, value=None):
        mask = 1 << (i % 8)
        offset = 0x4d44+i//8
        if value is not None:
            v = m.byte(offset)
            m.byte(offset, v | mask if value else v & ~mask)
        return bool(m.byte(offset) & mask)

    bit(531, known)
    for i in range(8):
        bit(427+i, before & (1 << i))
    m.var(259, before.bit_count())
    m.value(0x34c4, 0)  # La ranura temporal solo sirve para resolver el verbo.
    m.load(14, 'OC_0176')
    if before:
        require(m.step(0x134) == 0x13b, 'cacerola ya usada')
    m.local(0, obj)
    code = m.records[14, 'OC_0176'][2]
    pc, sound, text = 0xad, 0, ''
    for _ in range(80):
        if pc in (0x477, 0x47a):
            break
        if code[pc] == 0xd8:
            end = code.index(0, pc+2)
            text = code[pc+2:end].decode('cp850')
            pc = end+1
        elif code[pc] == 0x1c:
            sound = code[pc+1]
            pc += 2
        else:
            pc = m.step(pc)
    else:
        raise AssertionError(('sin salida', obj, hex(pc)))
    mask = sum(1 << i for i in range(8) if bit(427+i))
    owner = m.byte(0x456a+obj) & 15
    require(m.var(259) == mask.bit_count(), 'suma de ingredientes')
    require(bit(531) == bool(known), 'perder el papel no borra el conocimiento')
    require(m.step(0x35) in (0x3e, 0x81), 'aspecto de la cacerola')
    stirred = int(m.word(0x6f5a) == 0x3e)
    start = int(pc == 0x477)
    if start:
        require(code[pc:pc+3] == b'\x0a\x69\xff' and sound == 31, 'arranque de SC 105')
        sc = m.records[14, 'SC_0105'][2][6:]
        require(sc[0x32:0x36] == b'\x3c\x1f\x1c\x1c', 'parar 31 y pedir 28')
        sound = sc[0x35]
        text = sc[0x3e:sc.index(0, 0x3e)].decode('cp850')
    return mask, owner, stirred, start, sound, text


def test(text):
    m = prepare()
    initial = bytes(m.cpu.mem_read(DS, 65536))
    wait = timeline(10, 'SC_0002', 0x38c, 0x390)[0][1]
    require(wait == 12, 'gesto')
    frames = animation(1, 3, [(10, wait//3)])[0]
    require(all(dict(frame)[0] == 39 for frame in frames), 'celda')
    cases = set()
    states = Counter()
    for line in text.splitlines():
        require(line.startswith('P '), 'salida nativa')
        obj, before, reverse, known, *out = map(int, line.split()[1:])
        m.cpu.mem_write(DS, initial)
        case = (obj, before, reverse, known)
        cases.add(case)
        pose, face, x, y = select(m, obj, reverse)
        mask, owner, dirty, start, sound, message = response(m, obj, before, known)
        if not start:
            # SC 4 acepta Mirar con la voz del objeto aún activa.
            m.var(3, 255 if message else 0)
            m.var(111, 10)
            m.var(181, 0)
            m.load(10, 'SC_0011')
            m.until(0, {0x19})
            require(press(m, 1, 9) is None and m.var(107) == 9, 'recuperar Mirar')
            require(m.var(3) == (255 if message else 0), 'el verbo no corta el texto')
            states['control'] += 1
        states['finales'] += start
        states['retirados'] += owner == 0
        states['reenvíos'] += reverse
        states['mensajes'] += bool(message)
        expected = [wait, pose, face, 39, x, y, mask, owner, dirty, start, sound, *map(ord, message)]
        require(out == expected, ('respuesta', case, out[:11], expected[:11],
                                  ''.join(map(chr, out[11:])), message))
    require(len(cases) == 44, len(cases))
    require(all((obj, 255 ^ (1 << i), order, 1) in cases
                for i, obj in enumerate(ITEMS) for order in range(2)), 'ocho finales en ambos órdenes')
    print('SC 2 · pie (197,126), gesto 10, dirección 3, celda 39 durante', wait, 'pasos')
    print('OC 176 ·', len(cases), 'casos', dict(states))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('exe', type=Path)
    args = parser.parse_args()
    test(subprocess.check_output([args.exe.resolve(), '--olla'], text=True))
