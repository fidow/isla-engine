"""Compara SC 43 en cinco mapas y la explanada, y los cambios de sala de SC 34.

Se ejecutan el planificador de la copia local, las decisiones de SC 43 y la
marcha del actor 2. La posición de Guybrush se fija antes de cada ciclo.
SC 34 se mide por separado, sin cargar la sala ni dibujar los trajes.
"""
from struct import pack, unpack_from
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_SP
from bloques import require
from marcha_pueblo import disks, machine
from sonda_cuevas import project


def configure(room, upper=False):
    """Sectores de a pie, con las zonas cerradas de cada EN."""
    vm, dispatch = machine(room, 0, 0, 0, 1)
    cpu, ds = vm.cpu, vm.DS
    cpu.mem_write(ds+0x7740, pack('<H', 13))
    vm.run(0x981, 0x98d)
    cpu.mem_write(ds+0x7738, pack('<H', room))
    cpu.mem_write(ds+0x5be9, bytes([room]))
    cpu.mem_write(ds+0x2e92, b'\x02')
    locked = {2: [(9, 12)], 3: [(25, 37), (0, 18) if upper else (19, 24)],
              4: [(19, 21), (12, 18) if upper else (0, 11)],
              5: [(7, 14)], 6: [(11, 19)], 12: [(9, 12)]}
    for lo, hi in locked[room]:
        for area in range(lo, hi+1):
            cpu.mem_write(0x42001+20*area+17, b'\x80')
    return vm, dispatch


def speeds():
    blocks = disks()
    for room, offset in ((2, 0x5b), (3, 0x29), (4, 0x34), (5, 0x29)):
        data = blocks[room, 'EN'][2][6:]
        require(data[offset:offset+10] == bytes.fromhex('13 02 01 49 04 01 01 12 02 ff'), room)
    require(blocks[21, 'SC_0043'][2][6+0x194:6+0x19e] ==
            bytes.fromhex('13 02 01 06 04 08 02 12 18 ff'), 'LF 12')
    for num, offset, speed in ((114, 0x15, 4), (115, 0xc, 1)):
        code = blocks[10, f'SC_{num:04}'][2][6:]
        require(code[offset:offset+6] == bytes([0x13, 2, 4, speed, speed, 255]), num)


def follow(room, start, facing, speed, targets):
    vm, dispatch = configure(room)
    cpu, ds = vm.cpu, vm.DS

    def write(addr, value):
        cpu.mem_write(ds+addr, pack('<H', value))

    def put(addr, value):
        cpu.mem_write(ds+addr, bytes([value]))

    x, y, zone = project(vm, *start)
    require((x, y) == start, (start, zone))
    for k in (0x4f56, 0x310a, 0x3124):
        put(k, zone)
    # Posición, orientación, escala, anchos y límites de velocidad de actor 2.
    write(0x7730+2*144, 5)
    put(0x4e26, facing)
    write(0x3d1e, x)
    write(0x3d92, y)
    for i, base in enumerate((0x1d86, 0x6158, 0x7250, 0x44d6, 0x728e), 1):
        put(base+2, i)
    write(0x38c6, 255)
    write(0x4fe4, 24 if room == 12 else 2)
    write(0x4fe6, 24 if room == 12 else 2)
    write(0x4fc4, 8 if room == 12 else speed)
    write(0x5000, 2 if room == 12 else speed)
    put(0x6053, 2)
    put(0x60b7, 2)
    write(0x60cc, 43)
    write(0x6006, 0)
    write(0x6008, 0)
    cpu.mem_write(0x40000, disks()[21, 'SC_0043'][2][6:])
    for tx, ty in targets:
        write(0x3d1c, tx)
        write(0x3d90, ty)
        dispatch()
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(0xb81c, 0xb83d, limit=50000)
        x, y = (int.from_bytes(cpu.mem_read(ds+addr, 2), 'little') for addr in (0x3d1e, 0x3d92))
        yield x, y, cpu.mem_read(ds+0x4e26, 1)[0]


