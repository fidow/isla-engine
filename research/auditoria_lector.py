"""Busca una fase real del traje 68 compatible con cada captura.

Compara los seis bits altos de cada canal en los píxeles emitidos por el
traje. El cuadro de salida del núcleo y la actualización de la pose no son
simultáneos. Se informa de la fase encontrada sin exigir una fase temporal.
"""
import json
from pathlib import Path
import hashlib
import subprocess
import sys
from PIL import Image

def main():
    directory = Path(sys.argv[2]) / "auditoria"
    data = json.loads((directory / "isla.json").read_text(encoding="utf-8"))
    rows = []
    for name, info in data["capturas"].items():
        if not name.startswith("nota_"):
            continue
        actor = info["actor"]
        for frame in range(9 if actor["pose"] == 4 else 11):
            command = (info["sala"], actor["x"], actor["y"], actor["face"], actor["pose"], frame)
            rows.append((name, info["camara"], command))
    expected = {f"nota_{key}_{pose}" for key in data["memos"] for pose in (4,7)}
    expected.add("nota_inventario_6")
    if len(expected)!=19 or {name for name,_,_ in rows}!=expected:
        raise ValueError("Faltan capturas de la lectura")
    commands = "".join(" ".join(str(n) for n in cmd)+"\n" for _, _, cmd in rows)
    results = subprocess.check_output([sys.argv[1]],input=commands,text=True).splitlines()
    if len(rows) != len(results):
        raise ValueError('Número de cuadros incorrecto')
    best = {}
    for (name, camera, cmd), s in zip(rows, results):
        image = Image.open(directory / (name+".png")).convert("RGB")
        if hashlib.sha256(image.tobytes()).hexdigest() != data["capturas"][name]["sha256_rgb"]:
            raise ValueError(name)
        image = image.resize((320,200), Image.Resampling.NEAREST)
        scale, *pairs = map(int,s.split())
        mismatches = 0
        for index,color in zip(pairs[::2],pairs[1::2]):
            actual = image.getpixel((index % 320-camera,index//320))
            expected = tuple((color>>shift)&255 for shift in (16,8,0))
            if any((a>>2)!=(b>>2) for a,b in zip(actual,expected)):
                mismatches += 1
        trial = (mismatches,len(pairs)//2,cmd[-1],scale)
        if len(pairs) == 0 or len(pairs)%2:
            raise ValueError((name,cmd))
        if trial < best.get(name,(9999,)):
            best[name] = trial
    for name,(errors,total,frame,scale) in best.items():
        print(f"{name} · {errors} diferencias en {total} píxeles · fase {frame}, escala {scale}")
        if errors:
            raise AssertionError((name, errors))
    print("OK",len(best),"capturas,",sum(v[1] for v in best.values()),"píxeles visibles")

if __name__ == "__main__":
    main()
