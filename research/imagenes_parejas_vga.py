"""Contrasta las imágenes completas de las partidas emparejadas, sin editar ninguna captura.

Trabaja en los instantes anteriores o posteriores a la acción seleccionada por
parejas_vga. Usa la traza y el directorio original validados, no una partida
inyectada en el motor. Los puntos pueden tener distinta fase de animación.
"""
import argparse
import csv
import hashlib
import json
import statistics
import tempfile
from collections import defaultdict
from pathlib import Path
from PIL import Image, ImageChops

if __package__:
    from .parejas_vga import compare, initials, table, ensure
    from .recorrido_vga import replay
else:
    from parejas_vga import compare, initials, table, ensure
    from recorrido_vga import replay


def fingerprint(rgb):
    return hashlib.sha256(rgb).hexdigest()


def mask(a, b, dac):
    """Genera una máscara sin quitar puntero, texto, animaciones ni bordes."""
    if dac:
        levels = [v >> 2 for v in range(256)] * 3
        a, b = a.point(levels), b.point(levels)
    red, green, blue = ImageChops.difference(a, b).split()
    return ImageChops.lighter(red, ImageChops.lighter(green, blue)).point([0] + [255] * 255)


def pixels(area):
    return area.histogram()[255]


def info(a, b, offset, mouse):
    ensure(a.size == b.size == (320, 200) and a.mode == b.mode == "RGB", "Formato inesperado")
    rgb = mask(a, b, False)
    dac = mask(a, b, True)
    # La vista original empieza en camera_vga y la del motor en camera_isla.
    # Proyectar ambas al mundo sin rellenar de negro la zona sin pareja.
    x = max(0, offset)
    y = max(0, -offset)
    width = max(0, 320 - abs(offset))
    aligned = mask(a.crop((x, 0, x + width, 144)), b.crop((y, 0, y + width, 144)), True) if width else None
    mx, my = mouse
    left, top = max(x, mx - 9), max(0, my - 9)
    right, bottom = min(x + width, mx + 10), min(144, my + 10)
    around = 0
    if aligned and left < right and top < bottom:
        around = pixels(aligned.crop((left - x, top, right - x, bottom)))
    return dict(
        escena_rgb=pixels(rgb.crop((0, 0, 320, 144))),
        panel_rgb=pixels(rgb.crop((0, 144, 320, 200))),
        escena_dac=pixels(dac.crop((0, 0, 320, 144))),
        panel_dac=pixels(dac.crop((0, 144, 320, 200))),
        panel_verbos=pixels(dac.crop((0, 152, 149, 200))),
        panel_objetos=pixels(dac.crop((149, 152, 320, 200))),
        camara_delta=offset,
        area_comun=width * 144,
        diferencias_comunes=pixels(aligned) if aligned else "",
        proximas_al_raton=around if aligned else "",
        limites_dac=" ".join(map(str, dac.getbbox() or ())),
        rgb_vga=fingerprint(a.tobytes()),
        rgb_isla=fingerprint(b.tobytes()),
    ), dac