def trials():
    for face in range(4):
        for target in [(162, 126), (139, 126), (151, 129), (151, 122), (151, 126), (153, 126),
                       (149, 126), (155, 130), (156, 126), (147, 118), (151, 104), (169, 132)]:
            yield 2, (151, 126), face, 1, [target]*48
        for target in [(167, 126), (167, 125), (178, 126), (179, 126), (263, 130), (264, 130),
                       (300, 129), (361, 120), (526, 118), (690, 126), (610, 132)]:
            yield 12, (167, 126), face, 1, [target]*85
        yield 12, (320, 126), face, 1, [(167, 126)]*38
        path = [(151-i, 126-i//4) for i in range(21)]
        path += [(142+i, 128) for i in range(16)] + [(157, 128)]*23
        yield 2, (151, 126), face, 1, path
        path = [(208+i*8, 132) for i in range(21)] + [(368, 132)]*9
        path += [(368-8*i, 132) for i in range(16)] + [(248, 132)]*30
        yield 12, (167, 126), face, 1, path
        # En la sala 6 se parte del traje y la velocidad heredados del mapa anterior.
        for room, start, goal in [(2, (151, 126), (128, 119)), (3, (85, 114), (128, 59)),
                                  (4, (161, 181), (218, 179)), (5, (150, 119), (220, 97)),
                                  (6, (153, 77), (196, 53))]:
            for speed in (1, 4):
                yield room, start, face, speed, [goal]*100


def compare(path):
    cases = list(trials())
    raw = ''.join(' '.join(map(str, (room, *start, face, speed, len(targets),
                                      *(v for p in targets for v in p))))+'\n'
                  for room, start, face, speed, targets in cases)
    actual = subprocess.check_output([path], text=True, input=raw).splitlines()
    restored = subprocess.check_output([path, '--recarga'], text=True, input=raw).splitlines()
    require(len(restored) == len(actual), 'filas de recarga')
    count = 0
    for case, line, after in zip(cases, actual, restored, strict=True):
        room, start, face, speed, targets = case
        require(line == after, ('fase al recargar', room, start, face, speed))
        values = iter(map(int, line.split()))
        samples = iter(zip(values, values, values, strict=True))
        before = (*start, face)
        for t, expected in enumerate(follow(*case), 1):
            # El motor presenta dos pasos intermedios por cada ciclo de DOS.
            got = (next(samples), next(samples), next(samples))
            require(got == (before, before, expected), (room, start, face, speed, t, expected, got))
            before = expected
            count += 1
        require(next(samples, None) is None, 'sobran muestras')
    print(f'SC 43. {len(cases)} casos y {count} ciclos de posición y orientación.')
    print(f'Motor. El bloque SC43 conserva la marcha al recargar cada uno de los {3*count} pasos.')


def borders(path):
    blocks = disks()
    code = blocks[10, 'SC_0034'][2][6:]
    require(code[0x59:0x63] == bytes.fromhex('6d 02 00 40 61 02 03 40 04 40'),
            'SC 34 coloca al actor 2 con los locales 3 y 4')
    rows = subprocess.check_output([path, '--bordes'], text=True).splitlines()
    ids = set()
    for row in rows:
        room, num, x, y, target, px, py = map(int, row.split())
        ids.add(num)
        obj = blocks[room, f'OC_{num:04}'][2]
        if num in (50, 68):
            alias = 49 if num == 50 else 63
            require(obj.endswith(pack('<BHBBB', 0x37, alias, 10, 255, 0)), num)
            obj = blocks[room, f'OC_{alias:04}'][2]
        require(obj[24:27] == b'\x0a\x22\x01' and obj[29] == obj[32] == 1, num)
        to = unpack_from('<H', obj, 27)[0]
        dx = unpack_from('<h', obj, 30)[0]
        dy = unpack_from('<h', obj, 33)[0]
        require(to == target, (num, to, target))
        vm, _ = configure(room, num in (37, 49, 51))
        cpu, ds = vm.cpu, vm.DS
        cpu.mem_write(ds+0x3d1e, pack('<h', x))
        cpu.mem_write(ds+0x3d92, pack('<h', y))
        cpu.mem_write(ds+0x6000, b'\0\0')
        cpu.mem_write(ds+0x6240, pack('<hhh', to, dx, dy))
        cpu.mem_write(0x40000, code)
        for pc, end in [(0x3d, 0x4b), (0x4b, 0x59)]:
            cpu.mem_write(ds+0x6f5a, pack('<HH', pc, 0x4000))
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            vm.run(0x64fe, 0x652a, limit=50000)
            require(int.from_bytes(cpu.mem_read(ds+0x6f5a, 2), 'little') == end, num)
        raw = unpack_from('<hh', cpu.mem_read(ds+0x6246, 4))
        require(raw == (x+dx, y+dy), (num, raw))
        # La carga de la siguiente sala se sustituye por la proyección DOS
        # con las zonas transitables del sector de destino.
        destination, _ = configure(to, num in (37, 49, 70))
        expected = project(destination, *raw)[:2]
        require((px, py) == expected, (num, raw, expected, (px, py)))
    require(ids == {24, 25, 34, 35, 36, 37, 47, 48, 49, 50, 51, 63, 68, 70}, ids)
    print(f'SC 34. {len(ids)} cambios de mapa a pie con el mono.')


if __name__ == '__main__':
    speeds()
    borders(sys.argv[1])
    compare(sys.argv[1])
