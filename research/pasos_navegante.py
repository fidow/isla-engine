"""Compara los pasos del actor 11 y la orientación que toma el actor 10."""
from collections import Counter
import json
from pathlib import Path
from struct import pack
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_DI, UC_X86_REG_SI
from pasos import Original, require, ROOT
from sonda_cuevas import cases, trial, table


def facing(machine, start, end):
    cpu = machine.cpu
    cpu.reg_write(UC_X86_REG_BP, 0xf000)
    cpu.reg_write(UC_X86_REG_SI, 10)
    cpu.reg_write(UC_X86_REG_DI, 11)
    cpu.mem_write(0x3effc, pack("<hh", start[1], start[0]))
    for addr, value in ((0x563c, end[0]), (0x59e4, end[1]), (0x4fe2+2*11, 24)):
        cpu.mem_write(machine.DS+addr, pack("<h", value))
    machine.run(0x89eb, 0x8a31)
    return cpu.mem_read(machine.DS+0x534c+10, 1)[0]


def curve():
    pieces = json.loads((ROOT / "game/rooms/laberinto.json").read_bytes())
    room = json.loads((ROOT / "game/rooms/0039.json").read_bytes())
    active = {0, 1, 3, *pieces[0]["areas"], *pieces[11]["areas"]}
    scales = [table(Original(), row) for row in room["scaling"][:2]]
    for x in (422, 516, 517):
        data = trial(active, scales, (x,53), (542,47), 3, 2, (8,2))
        yield dict(pair=(1,12), candidate=510, **data)


def compare(exe, rows):
    machine = Original()
    data = []
    expected = []
    for row in rows:
        x, y = row["start"][:2]
        tx, ty = row["target"][:2]
        door = row["candidate"]
        data.append(" ".join(map(str, (*row["pair"], x, y, door))))
        frames = row["frames"]
        steps = [frames[min(i, len(frames)-1)][:2] for i in range(3)]
        near = 507 <= door <= 510 and max(abs(x-tx), abs(y-ty)) <= 25
        direction = 3 if near else facing(machine, (x, y), steps[-1])
        expected.append([v for p in steps for v in p] + [direction])
    result = subprocess.check_output([exe, "--rumbo-cuevas"], text=True,
                                     input="\n".join(data)+"\n")
    for key, ref, line in zip(data, expected, result.splitlines(), strict=True):
        require(list(map(int, line.split())) == ref, (key, ref, line))
    print(len(expected), "órdenes,", len(expected)*3, "posiciones,", Counter(r[-1] for r in expected))


if __name__ == "__main__":
    rows = json.loads(Path(sys.argv[2]).read_bytes()) if len(sys.argv)>2 else list(cases(2, (8,2)))
    require(len(rows) == 228, "entradas de la sala 39")
    compare(sys.argv[1], rows + list(curve()))