def render(folder, exe, path, output, visual):
    row, pairs = compare(folder, path, True)
    reference = json.loads((folder / "original.json").read_bytes())
    points = {p["name"]: p for p in reference["marcas"]}
    result = []
    stems = set()
    with tempfile.TemporaryDirectory(dir=output) as temp:
        options = ["--fotogramas", temp]
        for pair in pairs:
            stem = f"{pair['instante']}-{pair['evento']}"
            if stem in stems:
                continue
            stems.add(stem)
            options.extend(["--previo" if pair["instante"] == "before" else "--seq", str(pair["evento"])])
        replay(exe, path, options)
        ensure({p.stem for p in Path(temp).glob("*.rgb")} == stems, (path, "fotogramas solicitados"))
        for pair in pairs:
            n, name = pair["evento"], pair["marca"]
            point = points[name]
            raw = (Path(temp) / f"{pair['instante']}-{n}.rgb").read_bytes()
            ensure(len(raw) == 192000, (name, "RGB truncado"))
            a = Image.open(folder / (name + ".png")).convert("RGB")
            b = Image.frombytes("RGB", a.size, raw)
            delta = pair["camara_isla"] - pair["camara_vga"]
            diff, dac = info(a, b, delta, point["mouse"])
            ensure(diff["rgb_vga"] == point["rgb"], (name, "huella"))
            stable = not set(pair["variables_distintas"].split()) & {"sala", "x", "y", "direccion", "camara"}
            data = {k: pair[k] for k in ("ruta", "marca", "sala_logica", "sala_vga", "evento", "instante",
                                         "imagen", "paso", "variables_distintas")}
            data.update(misma_vista=int(stable), **diff)
            if visual:
                base = output / row["ruta"]
                base.mkdir(exist_ok=True)
                name = f"{len(result):03d}-{name}.png"
                band = Image.new("RGB", (960, 200))
                band.paste(a)
                band.paste(b, (320, 0))
                heat = Image.new("RGB", a.size, (14, 23, 35))
                heat.paste((255, 164, 57), (0, 0, 320, 200), dac)
                band.paste(heat, (640, 0))
                band.save(base / name, compress_level=2)
                data["captura"] = f"{row['ruta']}/{name}"
            result.append(data)
    ensure(len(result) == row["comparaciones"], row)
    table(output / (row["ruta"] + ".csv"), result)
    return result

HTML = """<!doctype html>
<html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Isla Engine · Partidas VGA</title>
<style>
*{box-sizing:border-box}body{max-width:1536px;margin:auto;padding:2rem;color:#e3eaf4;
background:#111820;font:16px/1.5 system-ui}h1{font-size:1.75rem}h2{font-size:1.1rem}
p{margin:.5rem 0;color:#c1d5e0}nav{background:#111820;position:sticky;top:0;padding:1rem 0;
border-bottom:1px solid #536571}label{margin-right:1rem;display:inline-block}button,select,input{font:inherit;
color:inherit;background:#253846;border:1px solid #506576;border-radius:4px;padding:.25rem .4rem}
button:enabled{cursor:pointer}button:disabled{opacity:.45}img{width:100%;image-rendering:pixelated}
strong{color:#ffa439}article{padding:.75rem 0;border-bottom:1px solid #3b515d}
.heading{display:grid;grid-template-columns:repeat(3,1fr);text-align:center;margin-top:1rem}
output{display:inline-block;min-width:11em;text-align:center}button:focus,select:focus,input:focus{outline:2px solid #ffa439}
@media(max-width:780px){body{padding:1rem}nav{position:static}label{margin-bottom:.75rem}.heading{font-size:.77rem}}
</style>
<h1>Partidas comparadas en VGA</h1>
<p>Se emparejan decisiones en ambas partidas. El naranja marca los píxeles distintos en los seis bits
del convertidor VGA. El recuento incluye el puntero y las diferencias de fase de animación y de cámara.</p>
<nav>
<label>Partida <select id="ruta"><option value="">Todas</option></select></label>
<label>Sala <select id="sala"><option value="">Todas</option></select></label>
<label>Marca <input type="search" id="marca" size="15"></label>
<label><input id="igual" type="checkbox"> Mismo pie, orientación, sala y cámara</label>
<label><input type="checkbox" id="distinto" checked> Solo con diferencias</label>
<p><button id="atras">Anterior</button> <output aria-live="polite"></output> <button id="mas">Siguiente</button></p>
<div class="heading"><span>Original</span><span>Isla Engine</span><strong>Diferencia VGA</strong></div>
</nav>
<main></main>
<script>
const frames=DATA;
const q=x=>document.querySelector(x);
const room=q('#sala'),route=q('#ruta'),find=q('#marca'),same=q('#igual'),changed=q('#distinto');
for(const [el,key] of [[room,'sala_logica'],[route,'ruta']]){
  for(const name of Array.from(new Set(frames.map(r=>r[key]))).sort((a,b)=>a.localeCompare(b,'es',{numeric:true})))
    el.add(new Option(name,name));
}
let start=0;
function view(){
  const rows=frames.filter(x=>(!room.value||x.sala_logica===room.value)&&(!route.value||x.ruta===route.value)&&
    x.marca.includes(find.value.toLowerCase())&&(!same.checked||Number(x.misma_vista))&&
    (!changed.checked||Number(x.escena_dac)||Number(x.panel_dac)));
  q('output').textContent=rows.length?(start+1)+'–'+Math.min(start+12,rows.length)+' de '+rows.length:'Sin resultados';
  q('#atras').disabled=!start;q('#mas').disabled=start+12>=rows.length;
  const list=q('main');list.replaceChildren();
  for(const row of rows.slice(start,start+12)){
    const card=document.createElement('article'),title=document.createElement('h2'),description=document.createElement('p');
    title.textContent='L'+row.sala_logica+' · '+row.marca+' · '+row.ruta;
    description.textContent='Escena '+row.escena_dac+' / 46.080 · Panel '+row.panel_dac+' / 17.920 · Cambios de estado · '+
      (row.variables_distintas||'ninguno')+' · Cuadro '+row.imagen+' / paso '+row.paso;
    const link=document.createElement('a'),img=document.createElement('img');link.href=img.src=row.captura;
    img.loading='lazy';img.alt=title.textContent;link.append(img);card.append(title,description,link);list.append(card);
  }
  scrollTo(0,0);
}
for(const el of [room,route,find,same,changed])el.addEventListener('input',()=>{start=0;view()});
q('#mas').onclick=()=>{start+=12;view()};q('#atras').onclick=()=>{start=Math.max(0,start-12);view()};view();
</script></html>"""


