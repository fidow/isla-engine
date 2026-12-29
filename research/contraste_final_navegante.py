"""SC 107, 108 y el regreso de SC 137 en la edición VGA del usuario.

Se omiten el intercambio de recursos, los textos y la cámara de carga. El
planificador, getActorCostume, getActorWalkBox, animateCostume(245),
WaitForActor y B81C se ejecutan en la copia. Las duraciones de SC 137
aislado excluyen EN 70 y LS 200. Para el tiempo hasta recuperar el
control véase auditoria_final_navegante.py y tests/debug.cpp.
"""
from functools import lru_cache
import json

from tiempos_final import Clock, DS, ROOT, require


def bit(c, number, value=True):
    addr = DS+0x4d44+number//8
    mask = 1 << (number%8)
    data = c.cpu.mem_read(addr, 1)[0]
    c.cpu.mem_write(addr, bytes([data | mask if value else data & ~mask]))


@lru_cache(None)
def costume(suit):
    return next((ROOT/'src/salas').rglob(f'CO_{suit:04}')).read_bytes()


def actor(c, face, zone, suit):
    c.write(0x7738, 70)
    for addr, value in ((0x4e25,face),(0x4dcf,0),(0x5be8,70),(0x4f78,70),(0x3d35,suit),
                        (0x2e92,1),(0x4f55,zone),(0x3109,zone),(0x3123,zone)):
        c.byte(addr, value)
    c.write(0x38c4, 255)
    c.write(0x3d1c, 114)
    c.write(0x3d90, 111)
    for i, base in enumerate((0x1d86,0x6158,0x7250,0x44d6,0x728e), 1):
        c.byte(base+1, i)
    for addr, val in ((0x2fce,0x5100),(0x5100,0),(0x5102,0x4a00)):
        c.write(addr, val)
    c.cpu.mem_write(0x4a000, next((ROOT/'src/salas').glob('*/LE/LF_0070/RO/BX')).read_bytes()[6:])
    if suit not in (1, 92):
        return
    raw = costume(suit)
    require(len(raw) < 0x4000, suit)
    c.cpu.mem_write(0x46000, raw)
    c.write(0x5278, 0x5200)
    c.write(0x5200+4*suit, 0)
    c.write(0x5202+4*suit, 0x4600)
    c.cpu.mem_write(DS+0x6910, bytes([255])*128)
    for action in (1,3):
        c.write(0xf004, action*4+face)
        c.run(0xd80a, 0xd928)
    require(c.cpu.mem_read(DS+0x4e25,1)[0] == face, face)


def measure(script, face, zone=5, suit=None, worn=False, known=False, held=False, slot=1):
    c = Clock()
    if script == 137:
        c.add(25, 137, slot, 0xc0a)
        c.add(25, 108)
        c.write(0x6240+34*slot, 4)
        c.write(0x6240+34*slot+6, int(held))
    else:
        c.add(25, script, slot)
    c.cpu.mem_write(0x40000+8191, b'\x80')
    actor(c, face, zone, suit if suit is not None else (1 if script == 107 else 92))
    bit(c, 426, script != 107)
    bit(c, 357, worn)
    bit(c, 555, known)

    def visit(n, pc, base):
        if n == 137:
            skip = {0xc0a:0xc28, 0xc29:0xc2c, 0xc47:0xc4d, 0xc51:8191}
        elif n == 107:
            skip = {0xc:8191, 0x62:0x67, 0x8d:0xa4, 0xae:0xfe,
                    0xfe:0x108, 0x10c:0x110, 0x115:8191, 0x20d:8191}
        else:
            skip = {0x35:0x3c, 0x5a:0x61}
            if script == 108:
                skip.update({0x13:8191, 0x1f:8191, 0x2b:8191, 0x61:8191})
        if pc in skip:
            c.jump(skip[pc])

    c.on_instruction = visit
    for _ in range(24):
        c.step()
        if c.events[-1][2] == 8191:
            events = {(n, pc): t*3 for t, n, pc in c.events}
            if script == 137:
                require(c.word(0x7770) == 4, 'restauración del guion de verbos')
            return events, c.cpu.mem_read(DS+0x4e25,1)[0]
        if c.cpu.mem_read(DS+0x4dcf, 1)[0]:
            c.byte(0x2e92, 1)
            c.run(0xb81c, 0xb83d)
    raise AssertionError(c.events[-8:])

def check():
    source = Clock().records[25, 'SC_0107'][2][6:]
    lines = json.loads((ROOT/'game/dialogues/playa.json').read_bytes())
    for pc, key in ((0x0c,'navigatorUnavailable'), (0xae,'navigatorCollar')):
        require(source[pc:pc+2] == b'\xd8\x0f', key)
        message = source[pc+2:].split(b'\0')[0].decode('cp850')
        require(lines[key] == [message], (message, key))
    for suit in (51, 79, 92):
        events, _ = measure(107, 1, suit=suit, worn=True)
        require((107, 0x0c) in events and (107, 0x8d) not in events, suit)
    for worn, known in ((False,False), (True,False), (True,True)):
        events, _ = measure(107, 1, worn=worn, known=known)
        require(((107, 0x8d) in events) == worn, events)
        require(((107, 0xae) in events) == (worn and not known), events)
        if worn and not known:
            require(events[107, 0xae] == 3, events)
    print('SC 107. Tres trajes rechazados, tres estados del collar y dos textos verificados')
    for zone in (8, 9, 12):
        events, _ = measure(107, 1, zone)
        require((107, 0x20d) in events and (107, 0xfe) not in events, events)
        events, _ = measure(108, 1, zone)
        require((108, 0x55) not in events, events)
        events, _ = measure(137, 1, zone)
        require((108, 0x55) not in events and events[137, 0xc4f] == 24, events)
    print('Zonas 8, 9 y 12. SC 137 aislado, 24 pasos con las manos libres y sin cambio de traje')
    for face, delay in enumerate((0,3,6,6)):
        draw, after = measure(107, face)
        stow, end = measure(108, face)
        require(after == end == int(face != 0), (face, after, end))
        require((draw[107,0xfe], draw[107,0x115]) == (delay, delay+12), draw)
        require((stow[108,0x55], stow[108,0x5a]) == (delay, delay+3), stow)
        for slot in (1, 2):
            for held in (True, False):
                # Si se saca la cabeza al hablar, la orientación inicial al
                # volver es la que dejó SC 107 en la prueba anterior.
                events, _ = measure(137, face if held else after, held=held, slot=slot)
                steps = 21 if held else (27+3*after)-3*(slot-1)
                require(events[137,0xc42] == events[137,0xc4f] == steps, events)
                require(((108, 0x55) in events) != held, events)
    print('SC 107 y 108. Giro de 0, 3, 6 y 6 pasos antes de los 12 de sacar o los 3 de guardar')
    print('SC 137 sin EN 70. 16 muestras, 21 pasos con la cabeza en la mano y 27 o 30 si la saca al hablar')
    print('En la otra asignación de ranuras, SC 108 termina tres pasos antes para el padre')


if __name__ == '__main__':
    check()
