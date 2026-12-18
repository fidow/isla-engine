"""Compara el traje 43 y la petición de sonido de cada ciclo de LS 200."""
import subprocess
import sys
from struct import pack, unpack_from

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_SP

from bloques import require, transform
from capas_marcha import atlas, costume
from marcha import ROOT, prepare
from reloj_tesoro import measure


def sample(number, events):
    o = prepare(392, 108, 2, 64, 0)
    cpu = o.cpu
    raw = atlas(number)[0]
    disk = (ROOT / 'MONKEY/DISK05.LEC').read_bytes().translate(transform)
    require(raw in disk, ('traje', number))
    cpu.mem_write(o.DS+0x2e92, b'\1')
    paint = costume(o, number, 2)
    sounds = []

    def play(uc, *_):
        sp = uc.reg_read(UC_X86_REG_SP)
        sounds.append(unpack_from('<H', uc.mem_read(0x30000+sp+4, 2))[0])

    # BC60 selecciona al actor y pasa el efecto a 8148. Registrar la petición antes de entrar en el controlador.
    cpu.hook_add(UC_HOOK_CODE, play, begin=0x8148, end=0x8148)
    cpu.mem_write(0x8148, b'\xcb')
    for start, stop, pose, sound in events:
        cpu.mem_write(o.DS+0x44c8, bytes([sound]))
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.mem_write(0x3f004, pack('<H', 4*pose+2))
        o.run(0xd80a, 0xd928)
        for cycle in range(start, stop):
            sounds.clear()
            action, layers = paint()
            require(action == pose, (cycle, pose, action))
            o.run(0xbc60, 0xbcac)
            require(len(sounds) <= 1, sounds)
            yield cycle, action, dict(layers), sounds[0] if sounds else 0


def main():
    control = [(t, s) for t, _, _, s in sample(35, [(0, 8, 6, 9)]) if s]
    require(control == [(1, 9), (5, 9)], control)
    times = dict(measure())
    stages = [(0x35, 0x40, 6, 59), (0x40, 0x96, 2, 59),
              (0x176, 0x181, 6, 59), (0x181, 0x1ee, 2, 59),
              (0x1ee, 0x1f4, 9, 60), (0x1f4, 0x202, 8, 60), (0x202, 0x219, 7, 60)]
    events = [(times[a], times[b], pose, sound) for a, b, pose, sound in stages]
    expected = []
    for t, pose, layers, sound in sample(43, events):
        require(set(layers) <= {0, 1}, layers)
        expected.append((t, pose, layers.get(0, -1), layers.get(1, -1), sound))
    print('Control del traje 35', control)
    print('Traje 43', len(expected), 'ciclos y', sum(bool(r[-1]) for r in expected), 'peticiones')
    if len(sys.argv) > 1:
        rows = subprocess.check_output([sys.argv[1], '--pala'], text=True).splitlines()
        for row, event in zip(rows, expected, strict=True):
            require(tuple(map(int, row.split())) == event, (row, event))
        print('Coinciden las capas, poses y peticiones con C++')


if __name__ == '__main__':
    main()
