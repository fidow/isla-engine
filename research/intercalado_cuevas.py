"""Intercala la guía y el cambio de pieza con el planificador de la sala 39."""
import json
import subprocess
import sys
from functools import lru_cache
from struct import pack, unpack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import DS, ROOT, message_clock, require
from sonda_cuevas import trial, table, Original


pieces = json.loads((ROOT/"game/rooms/laberinto.json").read_bytes())
objects = {o["id"]: o for o in json.loads((ROOT/"game/rooms/0039.json").read_bytes())["objects"]}
sa = next((ROOT/"src/salas").glob("*/LE/LF_0039/RO/SA")).read_bytes()
scales = [table(Original(), unpack("<4H", sa[i:i+8])) for i in (6, 14)]


def doors(left, right):
    result = {n: tuple(objects[n]["approach"]) for n in (538, 905, 906)}
    for index in (left, right):
        for n, x, y, *_ in pieces[index-1]["layers"]:
            if 507 <= n <= 510:
                dx, dy = objects[n]["approach"]
                result[n] = x+dx, y+dy
    return result


@lru_cache(None)
def probe(active, start, end, candidate, facing):
    row = trial(active, scales, start, end, objects[candidate]["facing"], facing)
    return tuple(frame[2] for frame in row["frames"]), row["accepted"]


