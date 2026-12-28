"""Compara píxeles VGA del duende durante la entrega, el cruce y la reacción.

Compilar contraste_comercio_puente.cpp con los mismos includes que la prueba
de pueblo y pasar su ejecutable. El aviso y el cuerpo se aíslan sobre fondos
uniformes distintos para detectar también los contornos de color cero.
"""
import subprocess
import sys
from struct import pack

from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_SP, UC_X86_REG_SS

from capas_marcha import atlas, prepare_costume
from comercio import across_bridge, delay, timeline
from fuentes_comercio import DS, Fonts
from marcha import prepare, require


def warning():
    original = Fonts()
    cpu = original.cpu
    cpu.mem_write(DS+0x5be7+5, b'\0')
    original.op(57, 'EN', 0x1f)
    original.op(57, 'LS_0200', 3)
    # Omitir solo las poses de boca mientras se mide el rótulo.
    cpu.mem_write(DS+0x3d34+5, b'\0')
    count, ink = original.raster(57, 'LS_0203', 0x28, 5, x=135, y=120)
    require((count, original.word(0x5978), original.word(0x5108),
             original.word(0x536c), original.byte(0x34c1)) == (16,108,160,40,2),
            'aviso de LS 203')
    first = bytes(cpu.mem_read(0x90006, 320*144))
    mask = bytes(cpu.mem_read(0xa0006, 40*144))
    for cycle in range(1,19):
        cpu.reg_write(UC_X86_REG_DI, 6)
        original.run(0x423, 0x42f)
        original.run(0xa2cc, 0xa5c6)
        require(cpu.mem_read(0x90006, len(first)) ==
                (first if cycle < 18 else bytes([254])*len(first)), ('tinta',cycle))
        require(cpu.mem_read(0xa0006, len(mask)) ==
                (mask if cycle < 18 else bytes(len(mask))), ('máscara',cycle))
    return 3*cycle, ink


def moves():
    hand = delay(57, 'LS_0204', 0x2e, 0x40, {0x30:0x34, 0x36:0x3a})
    path, _, _ = across_bridge()
    yield 6, hand//3
    yield 7, len(path)-1
    keys = [0,14,29,49,62,71,83]
    poses = timeline(57, 'LS_0205', 0, 0x60, skip={i:i+3 for i in keys}, keep=keys)
    for i, (a, b) in enumerate(zip(poses, poses[1:])):
        yield 8+i, (b[1]-a[1])//3


def actor_frames(room, costume, x, y, facing, actions):
    """Componer un actor de escala plena sin máscara en la ranura de prueba 1."""
    vm = prepare(x, y, facing, room, 0)
    cpu = vm.cpu
    cpu.mem_map(0x50000, 0x20000)
    prepare_costume(vm, costume, facing)
    for cls in (150,149):
        cpu.reg_write(UC_X86_REG_SI, 1)
        cpu.reg_write(UC_X86_REG_DI, cls)
        vm.run(0x9a58, 0x9aa9)
    # Conservar el dibujo completo en memoria. Solo se omite el aviso
    # de región sucia y la llamada al dispositivo de sonido.
    cpu.mem_write(0xe4c6, b'\xcb')
    cpu.mem_write(0x8148, b'\xcb')
    cpu.mem_write(DS+0x557a, bytes([255])*16)
    for address, value in ((0x3b9c,144),(0x6f70,0x5000),(0x6f90,0x6000),
                           (0x6f2a,5760),(0x6f2c,11520),(0x7742,11),(0x2e92,1),
                           (0x6230,x),(0x64e8,y),(0x2284,255),(0x2e90,255)):
        cpu.mem_write(DS+address, pack('<H', value))
    cpu.reg_write(UC_X86_REG_SS, DS >> 4)

    def run(start, end):
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(start, end, limit=3000000)

    run(0xbcae, 0xbd0a)
    palette = atlas(costume)[0][8:24]
    require(cpu.mem_read(DS+0x7720,16) == palette and 127 not in palette, ('paleta',costume))
    blank = bytes([127])*(320*144)
    for pose, cycles in actions:
        cpu.mem_write(DS+0xf004, pack('<H', pose*4+facing))
        cpu.mem_write(DS+0x7713, b'\1')
        run(0xd80a, 0xd928)
        for _ in range(cycles):
            # Si el traje no cambió, DAA6 conserva lo dibujado.
            if cpu.mem_read(DS+0x7713,1)[0]:
                cpu.mem_write(0x50006, blank)
            run(0xdaa6, 0xdaef)
            pixels = cpu.mem_read(0x50006, len(blank))
            yield pose, {i:c for i,c in enumerate(pixels) if c != 127}
            run(0xbc60, 0xbcac)


def compare(program):
    rows = iter(subprocess.check_output([program], text=True).splitlines())

    def check(row, pose, tick, expected):
        values = iter(map(int, row.split()))
        require((next(values), next(values)) == (pose,tick), ('acción',pose,tick))
        actual = dict(zip(values, values, strict=True))
        require(actual == expected and expected, (pose,tick,len(actual),len(expected),
                sorted(actual.items() ^ expected.items())[:8]))

    duration, ink = warning()
    check(next(rows), 0, duration, ink)
    print('LS 203.',len(ink),'píxeles visibles durante',duration,'pasos. Máscara vacía al final.')
    total = 0
    # LS 200 coloca el traje 20 de frente, a escala plena y sin máscara.
    frames = actor_frames(57, 20, 135, 120, 2, moves())
    for cycle,(row,(pose,expected)) in enumerate(zip(rows,frames,strict=True)):
        check(row, pose, 3*cycle, expected)
        total += len(expected)
    print('Traje 20. Acciones 6–14,', cycle+1, 'ciclos y', total, 'píxeles coincidentes.')


if __name__ == '__main__':
    compare(sys.argv[1])
