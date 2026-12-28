"""Compara el turno de SC 124 a 125 y sus hijos con la salida de contraste_final.cpp.

Cada getRandomNr recibe el par que Isla prepara para esa tirada a partir de
su semilla local. La copia ejecuta el sorteo y decide el destino y las poses.
No se presupone que dos partidas sin controlar el azar sigan la misma ruta.
"""
from struct import pack
import subprocess
import sys

from tiempos_final import Clock, DS, ROOT, camera, coins, require


STATIONS = {870: (206, 147), 871: (274, 107), 872: (70, 126)}
ROOMS = (59, 43, 32, 83)


def draw_state(c, seed):
    """Expandir la semilla guardada del motor. El intérprete hace la extracción."""
    seed = (seed + 0x9e3779b9) & 0xffffffff
    word = (seed ^ (seed >> 16)) * 0x85ebca6b & 0xffffffff
    word ^= word >> 13
    c.cpu.mem_write(DS+0x544c, pack('<I', word))
    c.cpu.mem_write(DS+0x5564, pack('<I', word ^ 0x37a9ed27))
    return seed


def first_arrival():
    c = Clock()
    c.add(78, 126, 1, 0x2b)
    c.byte(0x5be8, 59)
    c.cpu.mem_write(0x40000+8191, b'\x80')
    c.on_instruction = lambda n, pc, b: c.jump(8191) if pc == 0x32 else None
    c.step()
    return c.word(0x3d1c), c.word(0x3d90)


class Retry:
    def __init__(self):
        c = self.c = Clock()
        c.add(78, 124, 1, 0x7f)
        for n in (125, 131, 132, 133):
            c.add(78, n)
        c.cpu.mem_write(0x40000+8191, b'\x80')
        c.write(0x7796, 1)  # VAR_FIXEDDISK
        c.write(0x7732, 1)  # VAR_EGO
        # Preparación de la marcha en la sala 85 como en tiempos_final.arc.
        c.byte(0x4f78, 85)
        c.byte(0x5be8, 85)
        c.byte(0x5be7+12, 85)
        c.write(0x38c4, 5)
        c.write(0x4fc2, 8)
        c.write(0x4ffe, 8)
        c.byte(0x228f, 0x28)
        c.byte(0x4e25, 2)
        for i, base in enumerate((0x1d86, 0x6158, 0x7250, 0x44d6, 0x728e), 1):
            c.byte(base+1, i)
        c.write(0x2fce, 0x5100)
        c.write(0x5100, 0)
        c.write(0x5102, 0x4a00)
        boxes = next((ROOT/'src/salas').glob('*/LE/LF_0085/RO/BX'))
        c.cpu.mem_write(0x4a000, boxes.read_bytes()[6:])
        self.context = c.cpu.context_save()
        self.image = bytes(c.cpu.mem_read(0, 0x50000))

    def run(self, room, beer, initial, seed):
        c = self.c
        c.cpu.context_restore(self.context)
        c.cpu.mem_write(0, self.image)
        c.events.clear()
        c.time = 0
        c.write(0x7738, room)
        c.byte(0x456a+907, 1 if beer else 15)
        rival = (243, 104) if initial else {59:(230,105),43:(124,133),32:(136,134),83:(140,121)}[room]
        c.write(0x3d1a+18, rival[0])
        c.write(0x3d8e+18, rival[1])
        flight = 0
        flying = False
        poses = []
        destination = None

        def visit(n, pc, b):
            nonlocal seed, flying, destination
            if (n, pc) in ((125, 0x2d), (125, 0xa3), (131, 0x35), (131, 0x137)):
                seed = draw_state(c, seed)
            if n == 124 and pc == 0x8c:
                c.jump(8191)
            elif n == 125:
                if pc == 0x72:
                    require(c.word(0x7730) == (1 if beer else 15), 'dueño de 907')
                elif pc == 0xbc:
                    destination = c.word(b+6)
                    c.jump(0xc1)  # mapa y traje precargados
                elif pc == 0xde:
                    # putActor sin despachar la entrada de sala ni el repintado
                    c.byte(0x4f78, 0)
                    c.byte(0x5be8, destination)
                    c.byte(0x5be7+9, destination)
                    c.write(0x7738, destination)
                    c.jump(0xe1)
                elif pc == 0xe8:
                    c.jump(0xeb)
                elif pc == 0x1cb:
                    c.jump(0x1e2)  # sin desplazamiento adicional de cámara
            elif n == 131:
                if pc == 0:
                    flying = True
                    a, z = (STATIONS[c.word(b+i)] for i in (2, 6))
                    for actor, (x, y) in ((1, a), (12, z)):
                        c.write(0x3d1a+2*actor, x)
                        c.write(0x3d8e+2*actor, y)
                    for i, value in enumerate((*a, *z), 1):
                        c.write(b+2*i, value)
                    c.jump(0x22)
                elif pc == 0x2e:
                    c.jump(0x35)
                elif pc in (0x3e, 0x49):
                    poses.append(6 if pc == 0x3e else 7)
                    c.jump(0x98)
                elif pc == 0xb4:
                    c.jump(0xd5)
                elif pc in (0x140, 0x147):
                    poses.append(6 if pc == 0x140 else 7)
                    c.jump(0x14b)
                elif pc == 0x173:
                    flying = False
                    c.jump(0x17a)
            elif n == 132:
                skip = {0:0x10, 0x27:0x2e, 0x39:0x3d, 0x41:0x45, 0x50:0x54}
                if pc in skip:
                    c.jump(skip[pc])
            elif n == 133:
                skip = {0:0xe, 0x14:0x1a, 0x2e:0x36}
                if pc in skip:
                    c.jump(skip[pc])

        c.on_instruction = visit
        for _ in range(220):
            c.step()
            if c.events[-1][2] == 8191:
                # A 007F le preceden los 22 ciclos medidos por tiempos_final.py.
                return (destination, poses[-1], seed, c.word(0x3d1c), c.word(0x3d90),
                        c.word(0x3d1a+18), c.word(0x3d8e+18), (c.time-1+22)*3, flight), poses
            if flying:
                c.byte(0x2e92, 1)
                c.run(0xb81c, 0xb83d)
                flight += 1
        raise AssertionError(c.events[-12:])


