"""Coteja por capa el traje de la adivina y su esfera con el dibujante VGA."""
from collections import Counter
from pathlib import Path
from struct import pack
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_SP
from capas_marcha import costume
from marcha import prepare, require


class Traje:
    def __init__(self, number):
        self.original = prepare(327, 105, 2, 29, 0)
        self.draw = costume(self.original, number, 2)
        self.page = None

    def cuadro(self, commands):
        original = self.original
        cpu = original.cpu
        for n in commands:
            cpu.mem_write(original.DS+0x2e92, b'\x01')
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            cpu.mem_write(0x3f004, pack('<H', 4*n+2))
            original.run(0xd80a, 0xd928)
        redraw = cpu.mem_read(original.DS+0x7713, 1)[0]
        _, pares = self.draw()
        if redraw:
            self.page = [-1]*16
            for capa, celda in pares:
                self.page[capa] = celda
        return self.page


def comparar(sonda):
    actores = {n: Traje(n) for n in (15, 30, 76)}
    estados = Counter()
    celdas = Counter()
    ordenes = set()
    for line in subprocess.check_output([sonda]).splitlines():
        tick, number, *data = map(int, line.split())
        fin = data.index(-1)
        actos = data[:fin]
        propio = data[fin+1:]
        original = actores[number].cuadro(actos)
        require(propio == original, (tick, number, actos, original, propio))
        estados[number] += 1
        celdas[number] += sum(n >= 0 for n in original)
        if number == 15:
            ordenes.update(actos)
    require(ordenes == {4, 5, 6, 7, 8, 9, 10, 11}, ('órdenes del traje', ordenes))
    for n in actores:
        print('Traje', n, estados[n], 'ciclos y', celdas[n], 'celdas')


if __name__ == '__main__':
    comparar(Path(sys.argv[1]).resolve())
