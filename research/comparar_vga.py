"""Cotejar medidas y fotogramas de la copia local y del motor en puntos de control."""

import argparse
import base64
import csv
import hashlib
import json
from pathlib import Path
from collections import Counter

from PIL import Image

# Se compara la pantalla que hay justo ANTES de efectuar la orden indicada.
# El índice de evento se descubre en la traza, pues puede variar tras una corrección.
START = """muelle 33 1 305 138
andar1 33 2 305 138
andar2 33 3 305 138
andar3 33 1 99 105 right
puerta 33 1 99 105
bar 28 1 313 65
mesa 28 1 t
piratas 28 1 2
pruebas1 28 1 1
pruebas2 28 2 2
pruebas3 28 1 3
pruebas4 28 1 5
pruebas5 28 2 5
cocina 41 1 p
carne 41 2 p
cacerola 41 1 211 90 right
exterior 41 1 301 134
pescado 41 1 37 100
regreso 28 1 4 64
salida 28 1 51 85
volver 33 1 10 137
vigia 38 1 300 72
mapa 85 1 135 86
claro 52 1 0 118
curva 52 1 93 60
opcion1 51 1 2
opcion2 51 1 1
opcion3 51 2 2
opcion4 51 1 g
casco 51 1 148 105
caida 51 3 2
doblones 52 1 310 94
postcirco 85 1 66 124"""


def checkpoints(text):
    result = {}
    for line in text.splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        name, room, occ, *params = line.split()
        if len(params) == 1:
            action = ("key", params[0])
        elif len(params) in (2, 3):
            action = ("click", int(params[0]), int(params[1]), params[2] if len(params) == 3 else "left")
        else:
            raise ValueError(line)
        key = (int(room), action, int(occ))
        if key in result or name in result.values() or int(occ) < 1 or not name.isidentifier():
            raise ValueError(line)
        result[key] = name
    if not result:
        raise ValueError("No hay marcas")
    return result


def pair(events, anchors):
    seen = Counter()
    records = {}
    with events.open(encoding="utf-8") as stream:
        for i, line in enumerate(stream):
            e = json.loads(line)
            if e["seq"] != i or e["v"] != 1:
                raise ValueError("Traza desordenada o de otra versión")
            if e["type"] == "key":
                action = ("key", e["key"])
            elif e["type"] == "click":
                action = ("click", e["x"], e["y"], e["button"])
            else:
                continue
            base = (e["before"]["room"], action)
            seen[base] += 1
            name = anchors.get((*base, seen[base]))
            if name:
                records[name] = e
    if set(anchors.values()) - records.keys():
        raise ValueError(("Órdenes sin localizar", sorted(set(anchors.values()) - records.keys())))
    return records


def signature(pixels):
    return hashlib.sha256(pixels).hexdigest()


