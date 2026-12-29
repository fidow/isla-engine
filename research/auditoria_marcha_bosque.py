"""R141. Contrastar las zancadas visibles del tendero sobre seis claros de LF 58.

Usar ventas_espada.estado de auditoria_comercio_ventas y compilar
auditoria_marcha_bosque.cpp. Se conserva el mapa de posiciones de la partida
elegida por auditoria_seguimiento. El ratón se aparta de la salida derecha.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
import subprocess

from auditoria_avisos import DAC
from auditoria_seguimiento import seguir, signo
from bloques import require, root
from partida_vga import Partida


VISIBLES = {218: 9, 215: 3, 203: 6, 202: 8, 205: 7, 217: 4}


def posiciones(programa):
    salas = {s: {} for s in VISIBLES}
    for línea in subprocess.check_output([programa], text=True).splitlines():
        datos = línea.split()
        s, paso, x, y, cara, fase, izq, sup, der, inf = map(int, datos[:10])
        if paso % 3 or der < izq:
            continue
        muestra = bytes.fromhex(datos[10])
        require(len(muestra) == 3*(der-izq+1)*(inf-sup+1), ("tamaño", datos[:10]))
        require(fase == paso//3-1, ("postura", datos[:10]))
        salas[s][(x, y, cara)] = ((izq, sup, der+1, inf+1), muestra)
    return salas


def contrastar(g, salas):
    vistas = {s: {} for s in salas}

    def observar(p):
        s = p.room
        if s not in salas:
            return
        a = p.actor(11)
        pos = signo(a["x"]), a["y"], a["face"]
        if a["room"] != s or a["pose"] != 2 or pos not in salas[s]:
            return
        caja, esperado = salas[s][pos]
        observado = p.a.rgb().convert("RGB").crop(caja).tobytes().translate(DAC)
        if observado == esperado:
            vistas[s].setdefault(pos, []).append(p.frame)

    g.observers.append(observar)
    try:
        seguir(g, retirar_cursor=True)
    finally:
        g.observers.remove(observar)
    informe = {}
    total = 0
    for s, poses in salas.items():
        sin_imagen = [pos for pos in poses if not vistas[s].get(pos)]
        require(not sin_imagen, ("posiciones sin imagen coincidente", s, sin_imagen))
        require(len(poses) == VISIBLES[s], ("número de poses", s, len(poses)))
        registros = []
        tinta = 0
        for pos, (caja, píxeles) in poses.items():
            tiempos = vistas[s][pos]
            require(not registros or tiempos[0] > registros[-1]["cuadros"][-1], ("orden", s, pos))
            tinta += len(píxeles)//3
            registros.append(dict(posición=pos, caja=caja, cuadros=tiempos))
        total += tinta
        informe[s] = dict(píxeles=tinta, posiciones=registros)
        print("Sala", s, "marchas", len(poses), "píxeles", tinta)
    print("Zancadas", sum(VISIBLES.values()), "píxeles", total)
    return informe


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("programa", type=Path)
    parser.add_argument("--salida", type=Path, default=root / "build/partidas")
    args = parser.parse_args()
    salas = posiciones(args.programa.resolve())
    with Partida(files=root / "MONKEY", out=args.salida) as g:
        g.restore("ventas_espada")
        informe = contrastar(g, salas)
        g.path("marcha_bosque.json").write_text(
            json.dumps(informe, ensure_ascii=False, indent=2), encoding="utf-8")


if __name__ == "__main__":
    main()
