"""Cronometra LS 200 de la sala 64 con el planificador y la cámara de DOS."""
import re
import sys
import subprocess
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, ROOT, message_clock, require


def captions():
    cpu, records, run, word, _ = message_clock()
    cpu.mem_write(0x40000, records[64, 'LS_0200'][2][7:])
    cpu.mem_write(DS+0x4ec2, b'\xff\xff')
    cpu.mem_write(DS+0x7762, b'\xff\0')
    for pc in (0x54, 0x192):
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0xa309)
        require((word(0x5108), word(0x536c), word(0x7762), word(0x34c1) & 255)
                == (160, 8, 255, 10), ('posición y color', pc))


def measure(skips=None):
    cpu, records, run, word, glyphs = message_clock(face=2)
    code = records[64, 'LS_0200'][2][7:]
    listing = next((ROOT/'src/salas').glob('*/LE/LF_0064/RO/LS_0200.sc'))
    offsets = [int(x, 16) for x in re.findall(rb'^([0-9A-F]{4}):', listing.read_bytes(), re.M)]
    following = dict(zip(offsets, offsets[1:]))
    script = 0x40000
    cpu.mem_write(script, code)

    def w(k, v):
        cpu.mem_write(DS+k, pack('<H', v))

    def load(uc, *args):
        w(0x7704, 0)
        w(0x7706, script >> 4)
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    w(0x6fa2, 0)
    w(0x6fa4, 0x4800)
    events = []
    messages = {}
    for pc in (0xe, 0x54, 0x9f, 0xcc, 0xde, 0xf4, 0x134, 0x192):
        caption = code[pc] == 0x14
        raw = code[pc+(5 if caption else 2):following[pc]-1]
        font = 4 if caption else 2
        cpu.mem_write(0x48006, (ROOT/f'MONKEY/90{font}.LFL').read_bytes()[21:])
        cpu.mem_write(DS+0x563f, bytes([font]))
        cpu.mem_write(DS+0x3246, b'\1')
        cpu.mem_write(DS+0x6156, b'\0')
        cpu.mem_write(DS+0x2fd2, raw+b'\0')
        w(0x3e92, word(0x7262) if caption else 216 if pc == 0xe else 219)
        glyphs.clear()
        run(0xa422, 0xa4f2)
        messages[pc] = word(0x5978)
        print(hex(pc), raw.decode('cp850'), len(glyphs), messages[pc])

    # Conservar breakHere, wait, delay y panCameraTo. Las demás órdenes
    # marcan eventos. Para print inyectamos la duración medida en A422.
    def dispatch(uc, *args):
        pc = word(0x6f5a)-1
        if code[pc] in (0xae, 0x2e, 0x80, 0x12):
            if code[pc] == 0x12:
                events.append((pc, tick))
            return
        # 58 instala y retira el salto. Ejecutar también las ramas reales
        # de 0007, 01AF y 01B9 para distinguir Escape del cierre normal.
        if pc in (5, 7, 0x1af, 0x1b9, 0x1bc):
            events.append((pc, tick))
            return
        if pc in messages:
            w(0x5978, messages[pc])
            uc.mem_write(DS+0x4ddd, b'\1')
            w(0x7736, 255)
        events.append((pc, tick))
        if pc == 0x219:
            uc.reg_write(UC_X86_REG_IP, 0x64d7)
            return
        w(0x6f5a, following[pc])
        uc.reg_write(UC_X86_REG_IP, 0x652a)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(DS+0x6052, bytes(20))
    cpu.mem_write(DS+0x6053, b'\2')
    cpu.mem_write(DS+0x60b7, b'\2')
    cpu.mem_write(DS+0x44e3, b'\0')
    w(0x60cc, 200)
    w(0x6006, 5)
    w(0x32d2, 1)
    w(0x773a, 0)
    w(0x6008, 0)
    w(0x5978, 0)
    w(0x7756, 6)
    w(0x4f74, 62)
    w(0x7752, 160)
    w(0x7754, 336)
    w(0x7764, 0)
    w(0x7766, 0)
    w(0x21dc, 336)
    w(0x3950, 336)
    w(0x394a, 22)
    cpu.mem_write(DS+0x4e5f, b'\3')

    def cycle(escape=False):
        w(0x2ed0, 24)
        run(0x3e8, 0x42f)
        run(0x43a, 0x442)
        if escape:
            armed = word(0x4cc2) or word(0x4cc4)
            run(0x11b0, 0x1202 if armed else 0x1236)
            if armed:
                require(word(0x6006) == 7 and word(0x773a) == 1, 'salto de LS 200')
        run(0x649c, 0x64d7)
        if events and events[-1][0] == 0x219:
            return True
        run(0x1570, 0x16fe)
        # A3DB y A5C2 borran el mensaje después del turno de los guiones.
        if not word(0x5978):
            cpu.mem_write(DS+0x4ddd, b'\0')
        return False

    def branch():
        # Guardar los registros, el segmento de datos y la pila. El código y
        # los recursos permanecen en memoria sin cambios entre los ensayos.
        nonlocal tick
        state = cpu.context_save()
        data = bytes(cpu.mem_read(DS, 65536))
        start, size = tick, len(events)
        row = [tick, word(0x394a)*8]
        armed = word(0x4cc2) == 7
        for elapsed in range(42):
            tick = start + elapsed
            if cycle(True):
                break
            pose = next(code[pc+3] for pc, _ in reversed(events) if pc in (0x1ea, 0x1f4, 0x202))
            row.extend((word(0x394a)*8, pose))
        else:
            raise ValueError(('sin entrega', start))
        path = [pc for pc, _ in events[size:]]
        require(path.count(7) == path.count(0x1b4) == int(armed), (start, path))
        skips.append(row)
        del events[size:]
        tick = start
        cpu.mem_write(DS, data)
        cpu.context_restore(state)

    for tick in range(900):
        if skips is not None and tick:
            branch()
        if cycle():
            return events
    raise ValueError((events, word(0x6006)))


if __name__ == '__main__':
    captions()
    marks = {0xe, 0x35, 0x40, 0x48, 0x54, 0x85, 0x8a, 0x96, 0x9f, 0xc4, 0xcc, 0xd7,
             0xde, 0xf4, 0x120, 0x128, 0x134, 0x176, 0x181, 0x189, 0x192, 0x1ee,
             0x1f4, 0x202, 0x219}
    expected = [(pc, tick*3) for pc, tick in measure() if pc in marks]
    require(len(expected) == len(marks), expected)
    if len(sys.argv) > 1:
        rows = subprocess.check_output([sys.argv[1], '--tesoro'], text=True).splitlines()
        for event, row in zip(expected, rows, strict=True):
            require(tuple(map(int, row.split())) == event, (hex(event[0]), event[1], row))
        print('Coinciden los 25 eventos de la excavación con C++')
    print('Recogida de la camiseta en el paso', expected[-1][1])
