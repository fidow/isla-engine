"""Marcas del controlador de efectos y PCM de la mecha, el cañón y los postes.

Se necesitan canon_cargado de partida_completa_vga y mar_poste_1/2 de
auditoria_mar_vivo --grupos postes. Cada proceso restaura una sola toma.
"""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from auditoria_sonido_vga import study
from partida_vga import Partida
from ruta_vga_mar import _comprobar, _mochila


def vacio(g):
    _mochila(g, "u", 951)
    g.world(242, 76, after=1000)
    _comprobar(g, g.room == 19 and not g.bit(399), "disparo en vacío")


def ocupado(g):
    _mochila(g, "u", 183)
    g.step(1250)
    _comprobar(g, g.room == 98 and not g.bit(399), "viaje al mar")


def ida(g):
    _mochila(g, "u", 391)
    g.world(234, 28, after=1640)
    _comprobar(g, g.hero == (153, 51) and g.var(32) == 206, "llegada al poste 598")


def vuelta(g):
    _mochila(g, "u", 391)
    g.world(173, 51, after=1640)
    _comprobar(g, g.hero == (248, 73) and g.var(32) == 206, "llegada al poste 599")


# Las ventanas del 9 terminan antes del siguiente paso. Para 10 y 30 se
# mide el inicio, ya que el siguiente efecto puede solaparse con el final.
PRUEBAS = {
    "vacío": ("canon_cargado", vacio, [(30, 1, 1200), (29, 1, 1100)]),
    "ocupado": ("canon_cargado", ocupado, [(30, 1, 1800), (29, 1, 1050)]),
    "ida": ("mar_poste_1", ida, [(9, 6, 100), (10, 1, 900), (12, 1, 250)]),
    "vuelta": ("mar_poste_2", vuelta, [(10, 1, 1350)]),
}


def medir(carpeta, exe, clave):
    nombre, accion, efectos = PRUEBAS[clave]
    raiz = Path(__file__).resolve().parents[1]
    with Partida(out=carpeta, files=raiz / "MONKEY") as g:
        tiempos = []
        anterior = set()

        def cambio(g):
            activos = {n for n, valor in enumerate(g.read(0x5B18, 119)) if valor & 127}
            for n in activos ^ anterior:
                if n in (9, 10, 12, 29, 30):
                    tiempos.append([g.frame, g.a.samples, n if n in activos else -n])
            anterior.clear()
            anterior.update(activos)

        g.observers.append(cambio)
        datos = study(g, exe.resolve(), nombre, accion, efectos, limites=(9, 10, 12, 29, 30))
        g.observers.remove(cambio)
        resultado = {"núcleo": g.digest, "perfil": g.config, "datos": datos,
                     "marcas": tiempos, "ventanas": efectos}
        g.path("mar_efectos_" + clave + ".json").write_text(
            json.dumps(resultado, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(clave, [(k, v["markers"], v["delta_db"]) for k, v in datos.items()])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path)
    parser.add_argument("exe", type=Path, help="Sonda de auditoria_sonido que acepta --effects")
    parser.add_argument("--toma", choices=PRUEBAS)
    opt = parser.parse_args()
    if opt.toma:
        medir(opt.salida, opt.exe, opt.toma)
    else:
        for clave in PRUEBAS:
            subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, str(opt.salida),
                            str(opt.exe), "--toma", clave], check=True)
