"""Desvíos del recorrido completo con el ratón y el teclado de la copia VGA.

Las entradas son las instantáneas de partida_vga de una misma partida. Solo se
leen las instantáneas. Las rutas alternativas se guardan bajo el directorio
privado de salida y no escriben en el directorio de los discos.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
from shutil import copyfile

from partida_vga import Partida
from ruta_vga_final import Final


class Audit:
    def __init__(self, g, source, prefix):
        self.g, self.source, self.prefix = g, source, prefix
        self.f = Final(g, lambda name: None)
        self.data = {}

    def restore(self, name):
        path = self.source / (self.prefix + name + ".estado")
        copyfile(path, self.g.path("inicio.estado"))
        return self.g.restore("inicio")

    def check(self, condition, tag):
        if not condition:
            raise AssertionError((tag, self.g.status()))

    def inventory(self):
        rows = {}
        for name, ids in (
            ("melee", [497, 783]), ("boda_4", [497, 783]),
            ("atrapado", [497]), ("desafio", [497]),
            ("cerveza", [497, 907]), ("spray", [497, 907]),
            ("epilogo", [497, 907]), ("creditos", [497, 907]),
        ):
            g = self.restore(name)
            owners = [g.b(0x456a + v) & 15 for v in (497, 783, 907)]
            rows[name] = [g.frame, g.room, g.inventory, owners]
            self.check(g.inventory == ids, ("inventario", name))
            self.check(owners == [1, int(783 in ids), 1 if 907 in ids else 15],
                       ("propietarios", name))
        self.data["inventarios"] = rows

    def beer(self):
        # Var[108] también contiene el objeto al pasar el ratón por la fila.
        # Var[110] y la entrada posterior en SC 129 distinguen el clic real.
        g = self.restore("cerveza")
        g.snapshot("antes_de_usar")
        edges = []
        for x, y in ([(x, 163) for x in (168, 169, 175, 176, 190, 257, 258, 319)]
                     + [(190, y) for y in (151, 152, 159, 160, 167, 168)]):
            g.restore("antes_de_usar")
            g.key("u", after=29).click(x, y, after=52)
            pair = g.var(108), g.var(110)
            g.click(117, 91, after=115)
            shot = any(v[3] == 129 for v in g.slots())
            self.check(shot == (176 <= x <= 257 and 160 <= y <= 167), ("cerveza", x, y))
            edges.append([x, y, *pair, shot])
        self.data["bordes"] = edges
        g = self.restore("desafio")
        g.key("u", after=29).click(151, 107, after=102)
        self.check(907 not in g.inventory and g.var(108) == 907 and g.var(110) == 130,
                   "selección en el suelo")
        g.click(117, 91, after=115)
        self.check(907 in g.inventory and any(v[3] == 129 for v in g.slots()),
                   "recogida al completar Usar")
        self.data["directo"] = [g.frame, g.inventory]
        g = self.restore("desafio")
        g.click(151, 107, right=True, after=135)
        self.check(907 not in g.inventory and any(v[3] == 123 for v in g.slots()),
                   "clic secundario sin Coger")
        for verb in ("o", "c", "s", "y", "w", "p", "t", "g", "u", "l", "n", "f"):
            g.restore("antes_de_usar")
            g.key(verb, after=29).key("2", after=100)
            self.data.setdefault("verbos", {})[verb] = [g.var(107), g.var(110), g.speech]
        g.restore("antes_de_usar")
        g.key("u", after=29).key("1", after=39).click(117, 91, after=100)
        self.check(g.speech.startswith("Eso no parece funcionar."), "monedas sobre rival")

    def retries(self):
        g = self.restore("cerveza")
        origins = {59: (120, (297, 106), (230, 105)), 32: (0, (190, 134), (136, 134)),
                   83: (0, (185, 121), (140, 121)), 43: (0, (186, 133), (124, 133))}
        visits, rooms = [], set()

        def running(script):
            return any(v[3] == script for v in g.slots())

        def ready():
            return g.room in origins and g.control[1] and running(123)

        for n in range(65):
            g.wait(ready, 6200, 8)
            actor = g.actor(9)
            x, y = actor["x"], actor["y"]
            at = g.camera, g.hero, (x, y)
            expected = origins[g.room]
            if g.room == 59 and not rooms - {59}:
                expected = 120, (297, 106), (243, 104)
            self.check(at == expected and actor["room"] == g.room and actor["suit"] == 95,
                       ("reintento", n, at, expected))
            self.check(907 in g.inventory, "conservar la cerveza")
            visits.append([g.frame, g.room, *at, g.rng])
            if g.room not in rooms:
                rooms.add(g.room)
                g.snapshot("rival_" + str(g.room))
            if rooms == set(origins):
                break
            g.wait(lambda: g.room == 85, 5000, 8)
        self.check(rooms == set(origins), "destinos del mapa")
        self.data["reintentos"] = visits
        for room in sorted(rooms):
            name = "rival_" + str(room)
            g.restore(name)
            rival = g.actor(9)
            click = (117, 91) if room == 59 else (rival["x"] - g.camera, rival["y"] - 28)
            g.click(*click, right=True, after=125)
            self.check(running(123) and not running(129), ("sin selección", room))
            g.restore(name)
            self.f.objeto(907, "u")
            g.click(*click, after=115)
            self.check(running(129), ("rociar", room))
            self.data.setdefault("ataques", {})[room] = [*click, g.frame]

    def credits(self):
        rows = []
        g = self.restore("leccion")
        g.snapshot("antes_del_final")
        for wait in (0, 15, 31, 53, 81, 111, 137, 156):
            g.restore("antes_del_final").step(wait)
            g.click(90, g.var(292)+24, after=180)
            g.wait(lambda: g.room == 0, 6500, 1)
            slots = [slot for slot in g.slots() if slot[3] in (127, 159, 160)]
            frozen = any(v[3] == 159 and v[1] == 130 for v in slots)
            first, seed = g.frame, g.rng
            g.step(505)
            self.check(any(v[3] == 127 for v in g.slots()), "entrada en créditos")
            self.check((seed == g.rng) == frozen, ("espera de SC 160", wait, slots))
            rows.append([wait, first, slots, seed, g.rng])
        self.data["creditos"] = rows

    def doors(self):
        g = self.restore("iglesia_ext")
        states = []
        for secondary in (False, False, True, True, True, False):
            g.world(544, 95, right=secondary, after=720)
            states.append([g.frame, secondary, g.b(0x456a + 447) >> 4, g.room,
                           g.hero, g.actor(1)["face"]])
        self.check([row[2] for row in states[:5]] == [0, 0, 1, 0, 1], "OC 447")
        self.check(all(row[3:] == [34, (544, 101), 3] for row in states[:5]), "pies en OC 447")
        self.check(g.room == 78, "paso por OC 447")
        self.data["puerta"] = states
        g = self.restore("tras_muelle")
        self.check(g.hero == (437, 108) and g.actor(1)["face"] == 2, "OC 863")
        g.world(430, 81, after=70)
        rows = []
        for _ in range(360):
            if g.speech and g.actor(1)["moving"]:
                rows.append([g.frame, g.hero, g.var(108), g.speech])
            if g.var(32) == 14:
                break
            g.step(6)
        self.check(rows, "redirección de OC 458 durante el aviso")
        self.data["desvio"] = [rows[0], rows[-1]]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("partida", type=Path)
    parser.add_argument("--prefijo", default="")
    parser.add_argument("--salida", type=Path, default=Path("build/privado/auditoria_final"))
    parser.add_argument("--casos", nargs="+", choices=("inventory", "beer", "retries", "credits", "doors"),
                        default=("inventory", "beer", "retries", "credits", "doors"))
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    with Partida(out=args.salida) as game:
        audit = Audit(game, args.partida, args.prefijo)
        for group in args.casos:
            getattr(audit, group)()
            print(group, game.frame, "OK", flush=True)
            game.path("auditoria.json").write_text(
                json.dumps(audit.data, indent=2, ensure_ascii=False), encoding="utf-8"
            )


if __name__ == "__main__":
    main()
