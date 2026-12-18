"""Contrasta las capas del traje 92 durante la marcha y al volver al reposo."""
import subprocess
import sys
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_SP
from capas_marcha import costume
from marcha import order, prepare, require


def sequence(first, last, duration, redirect):
    vm = prepare(484, 56, first, 39, 49)
    paint = costume(vm, 92, first)
    cpu = vm.cpu
    stop = 2+duration+2*redirect
    for cycle in range(stop+5):
        face = first if cycle < 2+2*redirect else last
        action = 0
        if cycle == 0:
            action = 12
        elif cycle == 2 or (redirect and cycle == 4):
            action = 2
        elif cycle == stop:
            action = 3
        if action:
            cpu.mem_write(vm.DS+0x2e92, b"\x01")
            # DA48 reorienta las capas y escribe el nuevo rumbo en 4E25.
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            cpu.mem_write(0x3f004, pack("<H", 4*action+face))
            vm.run(0xd80a, 0xd928)
            require(cpu.mem_read(vm.DS+0x4e25, 1)[0] == face, (cycle, face))
        layers = dict(paint()[1])
        require(set(layers) == ({0} if 2 <= cycle < stop else {0, 1, 2, 3}), layers)
        yield tuple(layers.get(i, -1) for i in range(4))


def walks():
    # BD0C ordena el recorrido y B81C decide las poses intermedias.
    # Permitir varias órdenes de animación antes de un mismo dibujo.
    total = 0
    for first in range(4):
        for x in (480, 496, 510, 520):
            vm = prepare(484, 56, first, 39, 49)
            cpu = vm.cpu
            turned = False

            def turn(uc, address, size, data):
                nonlocal turned
                turned = True

            cpu.hook_add(UC_HOOK_CODE, turn, begin=0xda48, end=0xda48)
            paint = costume(vm, 92, first)
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            cpu.mem_write(0x3f004, pack("<H", 48+first))
            vm.run(0xd80a, 0xd928)
            paint()
            age = 1

            def sample():
                nonlocal age, turned
                if turned:
                    age = 0
                turned = False
                frame = paint()
                age += 1
                return frame

            for dest in (x, 484):
                route = order(vm, dest, 56, sample)
                for *_, moving, (pose, cells) in route:
                    expected = (0,) if moving else (0, 1, 2, 3)
                    require(tuple(i for i, _ in cells) == expected, (first, dest, moving, pose, cells))
                _, _, face, _, _, (_, cells) = route[-1]
                track = (3,49,11,50,51,52,7,53) if face < 2 else (7,53,3,49,11,50,51,52)
                require(dict(cells)[3] == track[(age-1)%8], (first, dest, age, cells, face))
                total += len(route)
    print(f"DOS 32 marchas, {total} ciclos de movimiento y llegada")


def check(exe=None):
    walks()
    rows = []
    digest = 2166136261
    cycles = 0
    for first in range(4):
        for last in range(4):
            for redirect in range(1+(first != last)):
                for duration in (1, 2, 4, 7, 9):
                    scenario = first, last, duration, redirect
                    frames = list(sequence(*scenario))
                    cycles += len(frames)
                    for cycle, frame in enumerate(frames):
                        for sub in range(3):
                            rows.append((*scenario, cycle*3+sub, *frame))
                            for cell in frame:
                                digest = ((digest ^ cell)*16777619) & 0xffffffff
    print(f"DOS {cycles} ciclos, {len(rows)} pasos, firma {digest:08x}")
    if exe:
        result = subprocess.check_output([exe, "--marcha-navegante"], text=True)
        for expected, line in zip(rows, result.splitlines(), strict=True):
            actual = tuple(map(int, line.split()))
            require(actual == expected, (expected, actual))
        print("OK 140 secuencias de marcha, giro y reposo")


if __name__ == "__main__":
    check(*sys.argv[1:])
