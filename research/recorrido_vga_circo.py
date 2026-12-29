"""Contrasta el primer panel ya dibujado y la captura posterior de la carpa en VGA."""

import argparse
import csv
import hashlib
import json
import shutil
import tempfile
from pathlib import Path

from PIL import Image

from partida_vga import Partida

PANEL = 320 * 144 * 3
DAC = bytes(v >> 2 for v in range(256))
MARCAS = ("opcion1", "opcion2", "opcion3", "opcion4", "caida")


def huella(rgb):
    return hashlib.sha256(rgb).hexdigest()


def medir(frame, rgb, isla, raton):
    if len(rgb) != 320 * 200 * 3 or len(isla) != len(rgb):
        raise ValueError("Se necesita RGB de 320 × 200")
    dac = rgb.translate(DAC)
    salida = dict(cuadro=frame, dac_original=huella(dac), escena=0, panel=0, antorcha=0,
                  alfredo=0, protagonista=0, entorno_puntero=0, resto_escena=0)
    mx, my = raton
    for i in range(0, len(dac), 3):
        if dac[i:i + 3] == isla[i:i + 3]:
            continue
        if i >= PANEL:
            salida["panel"] += 1
            continue
        salida["escena"] += 1
        y, x = divmod(i // 3, 320)
        if abs(x - mx) <= 7 and abs(y - my) <= 7:
            zona = "entorno_puntero"
        elif 8 <= x < 32 and 48 <= y < 85:
            zona = "antorcha"
        elif 32 <= x < 48 and 82 <= y < 111:
            zona = "alfredo"
        elif 166 <= x < 197 and 82 <= y < 136:
            zona = "protagonista"
        else:
            zona = "resto_escena"
        salida[zona] += 1
    return salida


def comparar(g, resumen, inicio, fotogramas):
    salida = []
    for marca, tecla in zip(MARCAS, ("2", "1", "2", "g", None)):
        fila = resumen[marca]
        with Image.open(inicio / (marca + ".png")) as im:
            captura = im.tobytes()
        imagen = (fotogramas / f"before-{fila['seq']}.rgb").read_bytes()
        if huella(captura) != fila["rgb_original"] or huella(imagen) != fila["rgb_isla"]:
            raise ValueError("Las imágenes de " + marca + " no corresponden a las medidas")
        objetivo = int(fila["cuadro"])
        # Se determina el instante del menú únicamente con los píxeles de la copia local.
        # Desde la entrada anterior debe suspenderse y después volver el control.
        g.wait(lambda: not g.control[1], 350)
        g.wait(lambda: g.control[1], objetivo - g.frame)
        control = g.frame
        while g.a.rgb().tobytes()[PANEL:] != captura[PANEL:]:
            if g.frame >= objetivo:
                raise AssertionError((marca, "panel original distinto"))
            g.step()
        isla = imagen.translate(DAC)
        primero = medir(g.frame, g.a.rgb().tobytes(), isla, g.mouse)
        g.step(objetivo - g.frame)
        if g.a.rgb().tobytes() != captura:
            raise AssertionError((marca, "la reproducción cambió respecto al PNG archivado"))
        posterior = medir(g.frame, captura, isla, g.mouse)
        salida.append(dict(marca=marca, seq=int(fila["seq"]), paso=int(fila["paso"]),
                           control=control, dac_isla=huella(isla), primero=primero, captura=posterior))
        if tecla == "g":
            g.key(tecla, after=25).click(189, 164, after=29)
            if g.var(108) != 333:
                raise AssertionError(g.status())
            g.click(148, 105, after=355)
        elif tecla:
            g.key(tecla, after=115)
    return salida


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("inicio", type=Path, help="Carpeta de captura_vga.py --estados")
    parser.add_argument("medidas", type=Path, help="CSV generado con comparar_vga.py")
    parser.add_argument("fotogramas", type=Path)
    parser.add_argument("salida", type=Path)
    parser.add_argument("--discos", type=Path, default=Path(__file__).resolve().parents[1] / "MONKEY")
    opt = parser.parse_args()
    with opt.medidas.open(encoding="utf-8-sig", newline="") as f:
        resumen = {row["marca"]: row for row in csv.DictReader(f)}
    opt.salida.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=opt.salida.parent) as tmp:
        shutil.copyfile(opt.inicio / "circo.estado", Path(tmp) / "circo.estado")
        with Partida(files=opt.discos, out=Path(tmp)) as g:
            g.restore("circo")
            salida = comparar(g, resumen, opt.inicio, opt.fotogramas)
    opt.salida.write_text(json.dumps(salida, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for s in salida:
        print(s["marca"], s["control"], *[(s[k]["cuadro"], s[k]["escena"], s[k]["panel"])
                                          for k in ("primero", "captura")])


if __name__ == "__main__":
    main()
