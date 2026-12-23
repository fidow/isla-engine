"""Compara el reloj de SC 65 y mide LS 201 y LS 215 en la copia de referencia."""
import subprocess
import sys

from bloques import index_disks, root
from pasos import require
from ritmo_melee import Scheduler


def mug(scheduler, code, room):
    """Una muestra al comienzo de cada cesión. El desgaste se resta antes de ceder."""
    scheduler.word(0x7730 + 4*2, room)
    wear = {}

    def record(vm, pc):
        if pc == 0x7b:
            value = vm.number(0x7730 + 232*2)
            wear[vm.tick] = value if value < 0x8000 else value - 0x10000

    # Saltar exclusivamente los cambios de objetos y textos del guion.
    scheduler.run(code, 0x2b, 0xb3, {0x2f: 0x44, 0x83: 0x98, 0x9c: 0xaf},
                  callback=record, limit=800)
    melt, almost, scrap, removed = (t for pc, t, _ in scheduler.events
                                    if pc in (0x2f, 0x83, 0x9c, 0xb3))
    require(list(wear) == list(range(melt, almost)), (room, melt, almost))
    print('SC 65, sala', room, 'ciclos', melt, almost, scrap, removed)
    for t in range(1, removed + 1):
        if t < melt:
            stage, left = 2, 3*(melt - t)
        elif t < almost:
            stage, left = 3, wear[t]
        elif t < scrap:
            stage, left = 4, 3*(scrap - t)
        elif t < removed:
            stage, left = 5, 3*(removed - t)
        else:
            stage, left = 0, 0
        yield room, 3*t, stage, left


def poses(exe, script, duration):
    from tiempos_cuevas import sequence

    require(script[5:8] == script[0x16:0x19] == bytes.fromhex('91 01 00'), 'actor de LS 215')
    actions = {0: script[8], duration: script[0x19]}
    require(actions == {0: 11, 11: 3}, actions)
    expected = [cells for face in range(4) for cells in sequence(1, face, actions, duration+2)]
    rows = subprocess.check_output([exe, '--poses-barril'], text=True).splitlines()
    for i, (row, cells) in enumerate(zip(rows, expected, strict=True)):
        require(tuple(map(int, row.split())) == cells, (i, row, cells))
    print(len(expected), 'composiciones de las acciones 11 y 3 en el traje 1')


def check(exe, town=None):
    blocks = index_disks(root / 'MONKEY')
    s = Scheduler()
    code = blocks[41, 'SC_0065'][2][6:]
    output = subprocess.check_output([exe, '--clock'], text=True).splitlines()
    expected = [v for room in (41, 28, 33, 35, 34, 31) for v in mug(s, code, room)]
    for i, (line, row) in enumerate(zip(output, expected, strict=True)):
        require(tuple(map(int, line.split())) == row, (i, line, row))
    pour = s.run(blocks[41, 'LS_0215'][2][7:], 0x0d, 0x11)
    bubbles = [s.run(blocks[41, 'LS_0201'][2][7:], 0x18, 0x1b, local={0: 6*i})
               for i in range(5)]
    require(pour == 11 and bubbles == [1, 2, 3, 4, 5], (pour, bubbles))
    if town:
        poses(town, blocks[41, 'LS_0215'][2][7:], pour)
    print(len(expected), 'muestras de SC 65. LS 215 en', 3*pour,
          'pasos. LS 201 en', [3*t for t in bubbles], 'pasos')


if __name__ == '__main__':
    check(*sys.argv[1:])