def measure(left, right, x, y, entry, delay, passage, state=None, *, arrival=None, initial_facing=2, samples=None):
    cpu, records, run, word, _ = message_clock(draw=True)
    segments = {n: 0x4000+0x80*(n-200) for n in (200, 201, 202, 203, 206, 208, 209)}
    for n, segment in segments.items():
        cpu.mem_write(segment*16, records[39, f"LS_{n:04}"][2][7:])
    events = []
    east = x >= 320
    group = pieces[left-1]["group"]
    active = {0, 1, 3, *pieces[left-1]["areas"], *pieces[right-1]["areas"]}
    facing = initial_facing
    headings = {}
    until = 0

    def w(addr, value):
        cpu.mem_write(DS+addr, pack("<H", value))

    def b(addr, value):
        cpu.mem_write(DS+addr, bytes([value]))

    def variable(n):
        return word(0x7730+2*n)

    def number():
        return word(0x60ca+2*(word(0x6000) & 255))

    def load(uc, *_):
        w(0x7704, 0)
        w(0x7706, segments[number()])
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    def dispatch(uc, *_):
        nonlocal until, facing
        n = number()
        pc = word(0x6f5a)-1
        local = word(0x6240+34*(word(0x6000) & 255))

        def jump(target):
            w(0x6f5a, target)
            uc.reg_write(UC_X86_REG_IP, 0x652a)

        # Mantener la lectura de Bit[172], el sorteo y el reinicio de la guía.
        # Sustituir el dibujo y la consulta de propiedad por el estado de la sala.
        if n in (200, 201):
            if pc == 0xa:
                w(0x7730+2*265, 0)
                jump(0x1c8 if n == 200 else 0x1f9)
            if pc == (0x24f if n == 200 else 0x280):
                new = variable(166 if n == 200 else 167)
                events.append((tick, n, new))
                active.difference_update(range(4, 36) if n == 200 else (2, *range(36, 61)))
                active.update(pieces[new-1]["areas"])
                jump(0x60e if n == 200 else 0x5d0)
        if n == 206:
            if pc == 0:
                events.append((tick, n, 0))
            if pc == 0x157:
                events.append((tick, n, -1, variable(105)))
            if pc == 0x139:
                jump(0x142 if local in doors(variable(166), variable(167)) else 0x13f)
            if pc in (0x15c, 0x4b):
                events.append((tick, n, local if pc == 0x15c else variable(265)))
        # Medir la marcha en una instancia aparte. Reproducir aquí la
        # duración y el resultado para dejar correr los demás guiones.
        if n == 208 and pc == 0x64:
            require(tick == until, (tick, until))
        if n == 208 and pc == 0:
            end = doors(variable(166), variable(167))[local]
            turns, accepted = probe(frozenset(active), (x, y), end, local, facing)
            duration, facing = len(turns), turns[-1]
            if samples is not None:
                headings.update(enumerate(turns, tick+1))
            events.append((tick, n, local, duration, accepted))
            until = tick+duration
            b(0x4dce+9, 1)
            w(0x3d1a+18, 107 if accepted else 108)
            jump(0x46)

    if state is None:
        cpu.mem_write(DS+0xf000, pack("<HH", 0x600, 0))
        run(0xe4a, 0x600)
    else:
        for addr, value in zip((0x544c, 0x5564), state):
            cpu.mem_write(DS+addr, pack("<I", value))
    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(DS+0x6052, bytes(20))
    for addr, value in ((0x6053, 2), (0x60b7, 2), (0x44e3, 0), (0x4e00, 200),
                        (0x4f78, 39), (0x5bef, 39), (0x5bf0, 39)):
        b(addr, value)
    for addr, value in ((0x60cc, 202), (0x6006, 0x91 if east else 0x5e), (0x6008, 0),
                        (0x32d2, 1), (0x7756, 6), (0x7740, 13), (0x7732, 1),
                        (0x3d1c, x), (0x3d90, y), (0x6262, x), (0x3950, 480 if east else 160),
                        (0x3d1a+16, 100), (0x3d8e+16, 53), (0x3d8e+18, 53)):
        w(addr, value)
    for n, value in ((163, passage), (166, left), (167, right), (263, group), (265, entry)):
        w(0x7730+2*n, value)
    if arrival is not None:
        w(0x60cc, 206)
        w(0x6006, 0)
    heading = initial_facing
    for tick in range(512):
        if arrival is not None:
            x, y = arrival[min(tick, len(arrival)-1)]
            w(0x3d1c, x)
            w(0x3d90, y)
        camera = (480-8*max(0, delay-tick)) if east else (160+8*max(0, delay-tick))
        w(0x21dc, camera)
        w(0x7734, camera)
        w(0x394a, (camera-160)//8)
        b(0x4dce+9, int(tick < until))
        w(0x2ed0, 24)
        run(0x3e8, 0x42f)
        run(0x43a, 0x442)
        run(0x649c, 0x64d7)
        if samples is not None:
            # Después del planificador, antes de mover los actores de este ciclo.
            heading = headings.get(tick, heading)
            registers = (unpack("<I", cpu.mem_read(DS+i, 4))[0] for i in (0x544c, 0x5564))
            samples.append((*registers, heading))
        if tick >= delay and not any(cpu.mem_read(DS+0x6054, 18)) and (arrival is None or not cpu.mem_read(DS+0x6053, 1)[0]):
            break
    else:
        raise ValueError(events)
    state = tuple(unpack("<I", cpu.mem_read(DS+i, 4))[0] for i in (0x544c, 0x5564))
    result = (variable(166), variable(167), variable(163), *state)
    return (result if arrival is None else (*result, facing)), events


def cases(rows):
    for key, frames in rows:
        if frames[0][4] == frames[-1][4]:
            continue
        left, right, ox, oy, _, _, ty = key
        entry = next(n for n, pos in doors(left, right).items()
                     if ((585, 53) if n == 538 else pos) == (ox, oy))
        x, y = frames[-1][:2]
        delay = next(i for i, f in enumerate(reversed(frames), 1) if f[5])-1
        args = (left, right, x, y, entry, delay, 905 if ty == 53 else 906)
        yield args, *measure(*args)


def timing(events):
    # LS 206 lee Var[105] en 0157. Un nuevo LS 206 puede cancelar
    # la búsqueda antes de que se produzca esa lectura.
    ready = max(t for t, n, value, *_ in events if n == 206 and value > 0)
    fields = [3*ready]
    for i, event in enumerate(events):
        if event[1] != 208:
            continue
        start, _, candidate, duration, accepted = event
        delivery, n, action, *rest = next(e for e in events[i+1:] if e[1] in (206, 208))
        require(n == 206 and action in (-1, 0), (event, events))
        if action == -1:
            require(rest == [int(accepted)], (event, rest))
        fields.extend((3*start, candidate, 3*duration, 3*delivery, int(accepted)))
    return tuple(fields)


def compare(exe):
    from cruce_guybrush import cross
    from marcha_cuevas import cases as approaches

    rows = []
    state = None
    for args, result, events in cases(approaches(cross)):
        rows.append(((*args, 0xa943de35, 0x37a9ed27), result, events))
        other, trace = measure(*args, state)
        rows.append(((*args, *(state or (0xa943de35, 0x37a9ed27))), other, trace))
        state = other[-2:]
    require(len(rows) == 112, len(rows))
    data = "".join(" ".join(map(str, key))+"\n" for key, _, _ in rows)
    result = subprocess.check_output([exe, "--intercalado-cuevas"], text=True, input=data)
    for (key, expected, events), line in zip(rows, result.splitlines(), strict=True):
        actual = tuple(map(int, line.split()))
        expected += timing(events)
        require(actual == expected, (key, expected, actual, events))
    searches = sum(event[1:3] == (206, 0) for _, _, events in rows for event in events)
    probes = sum(event[1] == 208 for _, _, events in rows for event in events)
    reads = sum(event[1:3] == (206, -1) for _, _, events in rows for event in events)
    require((searches, probes, reads) == (170, 422, 420), (searches, probes, reads))
    print(f"OK {len(rows)} cruces, {searches} búsquedas, tiempos de {probes} intentos y {reads} lecturas")


if __name__ == "__main__":
    compare(sys.argv[1])
