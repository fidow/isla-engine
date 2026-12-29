"""LF 38 tras las tres pruebas. Contrasta al vigía antes y después de la carta."""
import argparse
import json
from pathlib import Path
import shutil
import sys

import numpy as np

from partida_web_taberna import actor, page, word
from partida_web_vigia import compare, record, voice


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "build" / "partida_web_carta"


def before_letter(g):
    import ruta_vga_otis as otis
    import ruta_vga_pueblo as pueblo

    # Tras el tesoro se puede obtener el ídolo sin haber ganado a Carla.
    # El desenlace al salir del agua es la despedida de Elaine en LF 83.
    class ExitPier(Exception):
        pass

    def stop(name):
        if name == "secuestro":
            raise ExitPier

    g.restore("fin_tesoro_mapa")
    if g.var(195) != 1 or 729 not in g.owned():
        raise AssertionError(("Se necesita el tesoro como primera prueba", g.status()))
    try:
        otis.jugar(g, stop)
    except ExitPier:
        pass
    if g.room != 83 or g.var(195) != 2 or 940 in g.owned():
        raise AssertionError(("Salida del agua tras dos pruebas", g.status()))
    g.snapshot("despedida").restore("despedida")
    g.wait(lambda: g.control[1] and not g.var(3), 15000, 7).step(145)
    g.click(5, 126, after=800)
    otis.sala(g, 33)
    g.snapshot("muelle").restore("muelle")
    g.world(8, 76, after=692)
    otis.sala(g, 38)
    g.click(313, 90, after=477)
    g.snapshot("camino").restore("camino")
    if g.room == 49:
        pueblo._diálogo(g)
        g.key(str(2 + (g.var(270) == 3) + g.bit(19)), after=126)
        g.wait(lambda: g.room == 85 and g.control == (1, 1), 3600, 7).step(40)
    otis.sala(g, 85)
    for _ in range(8):
        g.key("q", after=21)
    g.snapshot("mapa").restore("mapa")

    # Esgrima al final. El arenque ya no figura entre las seis filas y
    # la menta de Otis ha costado un doblón antes de la lección.
    pueblo._viajar(g, 70, 87, 218)
    g.step(550)
    for x, y, room in ((144, 40, 215), (256, 40, 203), (308, 72, 202),
                       (308, 72, 205), (8, 72, 217), (144, 40, 209)):
        g.click(x, y, after=815)
        otis.sala(g, room)
    g.key("s", after=29).click(184, 112, after=720)
    g.click(308, 72, after=820)
    otis.sala(g, 61)
    pueblo._salir(g)
    pueblo._viajar(g, 271, 104, 57)
    g.step(890).key("g", after=21)
    otis.objeto(g, 378)
    g.click(135, 99, after=950)
    g.wait(lambda: g.room == 85 and g.control == (1, 1), 4200, 7).step(40)
    pueblo._viajar(g, 271, 104, 43)
    g.step(550).click(135, 73, True, after=770)
    pueblo._diálogo(g)
    for option in "111111":
        pueblo._elegir(g, option, 28000)
    otis.sala(g, 60)
    pueblo._elegir(g, 2, 28000)
    pueblo._elegir(g, 4, 28000)
    otis.sala(g, 43)
    if not g.bit(19) or g.var(194) != 172:
        raise AssertionError(("Lección de esgrima", g.status()))
    g.click(95, 139, after=480)
    otis.sala(g, 85)
    pueblo._practicar(g)
    pueblo._carla(g)
    g.snapshot("sin_carta")


