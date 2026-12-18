"""Sustitución de la mitad fuera de cámara con LS 200/201 y regreso de LS 202."""
from functools import lru_cache
from struct import pack, unpack
import json
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_SP
from bloques import index_disks
from cruce_guybrush import cross
from rutas_cuevas import rebuild_matrix
from sonda_cuevas import ROOT, project, require
from marcha_cuevas import cases as approaches


def arrivals():
    original = None

    def first(vm, tx, ty, arrival):
        nonlocal original
        original = vm
        return cross(vm, tx, ty, arrival)

    for key, frames in approaches(first):
        if frames[0][4] == frames[-1][4]:
            continue
        yield key, original, frames[-1]


@lru_cache(None)
def scripts():
    records = index_disks(ROOT/"MONKEY")
    return [records[39, name][2][7:] for name in ("LS_0200", "LS_0201")]


def replace(vm, west, east, group, state, *, forced=None):
    cpu = vm.cpu
    # Invalidar el código traducido con los interceptores de LS 202.
    cpu.ctl_flush_tb()
    hidden_east = vm.read(0x3d1a) < 320
    block = scripts()[hidden_east]
    start, end = (0x1e1, 0x5bf) if hidden_east else (0x1b4, 0x5f6)
    cpu.mem_write(0x40000, block)
    cpu.reg_write(UC_X86_REG_SP, 0xf000)
    if state is None:
        cpu.mem_write(0x3f000, pack("<HH", 0x600, 0))
        vm.run(0xe4a, 0x600)
    else:
        for offset, value in zip((0x544c, 0x5564), state):
            cpu.mem_write(vm.DS+offset, pack("<I", value))
    for var, value in ((166, west), (167, east), (263, group)):
        cpu.mem_write(vm.DS+0x7730+2*var, pack("<H", value))
    cpu.mem_write(vm.DS+0x6f5a, pack("<HH", start, 0x4000))
    cpu.mem_write(vm.DS+0x6052, bytes(20))
    # Otra ranura para preservar Local[0] del cruce en la ranura 1.
    cpu.mem_write(vm.DS+0x6000, bytes([2]))
    for _ in range(512):
        pc = unpack("<H", cpu.mem_read(vm.DS+0x6f5a, 2))[0]
        if pc == end:
            break
        require(start <= pc < end, (pc, start, end))
        if forced is not None and pc == (0x1f9 if hidden_east else 0x1c8):
            # Ensayo exhaustivo. Sustituir sólo el sorteo y conservar la escritura de Var[166/167].
            cpu.mem_write(vm.DS+0x6284, pack("<H", forced))
            cpu.mem_write(vm.DS+0x6f5a, pack("<H", 0x27b if hidden_east else 0x24a))
            continue
        # drawObject, setClass y la llamada a LS 211 no definen el suelo.
        skip = {0x05: 7, 0x5d: 7, 0x0a: 9}.get(block[pc])
        if skip:
            cpu.mem_write(vm.DS+0x6f5a, pack("<H", pc+skip))
        else:
            vm.run(0x64fe, 0x652a, limit=50000)
    else:
        raise ValueError("No termina la sustitución")
    pair = tuple(unpack("<H", cpu.mem_read(vm.DS+0x7730+2*i, 2))[0] for i in (166, 167))
    state = tuple(unpack("<I", cpu.mem_read(vm.DS+i, 4))[0] for i in (0x544c, 0x5564))
    flags = cpu.mem_read(0x42012, 61*20)[::20]
    require(set(flags) <= {0, 128}, flags)
    active = sum(1 << i for i, flag in enumerate(flags) if not flag)
    rebuild_matrix(vm)
    return pair, state, active


def cases():
    pieces = json.loads((ROOT/"game/rooms/laberinto.json").read_bytes())
    state = None
    for key, vm, landing in arrivals():
        west, east, *_, y = key
        pair, state, active = replace(vm, west, east, pieces[west-1]["group"], state)
        require(pair != (west, east), key)
        edge = unpack("<H", vm.cpu.mem_read(vm.DS+0x6262, 2))[0]
        require(edge == landing[0], (key, edge, landing))
        tx, ty, _ = project(vm, 323 if landing[4] else 316, y)
        frames = cross(vm, tx, ty, 255, threshold=edge)
        yield key, (*pair, *state, active), frames


def compare(exe):
    rows = list(cases())
    require(len(rows) == 56, len(rows))
    data = "".join(" ".join(map(str, key))+"\n" for key, _, _ in rows)
    result = subprocess.check_output([exe, "--relevo-cuevas"], text=True, input=data)
    total = 0
    for (key, header, frames), line in zip(rows, result.splitlines(), strict=True):
        values = list(map(int, line.split()))
        require(tuple(values[:5]) == header, (key, header, values[:5]))
        require(len(values) == 5+6*len(frames), key)
        for i, frame in enumerate(frames):
            actual = tuple(values[5+6*i:11+6*i])
            require(actual == frame, (key, i+1, frame, actual))
        total += len(frames)
    print(f"OK {len(rows)} sustituciones, registros, zonas y {total} ciclos de regreso")


if __name__ == "__main__":
    compare(sys.argv[1])
