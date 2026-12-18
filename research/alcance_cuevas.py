"""Compara la proyección de las puertas de la sala 39 con la rutina CAE2."""
import json
import subprocess
import sys
from struct import pack, unpack

from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_SP
from marcha import ROOT, prepare, require
from guia_cuevas import verify


def projections():
    # prepare reserva el actor 1 para la prueba aislada. Darle las clases
    # de la sonda 9 antes de ejecutar la búsqueda del suelo.
    machine = prepare(43, 114, 0, 39, 0)
    cpu = machine.cpu
    for value in (22, 148):
        cpu.reg_write(UC_X86_REG_SI, 1)
        cpu.reg_write(UC_X86_REG_DI, value)
        machine.run(0x9a58, 0x9aa9)
    room = json.loads((ROOT / "game/rooms/0039.json").read_bytes())
    pieces = json.loads((ROOT / "game/rooms/laberinto.json").read_bytes())
    objects = {row["id"]: row["approach"] for row in room["objects"]}
    require(cpu.mem_read(0x42000, 1)[0] == len(room["areas"]) == 61, "BX")
    for left, a in enumerate(pieces[:10], 1):
        for right, b in enumerate(pieces[10:], 11):
            if a["group"] != b["group"]:
                continue
            active = {0, 1, 3, *a["areas"], *b["areas"]}
            for i in range(61):
                cpu.mem_write(0x42000 + 1 + 20*i + 17, bytes([0 if i in active else 128]))
            doors = {n: objects[n] for n in (538, 905, 906)}
            for n, x, y, *_ in a["layers"] + b["layers"]:
                if n in (507, 508, 509, 510):
                    dx, dy = objects[n]
                    doors[n] = x + dx, y + dy
            for n, (x, y) in doors.items():
                cpu.reg_write(UC_X86_REG_SP, 0xf000)
                cpu.mem_write(0x3f000, pack("<HHhh", 0x7000, 0, x, y))
                machine.run(0xcae2, 0x7000, limit=300000)
                px, py = (unpack("<h", cpu.mem_read(machine.DS + i, 2))[0]
                          for i in (0x2eea, 0x2efe))
                yield (left, right, n), (x, y, px, py, int(max(abs(px-x), abs(py-y)) < 8))


def edges(exe):
    machine = prepare(43, 114, 0, 39, 0)
    cpu = machine.cpu
    cases = []
    floor = cpu.mem_read(0x42000, 1 + 61*20)
    for i in range(floor[0]):
        corners = [unpack("<hh", floor[j:j+4]) for j in range(1+i*20, 17+i*20, 4)]
        for a, b in zip(corners, corners[1:] + corners[:1]):
            for dx in (-31, -8, -1, 0, 1, 8, 31):
                for dy in (-31, -8, -1, 0, 1, 8, 31):
                    x = (a[0]+b[0])//2 + dx
                    y = (a[1]+b[1])//2 + dy
                    cases.append((*a, *b, x, y))
    data = "".join(" ".join(map(str, row)) + "\n" for row in cases)
    rows = subprocess.check_output([exe], input=data, text=True).splitlines()
    for case, row in zip(cases, rows, strict=True):
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.mem_write(0x3f000, pack("<HH6h", 0x7000, 0, *case))
        machine.run(0xce06, 0x7000)
        ref = tuple(unpack("<h", cpu.mem_read(machine.DS + i, 2))[0]
                    for i in (0x1d84, 0x1f98))
        require(tuple(map(int, row.split())) == ref, (case, row, ref))
    print(f"OK {len(rows)} proyecciones en los bordes de {floor[0]} zonas")


def compare(exe):
    verify()
    expected = dict(projections())
    rows = subprocess.check_output([exe, "--alcance-cuevas"], text=True).splitlines()
    exact = accepted = 0
    for row in rows:
        l, r, n, *values = map(int, row.split())
        ref = expected.pop((l, r, n))
        require(tuple(values) == ref, (row, ref))
        exact += tuple(values) == ref
        accepted += ref[-1]
    require(not expected, expected)
    print(f"OK {len(rows)} posiciones, {accepted} dentro del alcance, {exact} puntos idénticos")


if __name__ == "__main__":
    compare(sys.argv[1])
    if len(sys.argv) > 2:
        edges(sys.argv[2])