def click_samples(g, route, count):
    # La orden tarda un ciclo en alcanzar al actor. Capturar también los
    # refrescos en que se aparta el cursor, antes de la primera réplica.
    prior = wait = None
    samples = []
    x = g.hero[0]

    def observe(g):
        nonlocal prior, wait
        q = g.read()
        if wait and g.frame - wait[0] == 3:
            frame, ds, raw = wait
            wait = None
            if samples or actor(ds, 1)[1] != x or voice(ds):
                shown = np.asarray(g.a.rgb().convert("RGB"))[:144].copy()
                samples.append((frame, ds, raw, shown))
        if prior and word(q, 0x7746) != word(prior[1], 0x7746):
            wait = prior
        prior = g.frame, q, page(g, q)

    g.observers.append(observe)
    try:
        g.click(103, 83, True, after=16).move(315, 194)
        g.wait(lambda: len(samples) >= count, count * 9 + 90)
    finally:
        g.observers.remove(observe)
    if len(samples) != count:
        raise AssertionError((route, len(samples), count))
    return samples


def run(g, present):
    g.restore("fin_inmersion" if present else "sin_carta")
    if g.room != 85 or g.var(195) != 3 or (940 in g.owned()) != present:
        raise AssertionError(("Condiciones de la visita", g.status()))
    g.click(76, 115).wait(lambda: g.room == 38, 1800)
    entry = "carta" if present else "vacio"
    rows = record(g, entry, 42)
    if (g.actor(2)["room"] == 38) != present:
        raise AssertionError(("Visibilidad del vigía", g.status()))
    yield entry, rows
    if present:
        yield "pregunta", click_samples(g, "pregunta", 115)
        yield "respuesta", click_samples(g, "respuesta", 94)
    else:
        yield "nadie", click_samples(g, "nadie", 33)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--motor", type=Path, required=True)
    parser.add_argument("--antes", type=Path, required=True, help="Ruta con el tesoro como primera prueba")
    parser.add_argument("--despues", type=Path, required=True, help="Ruta con el ídolo al final y la carta")
    parser.add_argument("--reusar", action="store_true", help="Usar el estado sin carta ya generado")
    parser.add_argument("--sonda", type=Path, default=Path(__file__).parent)
    parser.add_argument("--datos", type=Path)
    parser.add_argument("--nucleo", type=Path)
    args = parser.parse_args()
    sys.path.insert(0, str(args.sonda.resolve()))
    from partida_vga import Partida

    kwargs = {"out": OUT}
    if args.datos:
        kwargs["files"] = args.datos
    if args.nucleo:
        kwargs["core"] = args.nucleo
    with Partida(**kwargs) as g:
        report = {"nucleo": g.digest, "perfil": g.config, "rutas": {}}
        for path, state in ((args.antes, "fin_tesoro_mapa"), (args.despues, "fin_inmersion")):
            name = state + ".estado"
            shutil.copyfile(path / name, g.path(name))
        if not args.reusar:
            before_letter(g)
        for present in (False, True):
            for route, samples in run(g, present):
                rows = compare(args.motor.resolve(), route, samples)
                for row, (_, ds, _, _) in zip(rows, samples):
                    row["control"] = [ds[0x3235], ds[0x4E06]]
                    row["mensaje"] = word(ds, 0x7736)
                report["rutas"][route] = rows
                matched = sum(not min(r["pagina"][0], r["salida"][0]) for r in rows)
                print(route, len(rows), matched, rows[0]["fotograma"], rows[-1]["fotograma"], flush=True)
    path = OUT / "carta.json"
    path.write_text(json.dumps(report, ensure_ascii=False) + "\n", encoding="utf-8")
    print(path)
    errors = [
        (route, r["fotograma"], r["estado"], r["motor"], r["pagina"], r["salida"])
        for route, rows in report["rutas"].items() for r in rows
        if r["estado"] != r["motor"][1:6] or (r["pagina"][0] and r["salida"][0])
        or r["ajuste"] or (route in ("pregunta", "respuesta", "nadie") and
                           bool(r["mensaje"]) != bool(r["motor"][8]))
    ]
    if errors:
        raise AssertionError(("Diferencias tras las pruebas", len(errors), errors[:5]))


if __name__ == "__main__":
    main()
