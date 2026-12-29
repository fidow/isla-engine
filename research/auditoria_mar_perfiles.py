"""SC 105 con la misma partida F5 y varias cargas de CPU del núcleo.

La copia temporal de discos y guardado se elimina al cerrar la prueba.
Las cifras son observaciones del reloj, no tiempos de pared del anfitrión.
"""
import argparse
from collections import Counter
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from auditoria_mar_vivo import _reloj_vapor
from guardado_vga import cargar, grabar
from partida_vga import Partida
from ruta_vga_mar import _comprobar, _mochila

ROOT = Path(__file__).resolve().parents[1]
PERFILES = {"1.0": 4, "1.2": 4, "1.3": 22, "1.4": 14, "1.5": 6}


def medir(salida, discos, escala):
    config = {"cycles": "2750", "cycles_scale": escala}
    filas = []
    with Partida(out=salida, files=discos, config=config) as g:
        g.start(fast=True).step(400)
        _comprobar(g, g.room == 33 and g.control[1], ("arranque", config))
        cargar(g, 2)
        _comprobar(g, g.room == 14 and g.var(259) == 7 and not g.bit(434), "siete ingredientes")
        g.snapshot("octavo")
        for espera in range(0, 3 * PERFILES[escala], 3):
            g.restore("octavo")
            _mochila(g, "u", 904)
            g.step(espera)
            g.world(196, 94, after=3)
            fila = _reloj_vapor(g)
            libre = fila["consulta"][1]
            _comprobar(g, (fila["música"][1], fila["mareo"][1]) == (libre+6, libre+27),
                       ("demoras", escala, espera, fila))
            filas.append(dict(escala=escala, espera=espera, **fila))
    destino = salida.parent / ("perfil_" + escala + ".json")
    destino.write_text(json.dumps(filas, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def ejecutar(carpeta, exe):
    nativo = list(map(int, subprocess.check_output([exe.resolve(), "--vapor"], text=True).split()))
    resultados = []
    with tempfile.TemporaryDirectory(dir=carpeta, prefix="vapor-") as temporal:
        base = Path(temporal)
        discos = base / "datos"
        discos.mkdir()
        with Partida(out=carpeta, files=ROOT / "MONKEY") as g:
            g.restore("antes_canela")
            fichero = grabar(g, 3)
            for origen in g.a.content.iterdir():
                if origen.suffix.upper() in (".LFL", ".LEC", ".EXE"):
                    shutil.copyfile(origen, discos / origen.name)
            # El cargador de pruebas copia las dos primeras ranuras.
            shutil.copyfile(fichero, discos / "SAVEGAME._B_")
        for escala in PERFILES:
            subprocess.run([sys.executable, "-B", "-X", "utf8", __file__, str(base / escala),
                            "--perfil", escala, "--datos", str(discos)], check=True)
            filas = json.loads((base / ("perfil_" + escala + ".json")).read_text("utf-8"))
            print("Escala", escala, "· consultas", dict(Counter(f["consulta"][1] for f in filas)))
            resultados.extend(filas)
    # Cuando el dibujo se ajusta al presupuesto nominal de seis unidades
    # por pasada, las dos primeras marcas se pueden comparar sin normalizar.
    estables = [f for f in resultados if set(f["incrementos"]) == {6}]
    if not estables or not all(nativo[:2] == [f["música"][1]*3, f["mareo"][1]*3]
                               for f in estables):
        raise AssertionError(("perfil estable", nativo, len(estables)))
    reporte = {"motor": nativo, "estables": len(estables), "perfiles": resultados}
    (carpeta / "perfiles_vapor.json").write_text(
        json.dumps(reporte, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(len(resultados), "medidas con F5 ·", len(estables), "a cadencia constante · motor", nativo)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--exe", type=Path)
    parser.add_argument("--perfil", choices=PERFILES, help=argparse.SUPPRESS)
    parser.add_argument("--datos", type=Path, help=argparse.SUPPRESS)
    opt = parser.parse_args()
    if opt.perfil:
        medir(opt.salida.resolve(), opt.datos, opt.perfil)
    elif opt.exe:
        ejecutar(opt.salida.resolve(), opt.exe)
    else:
        parser.error("--exe es obligatorio para la comparación")
