"""Partida de referencia con entradas físicas, traza de transiciones y estados de control."""

import argparse
import hashlib
import json
from pathlib import Path
import struct

from partida_vga import CORE, DIGEST, OUT, ROOT, Partida
import guardado_vga
import ruta_vga_inicio
import ruta_vga_pueblo
import ruta_vga_tesoro
import ruta_vga_otis
import ruta_vga_tripulacion
import ruta_vga_stan
import ruta_vga_mar


class Corte(Exception):
    """Una marca intermedia solicitada no es una partida completa."""


def jugar(g, marca, ruta, orden):
    herman = ruta == "herman"
    ruta_vga_inicio.jugar(g, marca)
    ruta_vga_pueblo.compras(g, callejón=herman)
    marca("compras")
    if not herman:
        ruta_vga_tesoro.jugar(g, marca)
    ruta_vga_pueblo.esgrima(g)
    marca("fin_esgrima")
    if herman:
        ruta_vga_tesoro.jugar(g, marca)
    ruta_vga_otis.jugar(g, marca)
    ruta_vga_tripulacion.jugar(g, marca, orden)
    ruta_vga_stan.jugar(g, marca)
    ruta_vga_mar.jugar(g, marca)
    import ruta_vga_isla

    ruta_vga_isla.jugar(g, marca, alterna=herman)
    import ruta_vga_final

    ruta_vga_final.jugar(g, marca, alterna=herman)


class Log:
    def __init__(self, stream):
        self.stream = stream
        self.last = {}
        self.visits = []
        self.counts = {}

    def record(self, g, kind, value):
        if self.last.get(kind) == value:
            return False
        self.last[kind] = value
        self.counts[kind] = 1 + self.counts.get(kind, 0)
        self.stream.write(
            json.dumps([g.frame, g.a.samples, kind, value], ensure_ascii=False, separators=(",", ":"))
            + "\n"
        )
        return True

    def __call__(self, g):
        if not g.ds:
            return
        room = g.room
        if self.record(g, "sala", room):
            self.visits.append([g.frame, g.a.samples, room])
        self.record(g, "lf", g.lf)
        self.record(g, "camara", g.camera)
        self.record(g, "control", g.control)
        self.record(g, "pies", g.hero)
        self.record(g, "azar", g.rng)
        self.record(g, "mochila", g.inventory)
        self.record(g, "orden", struct.unpack("<4H", g.read(0x7730 + 2 * 107, 8)))
        self.record(g, "texto", g.speech)


def control_f5(g):
    # La captura del estado de ejecución se hace antes de entrar al menú.
    # Comprobar de nuevo el cursor en el instante de la lectura de F5.
    for _ in range(120):
        estado = dict(g.status(), owned=g.owned(), money=g.var(194))
        if estado["control"] == (1, 1) and not estado["hero"]["moving"]:
            return estado
        g.step(3)
    raise TimeoutError(estado)


def recarga(g, index, name):
    before = control_f5(g)
    save = guardado_vga.grabar(g, index)
    # Cambiar de posición antes de cargar permite detectar una carga sin efecto.
    x, y = {85: (107, 85), 25: (48, 135), 70: (120, 117)}[before["room"]]
    g.click(x, y, after=172)
    different = g.status()
    if (different["room"], different["hero"]["x"], different["hero"]["y"]) == (
        before["room"],
        before["hero"]["x"],
        before["hero"]["y"],
    ):
        raise AssertionError(("Control negativo de movimiento", name, different))
    guardado_vga.cargar(g, index)
    after = control_f5(g)
    result = dict(
        marca=name,
        ranura=index,
        antes=before,
        desplazado=different,
        despues=after,
        bytes=save.stat().st_size,
        sha256=hashlib.sha256(save.read_bytes()).hexdigest(),
    )
    delta = {k: [v, after[k]] for k, v in before.items() if v != after[k]}
    result["cambios"] = delta
    for field in ("room", "lf", "camera", "hero", "inventory", "control", "owned", "money"):
        if field in delta:
            raise AssertionError((name, field, result))
    return result


def ejecutar(opt):
    if sorted(opt.orden) != list("CMO"):
        raise ValueError(opt.orden)
    suffix = "recargas" if opt.recargas else "continua"
    folder = opt.salida or OUT / f"{opt.ruta}-{opt.orden}-{suffix}"
    marcas = []
    nombres = set()
    loads = []
    finished = False
    with (
        Partida(opt.core, opt.discos, folder, opt.sha256) as g,
        g.path("eventos.jsonl").open("w", encoding="utf8", newline="\n") as output,
    ):
        log = Log(output)
        g.observers.append(log)

        def marca(name):
            if name in nombres or not name.isidentifier():
                raise ValueError(name)
            if name in ("fin_tripulacion", "isla_cabeza", "acantilado"):
                # El reloj de la transición puede haberse detenido con el cursor
                # todavía oculto. F5 captura el estado jugable del siguiente ciclo.
                g.wait(lambda: g.control == (1, 1) and not g.actor(1)["moving"], 1800, 3)
            item = g.status()
            item.update(
                name=name,
                rgb=hashlib.sha256(g.a.rgb().tobytes()).hexdigest(),
                money=g.var(194),
                owned=g.owned(),
                bits=[i for i in range(768) if g.bit(i)],
                actors=[g.actor(i) for i in range(1, 13)],
            )
            if opt.estados:
                g.dump(name).snapshot(name)
            else:
                g.capture(name)
            nombres.add(name)
            marcas.append(item)
            log.record(g, "marca", name)
            output.flush()
            print(name, g.frame, g.room, g.hero, g.camera, g.inventory, flush=True)
            if name == opt.hasta:
                raise Corte()
            if opt.recargas and name in ("fin_tripulacion", "isla_cabeza", "acantilado"):
                loads.append(recarga(g, len(loads) + 3, name))
                marca(name + "_restaurada")

        try:
            jugar(g, marca, opt.ruta, opt.orden)
            if opt.hasta:
                raise ValueError(f"No se encontró la marca {opt.hasta}")
            if opt.recargas and len(loads) != 3:
                raise AssertionError(("Recargas", len(loads)))
            if "creditos" not in nombres:
                raise AssertionError("No se han verificado los créditos")
            finished = True
        except Corte:
            pass
        except Exception:
            if g.ds and g.a.screen and g.a.form == 1:
                g.dump("error").snapshot("error")
            raise
        finally:
            datos = dict(
                perfil=g.config,
                discos=g.disks,
                core=g.digest,
                fps=g.a.av.fps,
                hz=g.a.av.sample_rate,
                ruta=opt.ruta,
                orden=opt.orden,
                recargas=opt.recargas,
                completa=finished,
                guardados=loads,
                marcas=marcas,
                entradas=g.events,
                salas=log.visits,
                frecuencias=log.counts,
            )
            g.path("original.json").write_text(
                json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf8"
            )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, default=CORE)
    parser.add_argument("--sha256", default=DIGEST)
    parser.add_argument("--discos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--salida", type=Path)
    parser.add_argument("--estados", action="store_true")
    parser.add_argument("--hasta")
    parser.add_argument("--ruta", choices=("herman", "tripulacion"), required=True)
    parser.add_argument("--orden", required=True)
    parser.add_argument("--recargas", action="store_true")
    ejecutar(parser.parse_args())


if __name__ == "__main__":
    main()
