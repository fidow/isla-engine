"""Compara la sonda de C++ con las cuatro series de sonda_cuevas.py."""
from pathlib import Path
import json
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_SI, UC_X86_REG_SP
from pasos import Original, require
from sonda_cuevas import cases


def initialization():
    vm = Original()
    cpu = vm.cpu
    cpu.reg_write(UC_X86_REG_SI, 9)
    cpu.reg_write(UC_X86_REG_SP, 0xf000)
    vm.run(0x8d8, 0x8e4)
    require(cpu.mem_read(vm.DS + 0x4e24 + 9, 1)[0] == 2, "orientación inicial")
    for facing in range(4):
        cpu.mem_write(vm.DS + 0x4e24 + 9, bytes([facing]))
        vm.run(0x98b0, 0x98bc)
        require(cpu.mem_read(vm.DS + 0x4e24 + 9, 1)[0] == facing, "reinicio de actor")


def compare(exe, files):
    initialization()
    if files:
        require(len(files) == 4, "se necesitan las cuatro orientaciones")
        rows = [r for f in files for r in json.loads(Path(f).read_bytes())]
    else:
        rows = [row for i in range(4) for row in cases(i)]
    keys = [(*r["pair"], r["entry"], r["candidate"], r["initial"]) for r in rows]
    require(len(keys) == len(set(keys)) == 912, "órdenes distintas")
    data = "".join(" ".join(map(str, key)) + "\n" for key in keys)
    lines = subprocess.check_output([exe, "--sonda-cuevas"], input=data, text=True).splitlines()
    total = 0
    for key, row, line in zip(keys, rows, lines, strict=True):
        values = list(map(int, line.split()))
        frames = [values[i:i+5] for i in range(0, len(values), 5)]
        require(frames == [list(f) for f in row["frames"]], (key, frames, row["frames"]))
        total += len(frames)
    print(f"OK {len(rows)} órdenes, {total} ciclos de posición, orientación, zona y estado")


if __name__ == "__main__":
    compare(sys.argv[1], sys.argv[2:])
