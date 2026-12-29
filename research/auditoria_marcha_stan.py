"""R123/R149. Ambos actores de SC 56 y el barrido de cámara en una visita real.

Las marcas pertenecen al recorrido de partida_completa_vga con --estados.
Solo se leen posiciones, direcciones y ranuras. Las entradas usan ratón y teclado.
"""
import argparse
from itertools import groupby
import json
from pathlib import Path
import subprocess

from bloques import root
from partida_vga import Partida
from ruta_vga_stan import _astillero, _decir, _menú


def panel(g):
    h, s = g.actor(1), g.actor(3)
    return g.camera, h["x"], h["y"], h["face"], s["x"], s["y"], s["face"]


def llegada(g, omitir):
    if not omitir:
        _astillero(g)
        return
    g.click(204, 142)
    g.wait(lambda: g.room == 59 and g.actor(3)["x"] == 98 and g.var(3)
           and any(t[3] == 56 and t[4] >= 0x50 for t in g.slots()), 11000, 4)
    g.step(50).key(27, after=150)
    _menú(g)


def medir(g, marca, acción):
    g.restore(marca)
    filas = []

    def observar(p):
        if p.room == 59 and p.b(0x5BE7+3) == 59:
            pose = panel(p)
            if not filas or filas[-1][1] != pose:
                filas.append((p.frame, pose))

    observar(g)
    g.observers.append(observar)
    try:
        acción()
    finally:
        g.observers.remove(observar)
    assert g.room == 59 and g.control[1] and filas, (marca, g.status())
    return filas, panel(g)


def secuencia(filas, campo, mínimo):
    # Las escrituras de X e Y pueden caer a ambos lados de la interrupción de vídeo.
    # Se mide la posición estable, sin convertir un par parcial en zancada.
    tramos = [(v, next(it)[0]) for v, it in groupby(filas, lambda r: r[1][campo])]
    return [v for i, (v, t) in enumerate(tramos)
            if i+1 == len(tramos) or tramos[i+1][1]-t >= mínimo]


def comparar(copia, motor, llegada, venta):
    final = copia[1]
    hasta = 4 if venta else 7
    assert final[:hasta] == motor[-1][1][:hasta], ("final", final, motor[-1])
    vga = copia[0]
    if llegada:
        # Se separa la entrada de la visita a los barcos. El primer saludo
        # termina con Guybrush y Stan en (61,122) y (98,122), respectivamente.
        def saludo(traza):
            inicio = next(i for i, (_, t) in enumerate(traza)
                          if t[1:3] == (61, 122) and t[4:6] == (98, 122))
            return traza[inicio:]
        vga, motor = saludo(vga), saludo(motor)
    cantidades = {}
    for clave, campo in (("cámara", 0), ("Guybrush", slice(1, 3)), ("Stan", slice(4, 6))):
        original = secuencia(vga, campo, 2)
        isla = secuencia(motor, campo, 1)
        assert original == isla, (clave, original, isla)
        cantidades[clave] = len(isla)
    return cantidades


def correr(g, programa):
    nativo = {}
    for línea in subprocess.check_output([programa], text=True).splitlines():
        variante, etapa, tick, *estado = map(int, línea.split())
        nativo.setdefault((variante, etapa), []).append((tick, tuple(estado)))
    informe = {}

    def cotejar(nombre, marca, acción, variante, etapa):
        copia = medir(g, marca, acción)
        motor = nativo[variante, etapa]
        cantidades = comparar(copia, motor, etapa == 0, nombre == "venta")
        informe[nombre] = dict(marca=marca, vga=copia[0], isla=motor, cantidades=cantidades,
                               final=copia[1])
        print(nombre, cantidades, copia[1], flush=True)

    def venta():
        g.key("4", after=370)
        g.wait(lambda: g.control[1] and not any(s[3] == 56 for s in g.slots()),
               27000, 7).step(120)
        assert g.bit(51) and 411 not in g.owned(), g.status()

    cotejar("presentación", "fin_tripulacion", lambda: llegada(g, False), 0, 0)
    for i, nombre in enumerate(["lujo", "vikingo", "Sea Monkey"]):
        cotejar(nombre, "stan_primera_visita", lambda: _decir(g, i+1), i, 1)
    cotejar("reanudación", "stan_dos_tarjetas", lambda: llegada(g, False), 3, 0)
    cotejar("saltar presentación", "fin_tripulacion", lambda: llegada(g, True), 4, 0)
    cotejar("saltar reanudación", "stan_dos_tarjetas", lambda: llegada(g, True), 5, 0)
    cotejar("venta", "stan_oferta_final", venta, 3, 1)
    return informe


def perfiles(carpeta):
    marcas = {
        "credito_tienda": (30, 80, 126, 1, 0),
        "stan_primera_visita": (59, 370, 104, 1, 296),
        "stan_negociar": (59, 428, 42, 3, 296),
        "stan_oferta_final": (59, 428, 42, 3, 264),
        "stan_vendido": (59, 386, 56, 2, 264),
    }
    partidas = sorted(p.parent for p in carpeta.glob("*/creditos.ds"))
    assert partidas, carpeta
    for carpeta in partidas:
        for marca, esperado in marcas.items():
            dato = json.loads((carpeta / (marca + ".json")).read_bytes())
            actor = dato["hero"]
            actual = dato["room"], actor["x"], actor["y"], actor["face"], dato["camera"]
            assert actual == esperado, (carpeta, marca, actual, esperado)
    print(len(partidas), "partidas por", len(marcas), "marcas de tienda y astillero")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binario", type=Path, nargs="?")
    parser.add_argument("--partidas", type=Path, help="Carpeta con perfiles hasta los créditos")
    parser.add_argument("--salida", type=Path, default=root / "build" / "partidas")
    args = parser.parse_args()
    if args.partidas:
        perfiles(args.partidas)
        if not args.binario:
            return
    if not args.binario:
        parser.error("Se necesita un binario o --partidas")
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        informe = correr(g, args.binario.resolve())
    (args.salida / "marcha_stan.json").write_text(
        json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8"
    )


if __name__ == "__main__":
    main()
