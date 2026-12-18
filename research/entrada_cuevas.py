"""EN 39, selección de piezas, entrada y primera indicación del navegante."""
import subprocess
import sys
from struct import pack, unpack
from intercalado_cuevas import DS, ROOT, doors, measure, message_clock, pieces, require, scales, timing, trial


index = (ROOT/"MONKEY/000.LFL").read_bytes()
objects = index.index(bytes.fromhex("a8 0f 00 00 30 4f e8 03"))+8
initial_owner = index[objects+4*311+3] & 15
require(initial_owner == 15, initial_owner)


def select(previous, state, owns):
    cpu, records, run, word, _ = message_clock()

    def w(offset, value):
        cpu.mem_write(DS+offset, pack("<H", value))

    def execute(block, start, end, handler=None):
        cpu.mem_write(0x40000, block)
        w(0x6f5a, start)
        w(0x6f5c, 0x4000)
        for _ in range(512):
            pc = word(0x6f5a)
            if pc == end:
                return
            require(start <= pc < end, (start, end, pc))
            jump = handler(pc) if handler else None
            if jump is None:
                run(0x64fe, 0x652a)
            else:
                w(0x6f5a, jump)
        raise ValueError("No termina la selección de entrada")

    for addr, value in zip((0x544c, 0x5564), state):
        cpu.mem_write(DS+addr, pack("<I", value))
    w(0x7732, 1)
    w(0x7730+263*2, previous)
    en = records[39, "EN"][2][6:]
    for _ in range(64):
        execute(en, 0x34, 0x66)
        execute(records[39, "LS_0200"][2][7:], 0x1c8, 0x24f)
        execute(records[39, "LS_0201"][2][7:], 0x1f9, 0x280)
        left, right = (word(0x7730+2*n) for n in (166, 167))
        available = doors(left, right)
        if len(available) > 3:
            break
        # LS 204 llama a SC 106, que vuelve a cargar la sala.
    else:
        raise ValueError("Sin puertas móviles")

    def place(pc):
        # Conservar los saltos y las asignaciones de Var[265]. Simular
        # getState con las capas de la pareja y separar la marcha del actor.
        for i, door in enumerate((510, 509, 507, 508)):
            if pc == 0x26+40*i:
                return (0x39 if door in available else 0x41)+40*i
        return {0xc6: 0xcf, 0xd4: 0xdb}.get(pc)

    execute(records[39, "LS_0204"][2][7:], 0x1b, 0xde, place)
    entry = word(0x7730+2*265)
    require(entry in available, (left, right, entry))
    w(0x7730, 1 if owns else initial_owner)
    scripts = []

    def launch(pc):
        if pc in (0x87, 0x8a):
            scripts.append(en[pc+1])
            return pc+3

    execute(en, 0x80, 0x8d, launch)
    require(scripts == ([207, 206] if owns else []), scripts)
    state = tuple(unpack("<I", cpu.mem_read(DS+i, 4))[0] for i in (0x544c, 0x5564))
    return left, right, entry, state, bool(scripts)


def arrival(previous, state, owns):
    left, right, entry, state, search = select(previous, state, owns)
    if not search:
        return (left, right, entry, 0, *state, 0), []
    origin = doors(left, right)[entry]
    path = [origin]
    if entry == 538:
        active = {0, 1, 3, *pieces[left-1]["areas"], *pieces[right-1]["areas"]}
        row = trial(active, scales, origin, (585, 53), 255, 2, (8, 2), probe=False)
        path = [row["start"][:2]]+[sample[:2] for sample in row["frames"]]
    result, events = measure(left, right, *path[0], entry, 0, 0, state, arrival=path)
    return (left, right, entry, *result[2:], *timing(events)), events


def cases():
    for owns in (0, 1):
        previous = 0
        state = (0xa943de35, 0x37a9ed27)
        for _ in range(128):
            result, events = arrival(previous, state, owns)
            yield (previous, *state, owns), result, events
            previous = pieces[result[0]-1]["group"]
            state = result[4:6]


def compare(exe):
    rows = list(cases())
    require(len(rows) == 256, len(rows))
    data = "".join(" ".join(map(str, key))+"\n" for key, _, _ in rows)
    result = subprocess.check_output([exe, "--entrada-cuevas"], text=True, input=data)
    for (key, expected, events), line in zip(rows, result.splitlines(), strict=True):
        actual = tuple(map(int, line.split()))
        require(actual == expected, (key, expected, actual, events))
    pairs = {result[:2] for key, result, events in rows}
    entrances = {result[2] for key, result, events in rows}
    attempts = sum(event[1] == 208 for _, _, events in rows for event in events)
    require(len(pairs) == 24 and entrances == {507, 508, 509, 510, 538}, (pairs, entrances))
    require(attempts == 290, attempts)
    print(f"OK {len(rows)} entradas, {len(pairs)} parejas, {len(entrances)} puertas y {attempts} intentos")


if __name__ == "__main__":
    compare(sys.argv[1])
