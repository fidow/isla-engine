"""R135. Ejecución concurrente de SC 159, SC 160 y LS 200–202 en LF 89.

Con una carpeta de partida completa también se leen el reloj, las posiciones
y los dos registros de azar del intérprete en cada ciclo del primer retrato.
"""
from argparse import ArgumentParser
from pathlib import Path
from shutil import copyfile
from struct import pack
import json
import subprocess

from tiempos_final import Clock, DS, require


class SkyClock(Clock):
    def __init__(self, seed, visible):
        super().__init__()
        self.visible = visible
        for address, value in zip((0x544C, 0x5564), seed):
            self.cpu.mem_write(DS + address, pack("<I", value))
        self.add(78, 159)
        self.add(78, 160, 0 if visible else 3)
        if visible:
            # EN 89 inicia LS 202 antes de SC 135. Este último reutiliza la
            # ranura 3 del SC 160 anterior. El turno posterior empieza por 3.
            self.add(89, 135, 5, 0x12)
            self.byte(0x6055, 130)
            self.add(89, 202, 4)
            self.add(89, 200)
            self.add(89, 201)
        else:
            self.write(0x6240 + 34 * 3, 1)
        self.byte(0x4F78, 89)
        self.byte(0x6053, 130)
        self.byte(0x6054, 130)
        self.ink = -1
        self.left = self.green = False
        self.at = None

    def on_instruction(self, n, pc, base):
        # Se conservan las ramas, los sorteos y los tiempos. Las operaciones
        # de píxeles, movimiento del actor 12 y emisión de sonido se registran.
        if n == 135 and pc == 0x12:
            self.byte(0x6055, 0)
        if n == 159:
            if pc in (0x29, 0x2F):
                self.left = pc == 0x2F
                self.jump(0x32)
            if pc in (0x3B, 0x47):
                self.green = pc == 0x47
                self.jump(0x50)
            if pc == 0x5D:
                x, y, pose, sound = (self.word(base + 2 * j) for j in range(1, 5))
                self.at = (x, y, pose, int(self.left), int(self.green), sound)
                self.jump(0x76 if self.visible else 0x8A)
            if pc == 0x81:
                self.jump(0x95)
            if pc in (0x81, 0x95):
                self.at = None
        elif n == 200:
            if pc == 0x18:
                self.ink = self.word(base)
                self.jump(0x2A)
            if pc == 0x2B:
                self.ink = self.word(base + 2)
                self.jump(0x3D)
            if pc == 0x47:
                self.ink = 15
                self.jump(0x59)
        elif n == 201 and pc == 0:
            self.ink = -1
            self.jump(0x12)

    def sample(self, delta):
        if self.time:
            self.write(0x2ED0, 4 * delta)
            self.run(0x3E8, 0x423)
        self.run(0x649C, 0x64D7)
        self.time += 1
        if self.time == 1 and self.visible:
            self.byte(0x6057, 130)  # Se mantiene el retrato sin pasar a la isla.
        registers = [int.from_bytes(self.cpu.mem_read(DS+a, 4), "little") for a in (0x544C, 0x5564)]
        return (*registers, self.ink, *(self.at or (0, 0, 0, 0, 0, 0)))


def compare(exe, seed, visible, deltas, live=None):
    original = SkyClock(seed, visible)
    expected = [original.sample(delta) for delta in deltas]
    commands = f"{int(visible)} {len(deltas)} {seed[0]} {seed[1]}\n"
    commands += " ".join(map(str, deltas)) + "\n"
    lines = subprocess.check_output([exe], input=commands, text=True).splitlines()
    current = [tuple(map(int, row.split())) for row in lines]
    for cycle, (row, actual) in enumerate(zip(expected, current, strict=True)):
        require(row == actual, ("motor", seed, visible, cycle, row, actual))
        if live:
            frame, registers, figure = live[cycle]
            require(tuple(registers) == row[:2] and tuple(figure) == row[3:7],
                    ("partida", frame, registers, figure, row))
    bursts = sum(bool(row[5]) and (not i or not expected[i-1][5]) for i, row in enumerate(expected))
    print("Retrato" if visible else "Fuera de plano", seed, len(deltas), "ciclos y", bursts, "figuras")


def capture(exe, source, output, prefix):
    from partida_vga import Partida

    output.mkdir(parents=True, exist_ok=True)
    copyfile(source / (prefix + "spray.estado"), output / "antes.estado")
    with Partida(out=output) as game:
        game.restore("antes")
        game.wait(lambda: game.room == 89, 15000, 2)
        seed = game.rng
        events = {}
        # 0406 añade a Var[11] la diferencia antes de limitarla a 15.
        # Un cuadro de margen al final de cada intervalo deja ejecutar las
        # ranuras y evita observar la actualización del contador siguiente.
        for _ in range(6000):
            timer = game.var(11)
            actor = game.actor(12)
            figure = (0, 0, 0, 0)
            if actor["room"] == 89 and actor["suit"] == 113:
                figure = (actor["x"], actor["y"], actor["pose"], int(not actor["face"]))
            events.setdefault(timer, []).append((game.frame, game.rng, figure))
            if len(events) > 300:
                break
            game.step()
    require(len(events) == 301, "300 ciclos completos en LF 89")
    timers = list(events)[:-1]
    deltas = [6] + [min(15, (b-a) & 65535) for a, b in zip(timers, timers[1:])]
    rows = [events[timer][-2 if len(events[timer]) > 1 else -1]
            for timer in timers]
    (output / "retrato.json").write_text(json.dumps({
        "entrada": seed, "reloj": timers, "pasos": deltas, "muestras": rows
    }), encoding="utf-8")
    compare(exe, seed, True, deltas, rows)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("motor")
    parser.add_argument("--partida", type=Path)
    parser.add_argument("--prefijo", default="")
    parser.add_argument("--salida", type=Path, default=Path("build/privado/auditoria_fuegos"))
    args = parser.parse_args()
    for visible in (True, False):
        for seed in ((1016499826, 976315708), (0xA943DE35, 0x37A9ED27), (7, 32), (14325, 49632)):
            compare(args.motor, seed, visible, [6] * 600)
    if args.partida:
        capture(args.motor, args.partida, args.salida, args.prefijo)


if __name__ == "__main__":
    main()
