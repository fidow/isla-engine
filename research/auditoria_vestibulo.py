"""Cruzar OC 473 y OC 633 en los dos estados del vestíbulo de Mêlée."""
from argparse import ArgumentParser
import json
from pathlib import Path
import shutil
import subprocess

import numpy as np
from partida_vga import Partida


ROOT = Path(__file__).resolve().parents[1]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('partidas', type=Path, help='Carpeta con despacho.estado y despacho_lima.estado')
    parser.add_argument('sonda', type=Path, help='Compilación de auditoria_vestibulo.cpp')
    parser.add_argument('--salida', type=Path, default=ROOT/'build/vga-vestibulo')
    args = parser.parse_args()
    args.salida.mkdir(parents=True, exist_ok=True)
    imagenes = args.salida/'vestibulo.rgb'
    salida = subprocess.check_output([str(args.sonda.resolve()), str(imagenes)], text=True)
    nativo = [list(map(int, linea.split())) for linea in salida.splitlines()]
    pantallas = np.fromfile(imagenes, np.uint8).reshape((6, 144, 320, 3))
    medidas = []
    with Partida(files=ROOT/'MONKEY', out=args.salida) as g:
        for nombre in ('despacho', 'despacho_lima'):
            fuente = (args.partidas/(nombre+'.estado')).resolve()
            copia = g.path(nombre+'.estado')
            if fuente != copia:
                shutil.copyfile(fuente, copia)
            g.restore(nombre)
            for i, sala in enumerate((53, 36, 53)):
                if i == 1:
                    g.click(87, 68, after=550)
                elif i == 2:
                    g.click(108, 90, after=550)
                g.move(133, 167)
                g.step(950)
                actor = g.actor(1)
                estado = [g.room, *g.hero, actor['face'], g.camera, actor['moving']]
                esperado = [53, 91, 97, 2, 0, 0] if sala == 53 else [36, 108, 104, 0, 0, 0]
                foto = np.asarray(g.a.rgb().crop((0, 0, 320, 144)))
                k = len(medidas)
                distintos = int((foto != pantallas[k]).any(axis=2).sum())
                medidas.append(dict(marca=nombre, paso=i, original=estado, isla=nativo[k], distintos=distintos))
                if estado != esperado or nativo[k] != esperado or distintos:
                    raise AssertionError(medidas[-1])
    (args.salida/'vestibulo.json').write_text(json.dumps(medidas, indent=2), encoding='utf8')
    print(len(medidas), 'escenas y', len(medidas)*320*144, 'píxeles iguales en el vestíbulo y el patio')


if __name__ == '__main__':
    main()
