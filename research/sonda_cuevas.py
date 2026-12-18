"""Órdenes de marcha aisladas de LS 208. No mide la espera del guion padre."""
from collections import Counter
import json
from struct import pack, unpack
import sys

from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_SP
from marcha import ROOT, prepare, order, require
from profundidad import table, Original
from rutas_cuevas import matrix


def project(machine, x, y):
    cpu = machine.cpu
    cpu.reg_write(UC_X86_REG_SP, 0xf000)
    cpu.mem_write(0x3f000, pack("<HHhh", 0x7000, 0, x, y))
    machine.run(0xcae2, 0x7000, limit=300000)
    px, py = (unpack("<h", cpu.mem_read(machine.DS + i, 2))[0]
              for i in (0x2eea, 0x2efe))
    return px, py, cpu.mem_read(machine.DS + 0x6f32, 1)[0]


def trial(active, scales, start, end, facing, initial, speed=(255, 255), *, probe=True, motion=order):
    # Usar el primer actor del banco de marcha con los atributos de la sonda.
    machine = prepare(43, 114, initial, 39, 0)
    cpu = machine.cpu
    matrix(machine, active)
    cpu.mem_write(machine.DS + 0x2e92, b"\x01")
    for value in ((22, 148) if probe else ()):
        cpu.reg_write(UC_X86_REG_SI, 1)
        cpu.reg_write(UC_X86_REG_DI, value)
        machine.run(0x9a58, 0x9aa9)
    for i, data in enumerate(scales):
        cpu.mem_write(0x43006 + 256*i, data)
        cpu.mem_write(machine.DS + 0x6fb2 + 4*i, pack("<HH", 0, 0x4300 + 16*i))
    x, y, zone = project(machine, *start)
    require(zone in active, (start, zone))
    scale = unpack("<H", cpu.mem_read(0x42001 + 20*zone + 18, 2))[0]
    for addr, value in ((0x3d1c, x), (0x3d90, y), (0x4fc2, speed[0]), (0x4ffe, speed[1]), (0x38c4, scale)):
        cpu.mem_write(machine.DS + addr, pack("<H", value))
    for addr in (0x4f55, 0x3109):
        cpu.mem_write(machine.DS + addr, bytes([zone]))
    tx, ty, dest = project(machine, *end)
    frames = motion(machine, tx, ty, arrival=facing)
    px, py = frames[-1][:2]
    return dict(start=(x, y, zone), target=(tx, ty, dest), frames=frames,
                accepted=max(abs(px-end[0]), abs(py-end[1])) < 8)


def cases(initial=0, speed=(255, 255)):
    pieces = json.loads((ROOT / "game/rooms/laberinto.json").read_bytes())
    room = json.loads((ROOT / "game/rooms/0039.json").read_bytes())
    objects = {row["id"]: row for row in room["objects"]}
    sa = next((ROOT / "src/salas").glob("*/LE/LF_0039/RO/SA")).read_bytes()
    scales = [table(Original(), unpack("<4H", sa[i:i+8])) for i in (6, 14)]
    for l, left in enumerate(pieces[:10], 1):
        for r, right in enumerate(pieces[10:], 11):
            if left["group"] != right["group"]:
                continue
            active = {0, 1, 3, *left["areas"], *right["areas"]}
            doors = {n: objects[n]["approach"] for n in (538, 905, 906)}
            for n, x, y, *_ in left["layers"] + right["layers"]:
                if n in (507, 508, 509, 510):
                    dx, dy = objects[n]["approach"]
                    doors[n] = x + dx, y + dy
            if len(doors) == 3:
                continue
            for entry, point in doors.items():
                if entry in (905, 906):
                    continue
                start = (585, 53) if entry == 538 else point
                for candidate, end in doors.items():
                    if candidate == entry and entry != 538:
                        continue
                    data = trial(active, scales, start, end, objects[candidate]["facing"], initial, speed)
                    yield dict(pair=(l, r), entry=entry, candidate=candidate, initial=initial, **data)


if __name__ == "__main__":
    rows = list(cases(int(sys.argv[1]) if len(sys.argv) > 1 else 0))
    if len(sys.argv) > 2:
        from pathlib import Path
        Path(sys.argv[2]).write_text(json.dumps(rows, indent=2), encoding="utf8")
    print(len(rows), "órdenes", Counter((len(row["frames"]), row["accepted"]) for row in rows))