def compare(exe):
    arrival = first_arrival()
    require(arrival == (297, 106), ('SC 126', arrival))
    runner = Retry()
    cases, expected = [], []
    routes, poses, starts, retries, durations = set(), set(), set(), set(), set()
    doubles = changed = 0

    def add(case):
        nonlocal doubles, changed
        room, beer, initial, seed = case
        record, rolls = runner.run(*case)
        dest, spin, after, x, y, rx, ry, steps, _ = record
        cases.append(case)
        expected.append(record)
        routes.add((room, dest))
        poses.add(spin)
        durations.add(steps)
        if room != 59 and not beer:
            require(dest == 59, ('vuelta sin cerveza', case))
        if dest == 59:
            starts.add(room)
            require((x, y) == arrival, ('astillero', case, record))
            retries.add((room, beer))
        if len(rolls) == 2:
            doubles += 1
            changed += rolls[0] != rolls[1]
        return dest, beer, int(bool(initial) and room == dest), after

    for room in ROOMS:
        for initial in ((0, 1) if room == 59 else (0,)):
            for beer in (0, 1):
                for seed in (*range(16), 0x7fffffff, 0x80000000, 0xffffffff):
                    add((room, beer, initial, seed))
    for beer in (0, 1):
        case = (59, beer, 1, 9)
        for _ in range(16):
            case = add(case)
    require(len(routes) == 16 and poses == {6, 7} and changed > 0, (routes, poses, changed))
    require(starts == set(ROOMS) and len(retries) == 8, retries)
    data = ''.join(' '.join(map(str, case))+'\n' for case in cases)
    result = subprocess.check_output([exe], input=data, text=True).splitlines()
    for case, ref, line in zip(cases, expected, result, strict=True):
        got = tuple(map(int, line.split()))
        require(got == ref, (case, ref, got))
    print(len(result), 'reintentos en 16 rutas, incluidas dos series de 16 turnos')
    print(doubles, 'reintentos con dos sorteos de pose,', changed, 'cambios. Duraciones en pasos', sorted(durations))
    for left in (0, 8, 16, 24):
        state = 160+left, 160+left, left
        require(camera(32, 344, 190, left) == (state, state), ('cámara del callejón', left))
    print('Sala 32. Se conservan los cuatro bordes iniciales, 0, 8, 16 y 24')
    for first in (1, 2):
        got, route = coins(926, first)
        require(got == [(2, 0)] and route[0][:2] == arrival, (926, got))
        got, route = coins(927, first)
        require(got == [(122, first-1)] and len(route) == 11 and route[-1][:2] == (232, 111), (927, got))
    print('SC 126 y ocho retornos con y sin cerveza a (297,106). SC 122 corta OC 927 en 0 o 1 de 11 ciclos.')


if __name__ == '__main__':
    compare(sys.argv[1])
