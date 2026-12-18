"""Estado en cada ciclo en el que LS 205 puede interrumpir LS 206."""
import subprocess
import sys
from entrada_cuevas import arrival, pieces, require


def interruptions():
    previous, facing = 0, 2
    state = (0xa943de35, 0x37a9ed27)
    for _ in range(128):
        samples = []
        result, events, final = arrival(previous, state, True, facing, samples)
        require(len(samples) == result[6]//3+1, (result, events, samples))
        require(samples[-1] == (*result[4:6], final), (result, samples))
        yield (previous, *state, facing), samples[:-1]
        previous = pieces[result[0]-1]["group"]
        state = result[4:6]
        facing = final


def compare(exe):
    rows = list(interruptions())
    data = "".join(" ".join(map(str, key))+"\n" for key, _ in rows)
    result = subprocess.check_output([exe, "--interrumpir-cuevas"], text=True, input=data)
    total = reloads = draws = turns = 0
    for (key, samples), line in zip(rows, result.splitlines(), strict=True):
        values = list(map(int, line.split()))
        require(len(values) == 3*len(samples)+1, (key, len(values)))
        reloads += values[-1]
        for i, sample in enumerate(samples):
            actual = tuple(values[3*i:3*i+3])
            require(sample == actual, (key, i, sample, actual))
            draws += sample[:2] != samples[-1][:2]
            turns += sample[2] != samples[-1][2]
            total += 1
    require((total, reloads, draws, turns) == (1163, 935, 697, 749), (total, reloads, draws, turns))
    print(f"OK {total} interrupciones, {reloads} recargas, {draws} estados aleatorios y {turns} orientaciones corregidos")


if __name__ == "__main__":
    compare(sys.argv[1])
