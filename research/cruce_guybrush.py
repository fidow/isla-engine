"""Cruce con el actor 1 en la sala 39, desde el clic hasta la última franja."""
from functools import lru_cache
from struct import pack
import subprocess
import sys
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_SP
from bloques import index_disks
from marcha import begin_order, ROOT, require
from marcha_cuevas import cases


@lru_cache(None)
def script():
    return index_disks(ROOT/"MONKEY")[39, "LS_0202"][2][7:]


def cross(vm, tx, ty, arrival, *, threshold=None):
    cpu = vm.cpu
    east = vm.read(0x3d1a) >= 320
    cpu.mem_write(0x40000, script())

    def word(addr, value):
        cpu.mem_write(vm.DS+addr, pack("<H", value))

    def read(addr):
        return int.from_bytes(cpu.mem_read(vm.DS+addr, 2), "little")

    def byte(addr):
        return cpu.mem_read(vm.DS+addr, 1)[0]

    def load(uc, *_):
        word(0x7704, 0)
        word(0x7706, 0x4000)
        uc.reg_write(UC_X86_REG_IP, 0x65a6)

    started = None
    stopped = None

    def dispatch(uc, *_):
        nonlocal started, stopped
        pc = read(0x6f5a)-1
        if pc in (0x3e, 0x71):
            # Omitir el bloqueo de la interfaz y la cancelación de la frase.
            started = tick
            word(0x6f5a, pc+7)
            uc.reg_write(UC_X86_REG_IP, 0x652a)
        if pc in (0x5d, 0x90):
            stopped = tick
            uc.reg_write(UC_X86_REG_IP, 0x64d7)

    begin_order(vm, tx, ty, arrival)
    loader = cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    handler = cpu.hook_add(UC_HOOK_CODE, dispatch, begin=0x6526, end=0x6526)
    cpu.mem_write(vm.DS+0x6052, bytes(20))
    for addr, value in ((0x6053,2),(0x60b7,2),(0x44e3,0),(0x4e00,200)):
        cpu.mem_write(vm.DS+addr, bytes([value]))
    for addr, value in ((0x60cc,202),(0x6006,0x32 if east else 0x65),(0x6008,0),
                        (0x6262,threshold if threshold is not None else (336 if east else 304)),(0x32d2,1),(0x7732,1),
                        (0x7740,13),(0x7756,6),(0x4f74,80),(0x7752,160),(0x7754,480),
                        (0x7764,0),(0x7766,0),(0x21dc,480 if east else 160),
                        (0x394a,40 if east else 0)):
        word(addr, value)
    frames = []
    for tick in range(512):
        if stopped is None:
            word(0x2ed0,24)
            for a,b in ((0x3e8,0x42f),(0x43a,0x442),(0x649c,0x64d7)):
                cpu.reg_write(UC_X86_REG_SP, 0xf000)
                vm.run(a,b,limit=100000)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(0xb81c,0xb83d,limit=50000)
        if started is not None:
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            vm.run(0x1570,0x16fe)
        x, y = vm.read(0x3d1a), vm.read(0x3d8e)
        frames.append((x, y, byte(0x4e25), byte(0x4f55), 8*read(0x394a), int(bool(byte(0x4dcf)))))
        edge = read(0x6262)
        if started is None and not byte(0x4dcf) and (x>=edge if east else x<=edge):
            break
        if stopped is not None and tick>=started+39:
            require(edge == x, (edge, x))
            break
    else:
        raise ValueError(frames[-3:])
    cpu.hook_del(loader)
    cpu.hook_del(handler)
    return frames


def compare_routes(exe, option, rows, expected_counts):
    data = "".join(" ".join(map(str, key))+"\n" for key,_ in rows)
    result = subprocess.check_output([exe, option], text=True, input=data)
    total = left = right = 0
    for (key, ref), line in zip(rows, result.splitlines(), strict=True):
        values = list(map(int, line.split()))
        require(len(values) == 6*len(ref), (key, len(values), len(ref)))
        for i, sample in enumerate(ref):
            actual = tuple(values[6*i:6*i+6])
            require(sample == actual, (key, i+1, sample, actual))
        total += len(ref)
        offset = ref[0][4]
        stripes = [s[4] for s in ref if s[4] != offset]
        if stripes:
            expected = range(312,-1,-8) if offset else range(8,321,8)
            require(stripes == list(expected), (key, stripes))
            left += int(offset == 320)
            right += int(offset == 0)
    require((len(rows),left,right)==expected_counts, (len(rows),left,right))
    print(f"OK {len(rows)} órdenes, {left} cruces a la izquierda, {right} a la derecha, {total} ciclos")


def compare(exe):
    compare_routes(exe, "--cruce-guybrush", list(cases(cross)), (116,38,18))


if __name__ == "__main__":
    compare(sys.argv[1])
