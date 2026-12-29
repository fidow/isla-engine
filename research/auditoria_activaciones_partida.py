"""R37, R39 y R159. Contar activaciones reales por cuadro o en marcas guardadas.

Con --partidas lee los original.json y .ds de recorridos completos.
Sin esa opción juega desde el arranque y muestrea al final de cada cuadro
desde la localización del segmento de datos hasta la marca de los créditos.
No modifica memoria del programa. No detecta guiones más breves que un cuadro.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
from struct import unpack_from

from bloques import require, root
from partida_vga import Partida


class Activaciones:
    def __init__(self):
        self.muestras = 0
        self.salas = Counter()
        self.selectores = Counter()
        self.ordenables = Counter()
        self.locales = Counter()
        self.alertas = []
        self.versiones = Counter()

    def medir(self, origen, cuadro, d):
        sala = unpack_from("<H", d, 0x7738)[0]
        if sala > 255:
            return
        self.muestras += 1
        self.salas[sala] += 1
        controlador = unpack_from("<H", d, 0x7770)[0]
        selector = unpack_from("<H", d, 0x7818)[0]
        self.selectores[selector] += 1
        for i in range(20):
            if d[0x6052+i] == 0 or d[0x60b6+i] != 2:
                continue
            guion = unpack_from("<H", d, 0x60ca+2*i)[0]
            if guion >= 200 and sala == 59:
                self.locales[guion] += 1
            if guion in (10, 13) or sala == 59 and guion == 202:
                if len(self.alertas) < 50:
                    self.alertas.append([origen, cuadro, sala, guion, i, d[0x6052+i]])
        if sala and d[0x3235] == d[0x4e06] == 1:
            for actor in range(2, 13):
                if d[0x5be7+actor] == sala and d[0x228a+3*actor] & 16:
                    self.ordenables[selector, actor, sala, controlador] += 1

    def informe(self):
        return dict(muestras=self.muestras, astillero=self.salas[59], salas=self.salas,
                    selectores=self.selectores, locales59=self.locales, alertas=self.alertas,
                    perfiles=self.versiones,
                    clase133=[[*datos, n] for datos, n in sorted(self.ordenables.items())])


def marcas(padre, resultado):
    for ruta in sorted(padre.glob("*/original.json")):
        metadatos = json.loads(ruta.read_bytes())
        if not metadatos.get("completa"):
            continue
        clave = f"{metadatos['ruta']}-{metadatos['orden']}-" + (
            "recargas" if metadatos['recargas'] else "continua")
        if not (ruta.parent / "creditos.ds").exists():
            continue
        for marca in metadatos["marcas"]:
            d = (ruta.parent / (marca["name"] + ".ds")).read_bytes()
            require(len(d) == 65536 and unpack_from("<H", d, 0x7738)[0] == marca["room"],
                    (ruta, marca["name"]))
            resultado.medir(clave, marca["frame"], d)
        resultado.versiones[clave] += 1
    require(resultado.versiones, "Sin partidas completas guardadas mediante --estados")


def continua(opciones, resultado):
    from partida_completa_vga import jugar
    with Partida(files=root / "MONKEY", out=opciones.salida) as g:
        última = ""

        def observar(p):
            if p.ds:
                # Lectura única por cuadro. Solo se necesita la parte baja del segmento.
                resultado.medir(última, p.frame, p.read(0, 0x781a))

        def marca(nombre):
            nonlocal última
            if nombre in ("fin_tripulacion", "isla_cabeza", "acantilado"):
                g.wait(lambda: g.control == (1, 1) and not g.actor(1)["moving"], 1800, 3)
            última = nombre
            if nombre == "isla_claro":
                g.snapshot("isla_claro")
            print(nombre, g.frame, g.room, flush=True)

        g.observers.append(observar)
        try:
            jugar(g, marca, opciones.ruta, opciones.orden)
        except Exception:
            g.path("parcial.json").write_text(json.dumps(dict(
                última=última, cuadro=g.frame, medidas=resultado.informe()), indent=2), encoding="utf-8")
            raise
        require(última == "creditos", ("última marca", última))
        resultado.versiones[f"{opciones.ruta}-{opciones.orden}-continua"] += 1


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--partidas", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/activaciones")
    parser.add_argument("--ruta", default="herman", choices=["herman", "tripulacion"])
    parser.add_argument("--orden", default="OCM")
    opciones = parser.parse_args()
    opciones.salida.mkdir(exist_ok=True, parents=True)
    resultado = Activaciones()
    if opciones.partidas:
        archivo = "marcas.json"
        marcas(opciones.partidas, resultado)
    else:
        archivo = f"continua_{opciones.ruta}_{opciones.orden}.json"
        continua(opciones, resultado)
    informe = resultado.informe()
    (opciones.salida / archivo).write_text(json.dumps(informe, indent=2), encoding="utf-8")
    print(informe)
    require(not resultado.alertas, ("activaciones nuevas", resultado.alertas))


if __name__ == "__main__":
    main()
