"""Contrasta las rutas de las catacumbas con createBoxMatrix de la sala 39."""
import json
import subprocess
import sys
from struct import pack, unpack

from unicorn.x86_const import UC_X86_REG_SP
from marcha import ROOT, prepare, require


def matrix(machine, active):
    cpu = machine.cpu
    count = cpu.mem_read(0x42000, 1)[0]
    require(count == 61, count)
    for i in range(count):
        cpu.mem_write(0x42000 + 1 + 20*i + 17, bytes([0 if i in active else 128]))
    return rebuild_matrix(machine)


def rebuild_matrix(machine):
    cpu = machine.cpu
    # 8E7C llama a 5AE2. Se sustituyen únicamente la reserva y liberación
    # de los tres bloques temporales del gestor de memoria.
    cpu.reg_write(UC_X86_REG_SP, 0xf000)
    machine.run(0x5ae2, 0x5af6)
    for i, segment in enumerate((0x4400, 0x4600, 0x4700)):
        cpu.mem_write(machine.DS + 0x6fa6 + 4*i, pack("<HH", 0, segment))
    machine.run(0x5b2c, 0x5f71, limit=30000000)
    size = unpack("<H", cpu.mem_read(machine.DS + 0x32d6, 2))[0]
    require(0 < size <= 2000, size)
    return bytes(cpu.mem_read(0x47006, size))


def unpack_routes(data):
    rows = data.split(b"\xff")
    require(len(rows) == 63 and not rows[0] and not rows[-1], "filas")
    for start, row in enumerate(rows[1:-1]):
        require(len(row) % 3 == 0, start)
        for low, high, via in zip(row[::3], row[1::3], row[2::3]):
            require(low <= high < 61 and via < 61, (start, low, high, via))
            for end in range(low, high+1):
                if start != end:
                    yield start, end, via


def reference():
    machine = prepare(43, 114, 0, 39, 0)
    pieces = json.loads((ROOT / "game/rooms/laberinto.json").read_bytes())
    for l, left in enumerate(pieces[:10], 1):
        for r, right in enumerate(pieces[10:], 11):
            if left["group"] != right["group"]:
                continue
            active = {0, 1, 3, *left["areas"], *right["areas"]}
            for start, end, via in unpack_routes(matrix(machine, active)):
                yield l, r, start, end, via


def compare(exe):
    expected = sorted(reference())
    result = subprocess.run([exe, "--rutas-cuevas"], text=True, capture_output=True)
    actual = sorted(tuple(map(int, row.split())) for row in result.stdout.splitlines())
    require(actual == expected, ("faltan", sorted(set(expected)-set(actual))[:5],
                                 "sobran", sorted(set(actual)-set(expected))[:5]))
    result.check_returncode()
    print(f"OK {len(actual)} rutas entre zonas distintas en {len({x[:2] for x in actual})} pares")


if __name__ == "__main__":
    compare(sys.argv[1])
