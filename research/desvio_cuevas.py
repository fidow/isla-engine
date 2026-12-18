"""Desviar a Guybrush mientras LS 206 todavía prueba destinos en la sala 39."""
import subprocess
import sys
from functools import lru_cache

from unicorn.x86_const import UC_X86_REG_SP
from entrada_cuevas import doors, measure, pieces, require, scales, select, series, trial
from marcha import begin_order
from sonda_cuevas import project


@lru_cache(None)
def path(left, right, entry, redirects):
    active = {0, 1, 3, *pieces[left-1]["areas"], *pieces[right-1]["areas"]}
    origin = doors(left, right)[entry]

    def move(vm, tx, ty, arrival):
        cpu = vm.cpu
        if entry == 538:
            begin_order(vm, tx, ty, arrival)
        frames = []
        for tick in range(512):
            for time, x, y in redirects:
                if tick == time:
                    px, py, _ = project(vm, x, y)
                    begin_order(vm, px, py, 255)
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            vm.run(0xb81c, 0xb83d, limit=50000)
            frames.append((vm.read(0x3d1a), vm.read(0x3d8e)))
            if tick >= redirects[-1][0] and not cpu.mem_read(vm.DS+0x4dcf, 1)[0]:
                return frames
        raise ValueError((left, right, entry, redirects))

    row = trial(active, scales, origin, (585, 53), 255, 2, (8, 2), probe=False, motion=move)
    return [row["start"][:2], *row["frames"]]


def cases(baseline):
    previous = 0
    seed = (0xa943de35, 0x37a9ed27)
    for result, events in baseline:
        facing, _, left, right, entry, _, first, second, duration = result[:9]
        if sum(event[1] == 208 for event in events) > 1:
            l, r, door, state, _ = select(previous, seed, True)
            require((l, r, door) == (left, right, entry), result)
            east = doors(l, r)[door][0] >= 320
            for y in (53, 117):
                redirects = ((1, 336 if east else 304, y),)
                for repeat in (False, True):
                    if repeat:
                        redirects += ((4, 570 if east else 120, 170-y),)
                    positions = path(l, r, door, redirects)
                    data, trace = measure(l, r, *positions[0], door, 0, 0, state,
                                          arrival=positions, initial_facing=facing)
                    ready = max(t for t, n, value, *_ in trace if n == 206 and value > 0)
                    key = (previous, *seed, facing, y, int(repeat))
                    expected = (*data, ready, *positions[min(ready, len(positions)-1)])
                    yield key, expected, trace, duration//3
        previous = pieces[left-1]["group"]
        seed = (first, second)


def compare(exe):
    rows = list(cases(series()))
    require(len(rows) == 212, len(rows))
    data = "".join(" ".join(map(str, key))+"\n" for key, *_ in rows)
    for mode in ("--desvio-cuevas", "--desvio-guardado"):
        result = subprocess.check_output([exe, mode], input=data, text=True)
        for (key, expected, trace, _), line in zip(rows, result.splitlines(), strict=True):
            actual = tuple(map(int, line.split()))
            require(actual == expected, (mode, key, expected, actual, trace))
    changed = sum(row[6] != original for _, row, _, original in rows)
    print(f"OK {len(rows)} desvíos con y sin recarga, {changed} tiempos distintos al paseo inicial")


if __name__ == "__main__":
    compare(sys.argv[1])
