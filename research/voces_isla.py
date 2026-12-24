"""Mide las órdenes print y el trazado VGA de las voces y los rótulos de Isla Mono."""
from collections import Counter
import json
from struct import pack
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_DI
from reloj_isla import Clock
from reloj_mirador import DS, ROOT, message_clock, require


def samples():
    # Sala de archivo, bloque, PC, escenario, hablante, pies, Guybrush, cámara, texto, página inicial.
    for obj, x, y in ((32, 4, 96), (32, 135, 96), (32, 308, 96), (26, 180, 141)):
        yield 10, 'SC_0024', 0x57, 2, 255, (x, y), (0, 0), 0, 'map', obj
    for i, pc in enumerate((0x53, 0x65, 0x77, 0x89, 0x9b)):
        yield 20, 'LS_0202', pc, 20, 255, (0, 0), (256, 105), 96, 'beachVisit0', i
    for pc, page in ((0xf3, 1), (0x11f, 2), (0x1ae, 3), (0x1c0, 4)):
        yield 20, 'LS_0202', pc, 20, 7, (294, 109), (256, 105), 96, f'beachVisit{page}', 0
    for room, script, pc, point, camera, label in (
            (20, 'OC_0273', 0x2b, (256, 105), 96, 'beach273'),
            (80, 'EN', 0xa3, (225, 127), 0, 'fortPath'),
            (16, 'LS_0200', 0x4d, (262, 122), 0, 'terraceLimit'),
            (16, 'SC_0154', 0x166, (262, 122), 0, 'scopeShip'),
            (18, 'EN', 0x46, (28, 136), 0, 'crackFirst'),
            (21, 'LS_0205', 0x1e, (178, 106), 0, 'monkeyHungry'),
            (69, 'OC_0744', 0x41, (367, 98), 88, 'sanctuaryEar')):
        yield room, script, pc, room, 1, point, point, camera, label, 0
    for pc, point in ((0x9f, (179, 129)), (0xce, (179, 129)), (0x122, (174, 128)), (0x176, (174, 128))):
        yield 80, 'LS_0202', pc, 80, 7, point, (225, 127), 0, f'hermanFort{pc:04X}', 0
    for room, coords, player, camera, pcs in (
            (11, (155, 132), (185, 132), 25, (0x50, 0x73)),
            (12, (660, 133), (690, 133), 530, (0x155, 0x184)),
            (40, (154, 127), (124, 127), 0, (0xd7, 0x113)),
            (132, (135, 100), (105, 100), 0, (0x2a0, 0x2d5))):
        for pc in pcs:
            yield 20, 'SC_0092', pc, room, 7, coords, player, camera, f'herman{pc:04X}', 0
    for pc, index, actor in ((0x94, 0, 5), (0xe1, 1, 4), (0x136, 2, 1), (0x14d, 3, 5),
                             (0x196, 5, 4), (0x1d6, 7, 5), (0x219, 8, 5)):
        feet = {5:(445, 138), 4:(468, 136), 1:(405, 138)}[actor]
        yield 25, 'LS_0202', pc, 25, actor, feet, (405, 138), 304, 'villageIntro1', index
    for pc, index, actor in ((0x7f, 0, 5), (0xc8, 2, 4), (0xe0, 3, 5), (0xfe, 4, 4),
                             (0x12d, 5, 5), (0x187, 6, 4), (0x1e5, 7, 4)):
        yield 25, 'SC_0099', pc, 25, actor, (405 if actor == 5 else 445, 138), (376, 102), 264, 'villageEscape', index
    yield 25, 'SC_0102', 0x184, 25, 5, (206, 138), (230, 140), 0, 'villageLocked', 0
    for index, pc in enumerate((0x5e, 0x8e, 0xb6, 0xf3, 0x11b, 0x157)):
        yield 25, 'LS_0218', pc, 25, 7, (521, 140), (448, 139), 288, 'villageHerman', index
    for index, pc in enumerate((0x1b3, 0x215, 0x22c), 6):
        yield 25, 'SC_0101', pc, 86, 255, (0, 0), (405, 140), 0, 'villageGuide', index


def panorama():
    cpu, records, run, word, _ = message_clock(face=2)
    run(0x981, 0x98d)
    for offset, val in ((0x21dc, 320), (0x30d2, 320), (0x3950, 320), (0x7752, 160), (0x7754, 480),
                        (0x4f74, 80), (0x7764, 0), (0x7766, 0)):
        cpu.mem_write(DS+offset, pack('<H', val))
    cpu.mem_write(0x40000, records[25, 'LS_0202'][2][7:])
    cpu.mem_write(DS+0x6f5a, pack('<HH', 0x71, 0x4000))
    run(0x64fe, 0x652a)
    require(word(0x3950) == 465, 'destino de LS 202')
    for _ in range(20):
        run(0x1570, 0x16fe)
    require(word(0x21dc) == 464, 'última franja de LS 202')


