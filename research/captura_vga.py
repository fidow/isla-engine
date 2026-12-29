"""Captura temporal y mediciones del original, sin alterar sus discos."""

import argparse
import hashlib
import json
from pathlib import Path

from partida_vga import CORE, DIGEST, OUT, ROOT, Partida
from ruta_vga_inicio import jugar


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, default=CORE)
    parser.add_argument("--sha256", default=DIGEST)
    parser.add_argument("--discos", type=Path, default=ROOT / "MONKEY")
    parser.add_argument("--salida", type=Path, default=OUT / "inicio")
    parser.add_argument(
        "--rapido", action="store_true", help="Cuatro pulsaciones Escape durante la presentación"
    )
    parser.add_argument(
        "--estados",
        action="store_true",
        help="Además de PNG y JSON, guardar memoria y puntos de control locales",
    )
    parser.add_argument("--hasta", help="Interrumpir después de la marca indicada")
    opt = parser.parse_args()
    marcas = []

    class Fin(Exception):
        pass

    with Partida(opt.core, opt.discos, opt.salida, opt.sha256) as g:

        def marca(nombre):
            dato = g.status()
            dato["name"] = nombre
            dato["rgb"] = hashlib.sha256(g.a.rgb().tobytes()).hexdigest()
            if opt.estados:
                g.dump(nombre).snapshot(nombre)
            else:
                g.capture(nombre)
            marcas.append(dato)
            print(nombre, dato["frame"], dato["room"], g.hero, g.camera, g.inventory, flush=True)
            if nombre == opt.hasta:
                raise Fin()

        try:
            jugar(g, marca, opt.rapido)
            if opt.hasta:
                raise ValueError(f"No se encontró la marca {opt.hasta}")
        except Fin:
            pass
        except Exception:
            if g.a.screen and g.a.form == 1:
                g.capture("error")
            raise
        finally:
            datos = {
                "perfil": g.config,
                "discos": g.disks,
                "core": g.digest,
                "fps": g.a.av.fps,
                "hz": g.a.av.sample_rate,
                "rapido": opt.rapido,
                "marcas": marcas,
                "entradas": g.events,
            }
            g.path("original.json").write_text(
                json.dumps(datos, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
            )


if __name__ == "__main__":
    main()
