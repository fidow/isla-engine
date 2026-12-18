"""Segunda orden de cruce desde la llegada anterior de LS 202."""
import json
import sys
from cruce_guybrush import compare_routes, cross
from marcha_cuevas import cases
from sonda_cuevas import ROOT, matrix, project, require


def returns():
    pieces = json.loads((ROOT/"game/rooms/laberinto.json").read_bytes())
    original = None

    def first(vm, tx, ty, arrival):
        nonlocal original
        original = vm
        return cross(vm, tx, ty, arrival)

    for key, frames in cases(first):
        if frames[0][4] == frames[-1][4]:
            continue
        l, r, *_, y = key
        east = frames[-1][4] == 320
        vm = original
        cpu = vm.cpu
        memory = bytes(cpu.mem_read(0, 0x50000))
        registers = cpu.context_save()
        edge = int.from_bytes(cpu.mem_read(vm.DS+0x6262, 2), "little")
        require(edge == frames[-1][0], (key, edge))
        for index, piece in enumerate(pieces, 1):
            if index in (l, r) or (index <= 10) != east or piece["group"] != pieces[l-1]["group"]:
                continue
            cpu.context_restore(registers)
            cpu.mem_write(0, memory)
            retained = pieces[(r if east else l)-1]
            matrix(vm, {0, 1, 3, *retained["areas"], *piece["areas"]})
            tx, ty, _ = project(vm, 323 if east else 316, y)
            route = cross(vm, tx, ty, 255, threshold=edge)
            yield (*key, index), route


def compare(exe):
    rows = list(returns())
    origins = {key[:-1] for key, _ in rows}
    require(len(origins) == 56, len(origins))
    compare_routes(exe, "--vuelta-cuevas", rows, (118,45,62))


if __name__ == "__main__":
    compare(sys.argv[1])