def changes(a, b):
    if len(a) != len(b) or len(b) != 320 * 200 * 3:
        raise ValueError("No es RGB de 320 × 200")
    left, top, right, bottom = 320, 200, -1, -1
    scene = panel = scene6 = panel6 = 0
    for i in range(0, len(a), 3):
        if a[i : i + 3] == b[i : i + 3]:
            continue
        y, x = divmod(i // 3, 320)
        different6 = any((a[j] >> 2) != (b[j] >> 2) for j in (i, i + 1, i + 2))
        if y < 144:
            scene += 1
            scene6 += different6
        else:
            panel += 1
            panel6 += different6
        left = min(left, x)
        right = max(right, x)
        top = min(top, y)
        bottom = max(bottom, y)
    box = "" if right < 0 else f"{left} {top} {right} {bottom}"
    return scene, panel, scene6, panel6, box


def measure(rec, snapshot, raw, dos, hz):
    with Image.open(snapshot) as im:
        if im.size != (320, 200) or im.mode != "RGB":
            raise ValueError(snapshot)
        pixels = im.tobytes()
    if signature(pixels) != dos["rgb"]:
        raise ValueError(("La imagen no pertenece a esta marca", snapshot))
    rgb = raw.read_bytes()
    scene, panel, scene6, panel6, rect = changes(pixels, rgb)
    eng = rec["before"]
    a, b = dos["hero"], eng["hero"]
    values = {
        "sala": (dos["room"], eng["room"]),
        "x": (a["x"], b["x"]),
        "y": (a["y"], b["y"]),
        "camara": (dos["camera"], eng["camera"]),
        "orientacion": (a["face"], b["facing"]),
        "filas": (dos["inventory"], eng["inventory"][:6]),
    }
    row = {
        "marca": dos["name"],
        "seq": rec["seq"],
        "cuadro": dos["frame"],
        "paso": rec["tick"],
        "seg_original": round(dos["samples"] / hz, 4),
        "seg_isla": round(rec["tick"] / 30, 4),
    }
    for k, (u, v) in values.items():
        row[k + "_original"] = " ".join(map(str, u)) if isinstance(u, list) else u
        row[k + "_isla"] = " ".join(map(str, v)) if isinstance(v, list) else v
    row.update(
        campos_distintos=" ".join(k for k, (u, v) in values.items() if u != v),
        escena=scene,
        panel=panel,
        escena_dac=scene6,
        panel_dac=panel6,
        rectangulo=rect,
        rgb_original=dos["rgb"],
        rgb_isla=signature(rgb),
    )
    return row, pixels, rgb


HTML = """<!doctype html><html lang="es"><meta charset="utf-8">
<title>Isla · Contraste VGA</title>
<style>
body{background:#121920;color:#e3e8ec;font:16px/1.5 system-ui;max-width:1280px;margin:auto;padding:2rem}
small,figcaption{color:#c3d4d9}section{border-top:1px solid #546a79;margin-top:1rem}
div{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}
figure{margin:0}canvas{width:100%;image-rendering:pixelated;background:black}
strong{color:#ffb75a}label{padding-right:1em}summary{cursor:pointer}h2{font-size:1.2rem}
@media(max-width:850px){div{grid-template-columns:1fr}}
</style>
<h1>Contraste del modo VGA</h1>
<p>Se emparejan decisiones, sin igualar los relojes. Se muestran todos los píxeles cambiados, incluidos
el cursor y las animaciones. En la tercera imagen cada píxel desigual se marca en naranja.
Una diferencia de fase puede producir muchos puntos aunque la escena sea la misma.</p>
<label><input id="dac" type="checkbox"> Comparar los seis bits enviados al DAC</label>
<label><input id="datos" type="checkbox"> Solo diferencias de posición, cámara, orientación, sala o inventario</label>
<label><input id="pixeles" type="checkbox"> Solo diferencias RGB</label>
<main></main>
<script>
const frames=FRAMES;
function show(raw) {
 const arr=atob(raw),a=new Uint8ClampedArray(arr.length);
 for(let i=0;i<arr.length;i++)a[i]=arr.charCodeAt(i);
 return a;
}
function draw(root,title,a,b,s=0) {
 const figure=document.createElement('figure'),c=document.createElement('canvas'),cap=document.createElement('figcaption');
 cap.textContent=title;c.width=320;c.height=200;
 const ctx=c.getContext('2d'),im=ctx.createImageData(320,200),p=im.data;
 for(let i=0,j=0;i<a.length;i+=3,j+=4){
   const diff=b&&(((a[i]^b[i])|(a[i+1]^b[i+1])|(a[i+2]^b[i+2]))>>s);
   p[j]=b?(diff?255:12):a[i];p[j+1]=b?(diff?160:19):a[i+1];p[j+2]=b?(diff?52:24):a[i+2];p[j+3]=255;
 }
 ctx.putImageData(im,0,0);figure.append(cap,c);root.append(figure);
}
const rows=[];
for(const [r,u,v] of frames) {
 const box=document.createElement('section'),d=document.createElement('div'),h=document.createElement('h2'),p=document.createElement('p');
 h.textContent=r.marca+' · '+r.escena+' cambios de escena y '+r.panel+' de panel';
 p.textContent='Campos distintos · '+(r.campos_distintos||'ninguno')+' · Cuadro '+r.cuadro+' y paso '+r.paso;
 const a=show(u),b=show(v);
 function label(k,m){return m+' · ('+r['x_'+k]+', '+r['y_'+k]+') · cámara '+r['camara_'+k]}
 draw(d,label('original','Original'),a);draw(d,label('isla','Isla'),b);draw(d,'Diferencia',a,b);
 box.append(h,p,d);document.querySelector('main').append(box);rows.push([box,r,d,h,a,b]);
}
function filter(){
 const dac=document.querySelector('#dac').checked;
 for(const [box,r,d,h,a,b] of rows) {
   const scene=dac?r.escena_dac:r.escena, panel=dac?r.panel_dac:r.panel;
   box.hidden=(document.querySelector('#datos').checked&&!r.campos_distintos)||(document.querySelector('#pixeles').checked&&!scene&&!panel);
   h.textContent=r.marca+' · '+scene+' cambios de escena y '+panel+' de panel';
   d.lastElementChild.remove();
   draw(d,dac?'Diferencia en seis bits':'Diferencia RGB',a,b,dac?2:0);
 }
}
for(const input of document.querySelectorAll('input'))input.addEventListener('change',filter);
</script></html>"""


def report(original, events, frames, destination, marks=START, visual=True):
    raw = json.loads((original / "original.json").read_text("utf8"))
    points = {row["name"]: row for row in raw["marcas"]}
    if len(points) != len(raw["marcas"]):
        raise ValueError("Nombre de marca repetido")
    wanted = checkpoints(marks)
    matches = pair(events, wanted)
    rows = []
    gallery = []
    destination.mkdir(parents=True, exist_ok=True)
    for name in wanted.values():
        e = matches[name]
        r, a, b = measure(
            e, original / (name + ".png"), frames / f"before-{e['seq']}.rgb", points[name], raw["hz"]
        )
        rows.append(r)
        if visual:
            gallery.append([r, base64.b64encode(a).decode("ascii"), base64.b64encode(b).decode("ascii")])
    with (destination / "medidas.csv").open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    if visual:
        data = json.dumps(gallery, separators=(",", ":")).replace("<", r"\u003c")
        (destination / "contraste.html").write_text(HTML.replace("FRAMES", data), encoding="utf8")
    print(
        len(rows),
        "pares,",
        sum(not s["campos_distintos"] for s in rows),
        "coincidencias de campos registrados,",
        sum(s["rgb_original"] == s["rgb_isla"] for s in rows),
        "pantallas RGB iguales",
    )
    for s in rows:
        if s["campos_distintos"]:
            print(s["marca"], s["campos_distintos"])
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("original", type=Path)
    p.add_argument("traza", type=Path)
    p.add_argument("fotogramas", type=Path)
    p.add_argument("salida", type=Path)
    p.add_argument("--marcas", type=Path)
    p.add_argument("--solo-csv", action="store_true")
    p.add_argument("--exigir", nargs="+", help="Marcas cuyos campos de estado deben coincidir")
    p.add_argument(
        "--extraer", type=Path, help="Reproducir la traza nativa con el ejecutable de recorrido_vga"
    )
    opt = p.parse_args()
    anchors = opt.marcas.read_text(encoding="utf8") if opt.marcas else START
    if opt.extraer:
        from recorrido_vga import replay

        options = ["--fotogramas", str(opt.fotogramas)]
        for e in pair(opt.traza, checkpoints(anchors)).values():
            options.extend(("--previo", str(e["seq"])))
        replay(opt.extraer, opt.traza, options)
    data = report(opt.original, opt.traza, opt.fotogramas, opt.salida, anchors, not opt.solo_csv)
    if opt.exigir:
        fields = {r["marca"]: r["campos_distintos"] for r in data}
        failed = {k: fields.get(k, "falta la marca") for k in opt.exigir if k not in fields or fields[k]}
        if failed:
            raise SystemExit(f"Discrepancias de estado en la regresión: {failed}")
