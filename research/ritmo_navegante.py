"""Mide las seis órdenes de SC 109 con el reloj de dibujo de DOS."""
import subprocess
import sys
from struct import pack
from unicorn.x86_const import UC_X86_REG_SP
from capas_marcha import costume
from marcha import prepare, require


def sequence(facing, pose):
    vm = prepare(484, 56, facing, 39, 49)
    paint = costume(vm, 92, facing)
    cpu = vm.cpu
    cpu.mem_write(vm.DS+0x2e92, b"\x01")
    cpu.reg_write(UC_X86_REG_SP, 0xf000)
    cpu.mem_write(0x3f004, pack("<H", 4*pose+facing))
    vm.run(0xd80a, 0xd928)
    previous = None
    for cycle in range(16):
        pending = cpu.mem_read(vm.DS+0x7713, 1)[0]
        action, layers = paint()
        require(action == pose, (action, pose))
        if pending:
            require(tuple(n for n, _ in layers) == (0, 1, 2, 3), (facing, pose, cycle, layers))
            previous = tuple(cell for _, cell in layers)
        else:
            # La pantalla conserva el último dibujo cuando no hay que repintar.
            require(not layers and previous is not None, (cycle, layers))
        for sub in range(3):
            yield facing, pose, 3*cycle+sub, *previous


def check(exe=None):
    rows = [row for facing in range(4) for pose in range(12, 18)
            for row in sequence(facing, pose)]
    digest = 2166136261
    for row in rows:
        for index in row[3:]:
            digest = ((digest ^ index)*16777619) & 0xffffffff
    print(f"DOS {len(rows)} pasos, firma {digest:08x}")
    if exe:
        result = subprocess.check_output([exe, "--ritmo-navegante"], text=True)
        for expected, line in zip(rows, result.splitlines(), strict=True):
            actual = tuple(map(int, line.split()))
            require(actual == expected, (expected, actual))
        print("OK cuatro orientaciones, seis acciones, 384 ciclos, 4.608 celdas")


if __name__ == "__main__":
    check(*sys.argv[1:])
