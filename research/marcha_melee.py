"""Compara el recorrido original y la sonda marcha_melee.cpp ciclo a ciclo.

Se cargan las zonas y escalas reales y se inyecta una orden de marcha. Las
reglas de guion de las salas 52 y 85 se ensayan aparte en ritmo_melee.py.
"""
import json
from struct import pack
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_SP
from marcha import prepare, begin_order, Original, ROOT, require
from profundidad import table
from bloques import children
from seleccion_dos import SeleccionDOS


def trace(room, x, y, zone, tx, ty, face, mode, flag=True):
    if room == 85 and mode in (2, 3):
        # La vuelta de 61 o 64 pasa por LS 203 y putActor antes de
        # walkActorTo. La posición (82, 66) se proyecta en (82, 69).
        # El C++ agota la pausa inicial antes de emitir la primera fila.
        from contraste_comercio_atajo import index_disks, original
        frames = original(index_disks(ROOT / 'MONKEY'), mode, 72, 86, face)
        require(frames[0][3] == zone, ('zona tras putActor', zone, frames[0]))
        return [(px, py, area, direction) for px, py, direction, area in frames[1:]]
    data = json.loads((ROOT / f'game/rooms/{room:04}.json').read_bytes())
    vm = prepare(x, y, face, room, zone)
    cpu = vm.cpu

    def word(addr, value):
        cpu.mem_write(vm.DS + addr, pack('<H', value))

    def byte(addr):
        return cpu.mem_read(vm.DS + addr, 1)[0]

    if room == 58:
        # LS 201, 0021. Ignora la malla de marcha.
        for action in (150, 149):
            cpu.reg_write(UC_X86_REG_SI, 1)
            cpu.reg_write(UC_X86_REG_DI, action)
            vm.run(0x9a58, 0x9aa9)
    if room == 85 and mode:
        for i in range(43, 46):
            cpu.mem_write(0x42000 + 1 + 20*i + 17, b'\x00')
    if room == 52 and flag:
        cpu.mem_write(0x42000 + 1 + 20*7 + 17, b'\x10')
    for i, row in enumerate(data.get('scaling', [])):
        if row[1] == row[3]:
            continue
        segment = 0x4300 + i*0x10
        scale = table(Original(), row)
        cpu.mem_write(segment*16 + 6, scale)
        cpu.mem_write(vm.DS + 0x6fb2 + i*4, pack('<HH', 0, segment))
    cpu.mem_write(vm.DS + 0x3123, bytes([zone]))
    word(0x38c4, data['areas'][zone]['scale'])
    begin_order(vm, tx, ty)
    result = []
    limit = 10 if room == 58 else mode if room in (44, 61) else 512
    for _ in range(limit):
        previous = byte(0x4f55)
        speed = (8, 2)
        if room == 52 and previous > 7:
            speed = (16, 8)
        elif room == 85:
            speed = (2, 2)
        elif room == 58:
            speed = (mode, mode)
        word(0x4fc2, speed[0])
        word(0x4ffe, speed[1])
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(0xb81c, 0xb83d, limit=50000)
        px, py = vm.read(0x3d1a), vm.read(0x3d8e)
        area, direction = byte(0x4f55), byte(0x4e25)
        if room in (52, 85):
            result.append((px, py, area, direction))
        else:
            result.append((px, py, -1, -1))
        if not byte(0x4dcf):
            break
        # Primer examen de la zona 6 en LS 202, probado a ambos lados de 200.
        if room == 52 and previous != 6 and area == 6 and px > 200:
            break
    return result


def cases():
    for face in range(4):
        for tx, ty in ((219, 21), (72, 87), (133, 87), (169, 133), (206, 147), (274, 107)):
            yield 85, 77, 119, 16, tx, ty, face, 0
        yield 85, 169, 133, 33, 77, 119, face, 0
        yield 85, 72, 86, 18, 92, 51, face, 1
        yield 85, 92, 51, 45, 72, 87, face, 2
        yield 85, 82, 66, 44, 72, 87, face, 3
        yield 52, 511, 136, 0, 430, 130, face, 0
        for tx, ty in ((82, 80), (184, 118), (176, 118), (215, 118)):
            yield 52, 430, 130, 0, tx, ty, face, 0
        yield 52, 215, 118, 4, 82, 80, face, 0
        yield 52, 210, 117, 6, 82, 80, face, 0
        yield 52, 82, 80, 16, 515, 136, face, 0
    yield 43, 136, 89, 1, 113, 87, 1, 0
    yield 44, 184, 123, 0, 153, 118, 0, 20
    yield 44, 153, 118, 0, 170, 90, 1, 6
    yield 61, 376, 73, 7, 368, 67, 0, 20
    yield 61, 384, 75, 7, 368, 67, 0, 20
    for speed in range(6, 10):
        for x, y, tx, ty in ((160,40,296,119), (280,119,16,75), (160,40,140,110), (24,95,28,90)):
            yield 58, x, y, 0, tx, ty, 0, speed


def main(program):
    rows = list(cases())
    for room in sorted({row[0] for row in rows}):
        blocks = {tag:data for pos,tag,data in children(SeleccionDOS(room).room,6)}
        zones = next((ROOT/'src/salas').glob(f'*/LE/LF_{room:04}/RO/BX'))
        require(blocks[b'BX'] == zones.read_bytes(), ('malla',room))
        scene = json.loads((ROOT / f'game/rooms/{room:04}.json').read_bytes())
        scales = b''.join(pack('<4H',*row) for row in scene.get('scaling',[]))
        require(blocks[b'SA'][6:] == scales, ('escalas',room))
    data = ''.join(' '.join(map(str, row)) + '\n' for row in rows)
    out = subprocess.run([program], input=data, text=True, capture_output=True, check=True)
    total, changed, errors = {}, 0, []
    for row, line in zip(rows, out.stdout.splitlines(), strict=True):
        expected = trace(*row)
        values = list(map(int, line.split()))
        actual = [tuple(values[i:i+4]) for i in range(0, len(values), 4)]
        room = row[0]
        if room == 52 and row[1] in (210, 82):
            plain = trace(*row, flag=False)
            require([v[:3] for v in plain] == [v[:3] for v in expected], 'cambio de posición')
            changed += sum(a != b for a, b in zip(expected, plain))
        if actual != expected:
            i = next((i for i, (a, b) in enumerate(zip(expected, actual)) if a != b),
                     min(len(actual), len(expected)))
            errors.append((row, len(expected), len(actual), i+1, expected[i:i+1], actual[i:i+1]))
        total[room] = total.get(room, 0) + len(expected)
    print('Órdenes', len(rows), 'ciclos por sala', total, 'giros distintos con la marca 16', changed)
    require(changed > 0, 'marca sin efecto')
    require(not errors, (len(errors), errors[:12]))


if __name__ == '__main__':
    main(sys.argv[1])