def measure(case, clock, lines):
    source, block, pc, room, actor, (x, y), (hx, hy), camera, key, index = case
    cpu, records, run, word, _ = message_clock(draw=True, face=2)
    cpu.mem_map(0x50000, 0x20000)
    # Omitir la selección de pantalla y el aviso de área sucia, como en texto_actores.py.
    cpu.mem_write(0xacb2, b'\xeb\x27')
    cpu.mem_write(0xe4c6, b'\xcb')

    def w(k, v):
        cpu.mem_write(DS+k, pack('<H', v & 65535))

    def command(code, position, stop=0x652a):
        cpu.mem_write(0x40000, code)
        cpu.mem_write(DS+0x6f5a, pack('<HH', position, 0x4000))
        run(0x64fe, stop)
        return word(0x6f5a)

    height = 200 if room == 2 else 144
    for offset, value in ((0x3b9c, height), (0x6f70, 0x5000), (0x6f90, 0x6000), (0x7732, 1),
                          (0x21dc, camera+160), (0x3950, camera+160), (0x30d2, camera+160),
                          (0x4ec2, 65535), (0x7762, 255)):
        w(offset, value)
    run(0xa4e, 0xa54)
    command(records[10, 'SC_0007'][2][6:], 5)
    if room == 25:
        command(records[25, 'EN'][2][6:], 0)
    if actor != 255:
        w(0x3d1a+actor*2, x)
        w(0x3d8e+actor*2, y)
        cpu.mem_write(DS+0x5359+actor, bytes([{1:15, 7:14, 5:12, 4:7}[actor]]))
    code = records[source, block][2][{'LS':7, 'SC':6, 'EN':6, 'OC':0}[block[:2]]:]
    if room == 86:
        command(code, 0x1aa)
    if room == 2:
        cpu.mem_write(DS+0x6000, b'\1')
        w(0x6262, index)
        w(0x6264, x)
        w(0x6266, y)
        pos = 0x3f
        for _ in range(4):
            if pos == pc:
                break
            pos = command(code, pos)
        # Sustituir solo getName(Local[0]) por las letras del OC correspondiente.
        obj = records[2, f'OC_{index:04}'][2]
        name = obj[obj[18]:].split(b'\0')[0]
        require(pos == pc and code[0x61:0x66] == b'\xff\x06\0\x40\0', case)
        code = code[:0x61]+name+b'\0'
    command(code, pc, 0xa309)
    run(0xa309, 0xa36e)
    center, top, ink = word(0x5108), word(0x536c), word(0x34c1) & 255
    require(word(0x7762) == actor, case)
    if actor != 255:
        require((center, top) == (min(240, max(80, x-camera)), 14 if room == 25 else max(1, y-80)), case)
    elif room == 2:
        require((center, top) == (min(280, max(40, x)), y), case)
    elif room == 86:
        require((center, top) == (160, 8), case)
    raw = bytes(cpu.mem_read(DS+0x2fd2, 512)).split(b'\0')[0]
    for offset, page in enumerate(raw.split(b'\xff\x03')):
        literal = page.decode('cp850').replace(chr(15), '™').replace('^', '…')
        require(literal == lines[key][index+offset].replace('^', '…'), (case, offset, literal))
        w(0x3e92, center)
        w(0x3e9e, top)
        w(0x4ec2, 65535)
        cpu.mem_write(DS+0x3246, b'\0')
        cpu.mem_write(DS+0x6156, b'\0')
        cpu.mem_write(DS+0x38bc, bytes([ink]))
        cpu.mem_write(DS+0x2fd2, page+b'\0')
        cpu.mem_write(0x50006, b'\xfe'*height*320)
        cpu.mem_write(0x60006, bytes(40*height))
        run(0xa422, 0xa4f2)
        pixels = {i:p for i,p in enumerate(cpu.mem_read(0x50006, height*320)) if p != 254}
        mask = bytearray(height*40)
        for i in pixels:
            mask[i//8] |= 128 >> (i % 8)
        require(cpu.mem_read(0x60006, len(mask)) == mask, ('máscara', case))
        timer = word(0x5978)
        steps = (timer+5)//6*3
        if key == 'beachVisit0':
            steps = clock.measure(20, 202, pc+14, -20)
        if key == 'villageHerman':
            # 043A publica el estado antes del turno del guion. El borrado sigue a este.
            for tick in range(0, steps+3, 3):
                cpu.reg_write(UC_X86_REG_DI, 6)
                run(0x423, 0x42f)
                run(0x43a, 0x442)
                next_pc = command(code, 0x185)
                require(next_pc == (0x185 if tick < steps else 0x187), (case, tick, next_pc))
                if not word(0x5978) and tick < steps:
                    run(0xa3db, 0xa5c6)
        yield [room, actor, x, y, hx, hy, key, index+offset, steps, len(pixels)], pixels


def compare(program):
    panorama()
    clock = Clock()
    dialogue = ROOT/'game/dialogues'
    lines = {'map': {26:'playa', 32:'grieta'}}
    for filename in ('playa.json', 'herman.json'):
        lines.update(json.loads((dialogue/filename).read_bytes()))
    counts = Counter()
    cases, measurements = [], []
    for case in samples():
        for fields, pixels in measure(case, clock, lines):
            counts[fields[0]] += 1
            cases.append(' '.join(map(str, fields))+' '+' '.join(f'{at} {ink}' for at,ink in pixels.items()))
            measurements.append((fields[6], fields[7], len(pixels)))
    print('Herman en la aldea', [int(s.split()[8]) for s in cases if 'villageHerman' in s])
    if program:
        result = subprocess.run([program, '--voces-isla'], input='\n'.join(cases)+'\n', text=True, capture_output=True)
        for i, row in enumerate(result.stdout.splitlines()):
            require(row == ' '.join(map(str, measurements[i])), row)
        require(not result.returncode and len(result.stdout.splitlines()) == len(cases),
                (result.stderr, measurements[len(result.stdout.splitlines()):][:1]))
    print(len(cases), 'mensajes y rótulos', sum(row[-1] for row in measurements), 'píxeles VGA', dict(counts))


if __name__ == '__main__':
    compare(sys.argv[1] if len(sys.argv)>1 else None)
