"""Segunda orden de cruce desde la llegada anterior de LS 202."""
import json
import sys
from cruce_guybrush import compare_routes, cross
from relevo_cuevas import arrivals, replace
from sonda_cuevas import ROOT, project, require


def returns():
    pieces = json.loads((ROOT/"game/rooms/laberinto.json").read_bytes())
    for key, vm, landing in arrivals():
        l, r, *_, y = key
        east = landing[4] == 320
        cpu = vm.cpu
        memory = bytes(cpu.mem_read(0, 0x50000))
        registers = cpu.context_save()
        edge = int.from_bytes(cpu.mem_read(vm.DS+0x6262, 2), "little")
        require(edge == landing[0], (key, edge))
        for index, piece in enumerate(pieces, 1):
            if index in (l, r) or (index <= 10) != east or piece["group"] != pieces[l-1]["group"]:
                continue
            cpu.context_restore(registers)
            cpu.mem_write(0, memory)
            pair, _, _ = replace(vm, l, r, piece["group"], None, forced=index)
            require(pair == ((index, r) if east else (l, index)), (key, pair, index))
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
