"""SC 59 y SC 14. Comparación de ramas completas con las órdenes de menú preparadas."""

import json
import subprocess
import sys
from itertools import pairwise
from struct import pack

from reloj_barco import animation
from reloj_pueblo import Clock as List
from tiempos_final import DS, ROOT, Clock, require

code = List(28, "SC_0059")
text = json.loads((ROOT / "game/dialogues/grog.json").read_text("utf8"))


def verify_text():
    count = 0
    for pc, label in code.labels[59].items():
        key = f"cook{pc:04X}"
        if key not in text:
            continue
        data = code.scripts[59][pc : code.next[59][pc]]
        if label.startswith("Verb"):
            raw = data[9:].split(b"\0")[0]
        else:
            raw = data.split(b"\x0f", 1)[1][:-1]
        rows = [
            t.replace(b"\xff\x01", b"\n").decode("cp850").replace("\x0f", "™")
            for t in raw.split(b"\xff\x03")
        ]
        require(rows == text[key], (key, rows))
        count += len(rows)
    return count


def trace(route, level, orders=None):
    if orders is None:
        orders = []
    verb = (120, 121, 122, 120, 121, 122, 123, 124, 124, 123)[route]
    past = ([66] if route >= 3 else []) + ([67, 68, 69, 402] if route == 9 else [])
    start = 0
    c = Clock()
    c.add(28, 59, 1, start)
    for n in (32, 14, 18):
        c.add(10, n)
    # La fuente cargada por message_clock ocupa el segmento 4800.
    c.segments[0] = 0x4800
    c.add(10, 19)
    # SC 17(5) acaba de crear los verbos con la fuente 1 y vuelve a la 2.
    c.cpu.mem_write(0x4C006, (ROOT / "MONKEY/902.LFL").read_bytes()[21:])
    c.write(0x6F9C, 0x4C00)
    c.write(0x6F9A, 0)
    c.cpu.mem_write(0x4E000, c.records[10, "SC_0017"][2][6:])
    c.write(0x6F5A, 0x151)
    c.write(0x6F5C, 0x4E00)
    c.on_instruction = lambda *args: None
    c.segments[0] = 0x4E00
    c.run(0x64FE, 0x652A)
    require(c.word(0x742A) == 2, "fuente de diálogo")
    for b in (66, 67, 68, 69, 70, 118, 304, 402, 551):
        c.byte(0x4D44 + b // 8, 0)
    for b in past:
        a = 0x4D44 + b // 8
        c.byte(a, c.word(a) % 256 | (1 << (b % 8)))

    def var(n):
        return c.word(0x7730 + 2 * n)

    def setvar(n, x):
        return c.write(0x7730 + 2 * n, x)

    setvar(35, 18)
    setvar(36, 19)
    setvar(4, 28)
    setvar(97, 14)
    setvar(37, 9 - level)
    c.byte(0x4F78, 28)
    # La clase 13 se quita solo al acabar si se preguntó por barco y compañero.
    cls = 0x228A + 3 * 332 + 1
    c.byte(cls, 16)
    if route == 8:
        # SC 65 suspendido durante el deterioro de la jarra.
        c.byte(0x6052 + 4, 1)
        c.byte(0x60B6 + 4, 2)
        c.write(0x60CA + 2 * 4, 65)
        c.cpu.mem_write(DS + 0x6066 + 4 * 4, pack("<I", 1000000))
    # Mismos registros de cámara y pantallas que en texto_actores.py.
    for n, x, y, ink in ((6, 428, 125, 11), (1, 473, 140, 15)):
        c.byte(0x5BE7 + n, 28)
        c.write(0x3D1A + 2 * n, x)
        c.write(0x3D8E + 2 * n, y)
        require(not c.word(0x3DB4 + n) % 256, "fuente propia del actor")
        c.byte(0x5359 + n, ink)
    for addr in (0x21DC, 0x3950, 0x30D2):
        c.write(addr, 480)
    c.cpu.mem_map(0x50000, 0x20000)
    c.cpu.mem_write(0xACB2, b"\xeb\x27")
    c.cpu.mem_write(0xE4C6, b"\xcb")
    c.write(0x3B9C, 144)
    c.write(0x6F70, 0x5000)
    c.write(0x6F90, 0x6000)
    c.write(0x1FF6, 1)
    c.run(0xA4E, 0xA54)
    c.cpu.mem_write(DS + 0xF000, pack("<HH", 0xA5C6, 0))
    menu = {}
    head = None
    hidden = False

    def visit(n, pc, base):
        nonlocal head, hidden
        if n == 32 and pc == 0xF:
            menu.clear()
            hidden = False
            c.jump(0x41)
        # Los controladores de escena no tienen pausas. Se evita el acceso
        # al inventario y se conserva la entrada y el retorno de ambos.
        if n == 18 and pc == 5:
            c.jump(0x54)
        if n == 19 and pc == 5:
            c.jump(0x3F)
        if n == 14:
            if pc == 0xAA:
                hidden = True
                c.jump(0xE4)
            if pc == 0xF7:
                # Sustituir getVerb por los bytes que acaba de asignar SC 59.
                selected = c.word(base + 2)
                msg = menu[selected][1]
                pos = c.segments[14] * 16 + 1024
                c.cpu.mem_write(pos, b"\xd8\x0f" + msg + b"\0")
                c.jump(1024)
            if pc == 1024:
                head = 1
            if pc > 1024:
                c.jump(0xFE)
        if n != 59:
            return
        line = code.labels[59][pc]
        nxt = code.next[59][pc]
        if line.startswith("VerbOps"):
            msg = code.scripts[59][pc + 9 : nxt].split(b"\0")[0]
            require((var(228), var(229)) == (145 + 8 * len(menu), 49 + len(menu)), (route, pc))
            menu[var(100)] = (var(228), msg)
            c.jump(nxt)
        if line.startswith("print"):
            head = 1 if line.startswith("printEgo") else code.scripts[59][pc + 1]
        if line.startswith("animateCostume(6,"):
            orders.append((c.time, code.scripts[59][pc + 2]))
        if line.startswith("animateCostume") or pc in (0xA, 0x8AD):
            c.jump(nxt)

    # 0ABF–0AD0. Registrar las órdenes de boca que A2CC y A5CC
    # envían a D80A. El traje se ejecuta en otra máquina con las mismas
    # instrucciones y el mismo número de ciclos entre dos acciones.
    c.byte(0x44D6 + 6, 4)
    c.byte(0x728E + 6, 5)
    c.byte(0x4E24 + 6, 2)
    from unicorn import UC_HOOK_CODE
    from unicorn.x86_const import UC_X86_REG_SP

    def pose(cpu, *args):
        actor = c.word(0x2E92) % 256
        if actor == 6:
            v = c.word(c.cpu.reg_read(UC_X86_REG_SP) + 4)
            orders.append((c.time, v // 4))

    c.cpu.hook_add(UC_HOOK_CODE, pose, begin=0xD80A, end=0xD80A)
    c.on_instruction = visit

    def bit(n):
        return (c.word(0x4D44 + n // 8) >> (n % 8)) & 1

    def sr(addr):
        return int.from_bytes(c.cpu.mem_read(DS + addr, 4), "little")

    prev = 0
    for i in range(1500):
        c.time = i
        if i:
            c.write(0x2ED0, 24)
            c.run(0x3E8, 0x42F)
            c.run(0x43A, 0x442)
        if i == 8:
            require(verb in menu, (route, menu))
            # SC 59 en la ranura 1 y el controlador de la selección en la 2.
            c.byte(0x6054, 2)
            c.byte(0x60B8, 2)
            c.write(0x60CE, 14)
            c.write(0x600A, 0x7F)
            c.write(0x600C, 0)
            c.write(0x6284, 1)
            c.write(0x6286, verb)
        c.cpu.mem_write(0x50006, b"\xfe" * 46080)
        c.run(0x649C, 0x64D7)
        c.run(0xA2CC, 0xA5C6)
        memory = sum(bit(b) << j for j, b in enumerate((66, 67, 68, 69, 70, 402)))
        count = 0 if hidden else len(menu)
        timer = c.word(0x5978)
        who = head if timer else 0
        active = bool(c.word(0x6053) & 255)
        require(bool(c.word(cls) & 16) == (active or route != 9), ("clase 13", route, i))
        if route < 3:
            require(bit(66) == bit(304), ("secuestro", route, i))
        marks = ()
        if level == 6 and timer > prev:
            color = c.word(0x38BC) % 256
            require(c.word(0x563F) % 256 == 2, ("fuente", route, i))
            require(
                (c.word(0x5108), c.word(0x536C), color)
                == ((155, 95, 4) if who == 255 else (160, 40, 15 if who == 1 else 11)),
                (route, i),
            )
            buf = c.cpu.mem_read(0x50006, 46080)
            marks = tuple(k for k, x in enumerate(buf) if x == color)
            require(marks, ("tinta", route, i))
        yield (
            level,
            route,
            i,
            memory,
            bit(551),
            count,
            who,
            3 * ((timer + 5) // 6),
            sr(0x544C),
            sr(0x5564),
            int(active),
            *marks,
        )
        prev = timer
        if i > 8 and (count or not active):
            if route == 1:
                require(
                    len({t for t, n, x in c.events if n == 59 and x in (0x137, 0x1E3)}) == 1,
                    "saqueo",
                )
            break
    else:
        raise AssertionError(("sin retorno", route, level))


def samples(route, level):
    orders = []
    timeline = list(trace(route, level, orders))
    if level != 6:
        yield from timeline
        return
    # LS 205 instala el traje 37 sentado, de frente, antes del diálogo.
    orders = [(0, 1), (0, 3), (0, 7)] + orders + [(len(timeline), None)]
    sequence = [(action, end - start) for (start, action), (end, _) in pairwise(orders)]
    frames, _ = animation(37, 2, sequence)
    require(len(frames) == len(timeline), ("duración", route))
    for sample, frame in zip(timeline, frames):
        state = dict(frame)
        require(set(state).issubset(range(2, 8)), ("capas", frame))
        yield (*sample[:11], *(state.get(layer, -1) for layer in range(2, 8)), *sample[11:])


def compare(exe):
    print(verify_text(), "páginas de preguntas y respuestas")
    output = subprocess.check_output([exe, "--cocinero"], text=True).splitlines()
    actual = [tuple(map(int, s.split())) for s in output]
    actual = [row[:7] + row[8:] for row in actual]
    expected = [s for level in (6, 9, 0) for route in range(10) for s in samples(route, level)]
    for i, (a, b) in enumerate(zip(expected, actual)):
        if a != b:
            raise AssertionError(
                (
                    i,
                    "copia",
                    a[:17],
                    "Isla",
                    b[:17],
                    "píxeles distintos",
                    len(set(a[17:]) ^ set(b[17:])),
                )
            )
    require(len(expected) == len(actual), ("muestras", len(expected), len(actual)))
    print(
        sum(len(a) > 17 for a in actual),
        "páginas visibles,",
        sum(len(a) - 17 for a in actual if a[0] == 6),
        "píxeles de tinta",
    )
    print(sum(a[0] == 6 for a in actual), "muestras del traje 37")
    print("SC 59 y SC 14,", len(actual), "ciclos en diez rutas y tres velocidades de lectura.")


if __name__ == "__main__":
    compare(sys.argv[1])
