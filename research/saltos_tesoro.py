"""Escape en cada ciclo de LS 200, con pulsaciones repetidas hasta la entrega."""
import subprocess
import sys

from reloj_tesoro import measure, require


def compare(exe):
    branches = []
    normal = dict(measure(branches))
    rows = subprocess.check_output([exe, '--saltos-tesoro'], text=True).splitlines()
    require(len(rows) == normal[0x219], 'duración normal')
    for expected, line in zip(branches, rows, strict=True):
        actual = list(map(int, line.split()))
        require(actual == expected, (expected, actual))
    positions = {row[1] for row in branches}
    require(positions == set(range(0, 177, 8)), positions)
    print(len(rows), 'puntos de interrupción,', len(positions), 'posiciones de cámara')
    print(sum(len(row)//2-1 for row in branches), 'ciclos de regreso coincidentes')


if __name__ == '__main__':
    compare(sys.argv[1])