def summary(cases, output, visual):
    rows = []
    per_room = defaultdict(list)
    for case in sorted(cases):
        with (output / (case + ".csv")).open(encoding="utf-8") as file:
            group = list(csv.DictReader(file))
        ensure(group and all(item["ruta"] == case for item in group), case)
        for item in group:
            per_room[int(item["sala_logica"])].append(item)
            rows.append(item)
    rooms = []
    for room, values in sorted(per_room.items()):
        def count(field, value="0"):
            return sum(r[field] == value for r in values)
        scene = [int(r["escena_dac"]) for r in values]
        panel = [int(r["panel_dac"]) for r in values]
        rooms.append(dict(
            sala=room, parejas=len(values), marcas=len({r["marca"] for r in values}),
            misma_vista=count("misma_vista", "1"), escena_identica=count("escena_dac"),
            panel_identico=count("panel_dac"),
            cuadro_identico=sum(a + b == 0 for a,b in zip(scene, panel)),
            escena_min=min(scene), escena_mediana=statistics.median(scene), escena_max=max(scene),
            panel_min=min(panel), panel_mediana=statistics.median(panel), panel_max=max(panel)))
    table(output / "salas.csv", rooms)
    if visual:
        view = json.dumps(rows, ensure_ascii=False, separators=(",", ":")).replace("<", "\\u003c")
        (output / "index.html").write_text(HTML.replace("DATA", view), "utf8")
    print(len(rows), "cuadros,", len(rooms), "salas lógicas,", sum(row["cuadro_identico"] for row in rooms),
          "cuadros idénticos en seis bits")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ejecutable", type=Path)
    parser.add_argument("trazas", type=Path)
    parser.add_argument("informe", type=Path)
    parser.add_argument("partidas", type=Path, nargs="+")
    parser.add_argument("--solo-csv", action="store_true")
    args = parser.parse_args()
    args.informe.mkdir(exist_ok=True, parents=True)
    cases = set()
    for folder in args.partidas:
        row = json.loads((folder / "original.json").read_bytes())
        key = initials(row)
        ensure(key not in cases, (key, "duplicado"))
        cases.add(key)
        result = render(folder, args.ejecutable, args.trazas / (key + ".jsonl"), args.informe, not args.solo_csv)
        print(key, len(result), "cuadros comprobados", flush=True)
    summary(cases, args.informe, not args.solo_csv)


if __name__ == "__main__":
    main()
