"""Cruza partidas reales de la edición VGA con las trazas de Isla. No inyecta estado."""

import argparse
import csv
import hashlib
import json
from collections import Counter
from itertools import permutations
from pathlib import Path
import struct
from PIL import Image

from comparar_vga import START, checkpoints, pair
from recorrido_vga import read, verify, ensure, replay
from partida_vga import DIGEST

NAMES = {"herman": "H", "tripulacion": "T"}
PEOPLE = {"carla": (89, 1, "C"), "meathook": (88, 2, "M"), "otis": (76, 4, "O")}
SAVES = ("fin_tripulacion", "isla_cabeza", "acantilado")
# Una sala lógica de Isla puede revisar el fondo de otra ubicación.
ROOM = {135: 35, 134: 34, 159: 59}
# Fases de Finale observadas en los eventos. Las vistas de retrato y
# créditos se anotan como correspondencias lógicas, no como una sala leída.
MOMENTS = {24: 89, 28: 89, 31: 0}


def inventory(folder, item):
    """El HUD sólo enseña seis filas. Conservar repeticiones y orden de la mochila."""
    path = folder / (item["name"] + ".ds")
    if not path.is_file():
        ensure("owned" in item and "money" in item, (path, "falta la mochila"))
        return item["owned"], item["money"]
    memory = path.read_bytes()
    actor = struct.unpack_from("<H", memory, 0x7732)[0]
    ids = struct.unpack_from("<80H", memory, 0x34C4)
    owned = [i for i in ids if i and memory[0x456A + i] & 15 == actor]
    coins = struct.unpack_from("<H", memory, 0x7730 + 2 * 194)[0]
    if "owned" in item:
        ensure((owned, coins) == (item["owned"], item["money"]), (path, "registro y memoria"))
    return owned, coins


def check_reference(folder, r, photos):
    ensure(r["completa"] and r["core"] == DIGEST and r["hz"] > 0, (folder, "referencia"))
    ensure(r["marcas"][-1]["name"] == "creditos", (folder, "faltan los créditos"))
    marks = {}
    prev = (-1, -1)
    recruited = ""
    for item in r["marcas"]:
        name = item["name"]
        time = (item["frame"], item["samples"])
        ensure(
            name.isidentifier() and name not in marks and all(x >= y for x, y in zip(time, prev)),
            (folder, name, time),
        )
        marks[name] = item
        prev = time
        if photos:
            with Image.open(folder / (name + ".png")) as im:
                ensure(
                    im.size == (320, 200)
                    and hashlib.sha256(im.convert("RGB").tobytes()).hexdigest() == item["rgb"],
                    (folder, name, "captura"),
                )
        if name.startswith("después_"):
            who = name.partition("_")[2]
            bit, _, initial = PEOPLE[who]
            ensure(bit not in marks["antes_" + who]["bits"] and bit in item["bits"], (folder, name, bit))
            recruited += initial
            present = {ident for n, _, ident in PEOPLE.values() if n in item["bits"]}
            ensure(set(recruited) == present, (folder, name, present))
    ensure(recruited == r["orden"] and sorted(recruited) == list("CMO"), (folder, "reclutas", recruited))
    herman = r["ruta"] == "herman"
    ending = marks["isla_final"]
    ensure(
        ending["room"] == (27 if herman else 130)
        and ending["actors"][3 if herman else 6]["room"] == ending["room"],
        (folder, "salida"),
    )
    ensure(
        (marks["fin_esgrima"]["frame"] < marks["fin_tesoro_mapa"]["frame"]) == herman,
        (folder, "orden de pruebas"),
    )
    ensure(
        [x["marca"] for x in r["guardados"]] == (list(SAVES) if r["recargas"] else []),
        (folder, "recargas VGA"),
    )
    for rec in r["guardados"]:
        name = rec["marca"]
        before = marks[name]
        after = marks[name + "_restaurada"]
        ensure(
            rec["bytes"] > 0
            and len(rec["sha256"]) == 64
            and before["frame"] < rec["desplazado"]["frame"] < after["frame"],
            (folder, name, "guardado"),
        )
        ensure(
            (before["room"], before["hero"]) != (rec["desplazado"]["room"], rec["desplazado"]["hero"]),
            (folder, name, "sin desplazamiento"),
        )
        for k in ("room", "lf", "hero", "camera", "control", "inventory"):
            ensure(rec["antes"][k] == rec["despues"][k], (folder, name, k, "datos en F5"))
            if k != "control":
                ensure(rec["antes"][k] == before[k] == after[k], (folder, name, k, "marcas adyacentes"))
        ensure(inventory(folder, before) == inventory(folder, after), (folder, name, "bolsa"))
    return marks


def align(path, events):
    """Alineación por acción posterior, nunca por cercanía de reloj, posición o saldo."""
    out = pair(path, checkpoints(START))
    start = events[0]
    crew = start["order"]
    seq = out["postcirco"]["seq"]

    def mark(name, room, action=None, *, mask=None, world=False, verb=None, occurrence=1):
        nonlocal seq
        for e in events[seq + 1 :]:
            before = e["before"]
            if e["type"] not in ("key", "click") or before["room"] != room:
                continue
            if mask is not None and before["crew"] != mask:
                continue
            if verb is not None and before["verb"] != verb:
                continue
            actual = e.get("key") if e["type"] == "key" else (e["world_x" if world else "x"], e["y"])
            if action is None or actual == action:
                if occurrence > 1:
                    occurrence -= 1
                    continue
                seq = e["seq"]
                ensure(name not in out, name)
                out[name] = e
                return
        raise ValueError((path, seq, name, room, action))

    def treasure():
        # La marcha al claro ya ha acabado. La siguiente orden es usar la pala.
        mark("antes_excavar", 64, "u")
        mark("tesoro", 64, (32, 120))
        mark("fin_tesoro_mapa", 85)

    mark("compras", 85, (70, 87))
    if start["route"] == "herman":
        # En las 24 rutas la primera pulsación coincide con un encuentro
        # automático. Solo se viaja tras la disculpa y el segundo clic.
        mark("fin_esgrima", 85, (70, 87), occurrence=2)
        treasure()
    else:
        treasure()
        mark("fin_esgrima", 85, (66, 124), occurrence=2)
    mark("despacho", 53, "p")
    mark("otis_primera_visita", 31)
    mark("despacho_lima", 53)
    mark("fin_inmersion", 85, mask=0)
    mask = 0
    for initial in crew:
        who, flag = next((k, b) for k, (_, b, c) in PEOPLE.items() if c == initial)
        mask |= flag
        mark("después_" + who, 85, mask=mask)
    # La última incorporación comparte instante con el inicio de la prueba F5.
    out["fin_tripulacion"] = out.pop("después_" + who)
    mark("stan_primera_visita", 59)
    mark("fin_consulta", 85, (66, 124))
    mark("credito_tienda", 30)
    mark("fin_credito", 85, (204, 142))
    # La concesión del crédito precede al menú de opciones del barco.
    mark("stan_negociar", 59, "1")
    mark("stan_dos_tarjetas", 85, (204, 142))
    mark("stan_oferta_final", 59, "4", occurrence=2)
    mark("stan_mapa", 85, (70, 126))
    mark("camarote", 7, "o")
    mark("cubierta", 19)
    mark("mastil", 17, "w")
    # La marca original sigue a la recogida de vino, cuerda y pólvora.
    mark("bodega", 8, "w")
    modern = bool(out["bodega"]["before"]["list"][2])
    mark("antes_sopa", 14, "u" if modern else (85, 193))
    mark("llegada_isla", 20, (160, 100))
    mark("isla_playa", 20, (116, 50))
    mark("isla_fuerte", 80)
    mark("isla_presa", 4, (221, 157))
    mark("isla_estanque", 40, (110, 139))
    mark("isla_terraza", 16, (269, 45))
    mark("isla_grieta", 18)
    mark("isla_cinco_platanos", 25, (300, 139))
    mark("isla_primer_menu", 25, "3")
    mark("isla_encierro", 27, (95, 128))
    mark("isla_fuga", 6)
    # La orden de Dar es también la primera acción si los plátanos
    # ya se ven en la lista. Cada marca se toma antes de la orden.
    mark("isla_claro", 21, "g")
    for i in range(1, 5):
        mark("isla_entrega" + str(i), 21, "g")
    mark("isla_entrega5", 21, (25, 94))
    mark("isla_explanada", 12)
    mark("isla_nariz", 12, (204, 132))
    mark("isla_balanceo", 12, (271, 52))
    mark("isla_idolo", 69, (1, 134))
    mark("isla_segundo_menu", 25, "1")
    mark("isla_cabeza", 25, (8, 137))
    mark("isla_llave", 25, (230, 90))
    mark("isla_setas", 65, (310, 118), occurrence=2)
    mark("laberinto", 39)
    mark("acantilado", 70, "t")
    for n in range(1, 6):
        mark("navegante_" + str(n), 70, "2")
    mark("permiso", 70, "u" if modern else (85, 193))
    mark("collar", 70, (211, 77))
    mark("cubierta_fantasma", 77)
    mark("literas", 73)
    mark("pluma", 75, (67, 77), world=True)
    # El original ya hizo la primera cosquilla y va a repetirla.
    mark("cosquillas_1", 73, "u", occurrence=2)
    mark("cosquillas_2", 73, "p")
    mark("jarra", 73, (39, 70))
    mark("camarote_fantasma", 72, "u")
    mark("iman", 72, (280, 80))
    mark("escotilla", 75, (226, 99), world=True, verb=10)
    mark("rata", 74, "p")
    mark("manteca", 74, (53, 78))
    mark("engrasada", 77, "o")
    mark("herramientas", 71, (230, 81))
    mark("caja", 75, "l")
    mark("raiz", 75, (146, 103), world=True)
    mark("con_raiz", 77, (110, 78))
    mark("desembarco", 70, (8, 90))
    mark("entrega", 25, "1")
    mark("botella", 25, (230, 90))
    mark("regreso_1", 70)
    mark("melee", 83)
    mark("pirata_muelle", 83, "3")
    mark("tras_muelle", 135)
    mark("invitacion", 135, "3")
    mark("iglesia_ext", 134)
    mark("iglesia", 78)
    for n in range(1, 5):
        mark("boda_" + str(n), 45)
    mark("atrapado", 159, (70, 75))
    mark("desafio", 159, "p")
    mark("cerveza", 159, "u")
    mark("spray", 159, (117, 91))
    mark("epilogo", 159, "2")
    mark("leccion", 159, "2")
    out["creditos"] = events[-1]
    return out


def initials(reference):
    return "-".join(
        (
            NAMES[reference["ruta"]],
            reference["orden"],
            "recargas" if reference["recargas"] else "continua",
        )
    )


def observations(folder, ref, marks, events, matched):
    rows = []
    epoch = marks["muelle"]["samples"] / ref["hz"]
    epoch_engine = matched["muelle"]["tick"] / 30
    restarts = {}
    current = None
    for e in events:
        if e["type"] == "save" and e["apply"]:
            current = e
        if e["type"] == "load" and e["apply"]:
            ensure(
                current and e["ok"] and current["save_id"] == e["save_id"], (folder, e["seq"], "recarga")
            )
            restarts[e["after"]["room"]] = (current, e)
            current = None
    ensure(
        set(restarts) == ({85, 25, 70} if ref["recargas"] else set()), (folder, "puntos de restauración")
    )

    def add(name, event, key):
        m = marks[name]
        state = event[key]
        s = state["hero"]
        # La traza conserva los pies del mundo al abrir el retrato. SC 137
        # usa un actor fuera de pantalla en LF 86 y mira de nuevo al mundo
        # al salir. Solo se compara el ancla si la traza la ha registrado.
        x, y = state.get("portrait_anchor", (s["x"], s["y"]))
        h = m["hero"]
        room = state["room"]
        old, price = inventory(folder, m)
        now = state["inventory"]
        elapsed = m["samples"] / ref["hz"] - epoch
        ticks = event["tick"] / 30 - epoch_engine
        bits = sum(b for n, b, _ in PEOPLE.values() if n in m["bits"])
        known = state["portrait"] or MOMENTS.get(state["phase"]["finale"], ROOM.get(room, room))
        values = {
            "sala": (m["room"], known),
            "x": (h["x"], x),
            "y": (h["y"], y),
            "direccion": (h["face"], s["facing"]),
            "camara": (m["camera"], state["camera"]),
            "doblones": (price, state["coins"]),
            "equipo": (bits, state["crew"]),
            "inventario": (" ".join(map(str, old)), " ".join(map(str, now))),
            "azar": (" ".join(map(str, m["rng"])), " ".join(map(str, state["rng"]["script"]))),
        }
        diffs = [k for k, (a, b) in values.items() if a != b]
        row = dict(
            ruta=initials(ref),
            marca=name,
            imagen=m["frame"],
            evento=event["seq"],
            instante=key,
            paso=event["tick"],
            segundos_vga=round(elapsed, 4),
            segundos_isla=round(ticks, 4),
            desfase_s=round(ticks - elapsed, 4),
            sala_logica=room,
            retrato=state["portrait"],
            posicion_retrato=int("portrait_anchor" in state),
            x_mundo_isla=s["x"],
            y_mundo_isla=s["y"],
            fase_final=state["phase"]["finale"],
            variables_distintas=" ".join(diffs),
            multiconjunto_igual=int(Counter(old) == Counter(now)),
        )
        for k, (a, b) in values.items():
            row[k + "_vga"] = a
            row[k + "_isla"] = b
        rows.append(row)

    for name, e in matched.items():
        if name in SAVES and ref["recargas"]:
            before, after = restarts[marks[name]["room"]]
            ensure(
                after["seq"] <= e["seq"] and before["seq"] < after["seq"], (name, e["seq"], after["seq"])
            )
            add(name, before, "before")
            add(name + "_restaurada", after, "after")
        else:
            add(name, e, "before")
    for prev, row in zip(rows, rows[1:]):
        ensure(
            row["imagen"] >= prev["imagen"] and row["evento"] >= prev["evento"],
            ("orden de marcas", prev["marca"], row["marca"]),
        )
    return rows


def compare(folder, path, photos=True, exe=None):
    raw = (folder / "original.json").read_bytes()
    ref = json.loads(raw)
    marks = check_reference(folder, ref, photos)
    native = verify(path, measure=True)
    ensure(
        (ref["ruta"], ref["orden"], ref["recargas"])
        == (native["route"], native["order"], native["reloads"]),
        (path, folder, "identidad"),
    )
    if exe:
        replay(exe, path, [])
    events = list(read(path))
    ensure(events[-1]["type"] == "end" and events[-1]["after"]["phase"]["finale"] == 31, (path, "final"))
    matched = align(path, events)
    rows = observations(folder, ref, marks, events, matched)
    counts = Counter(k for item in rows for k in item["variables_distintas"].split())
    summary = dict(
        ruta=initials(ref),
        creditos_vga=marks["creditos"]["frame"],
        pasos_isla=native["ticks"],
        imagenes=len(marks),
        entradas_vga=len(ref["entradas"]),
        entradas_isla=native["inputs"],
        visitas_vga=len(ref["salas"]),
        visitas_isla=native["locations"],
        cargas=len(ref["guardados"]),
        comparaciones=len(rows),
        sala=sum(r["sala_vga"] == r["sala_isla"] for r in rows),
        mochila=sum(r["multiconjunto_igual"] for r in rows),
        orden=sum(r["inventario_vga"] == r["inventario_isla"] for r in rows),
        equipo=sum(r["equipo_vga"] == r["equipo_isla"] for r in rows),
        saldo=sum(r["doblones_vga"] == r["doblones_isla"] for r in rows),
        posicion=sum(
            all(r[k + "_vga"] == r[k + "_isla"] for k in ("sala", "x", "y", "direccion", "camara"))
            for r in rows
        ),
        difieren=dict(counts),
        desfase_s=rows[-1]["desfase_s"],
        minutos_vga=round(rows[-1]["segundos_vga"] / 60, 2),
        minutos_isla=round(rows[-1]["segundos_isla"] / 60, 2),
        original_sha256=hashlib.sha256(raw).hexdigest(),
        isla_sha256=native["sha256"],
        capturas_verificadas=photos,
        reproducida=bool(exe),
        cursor_inestable=sum(
            marks[rec["marca"]]["control"] != rec["antes"]["control"]
            or marks[rec["marca"] + "_restaurada"]["control"] != rec["despues"]["control"]
            for rec in ref["guardados"]
        ),
    )
    return summary, rows


def table(path, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=rows[0].keys(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("trazas", type=Path)
    parser.add_argument("informe", type=Path)
    parser.add_argument("referencias", type=Path, nargs="+")
    parser.add_argument(
        "--sin-imagenes", action="store_true", help="Omitir la comprobación de las huellas RGB"
    )
    parser.add_argument(
        "--reproducir",
        type=Path,
        help="Repetir las órdenes con el binario de recorrido y exigir identidad byte a byte",
    )
    parser.add_argument(
        "--matriz",
        action="store_true",
        help="Exigir seis órdenes, dos finales y las dos variantes de recarga",
    )
    parser.add_argument(
        "--exigir",
        nargs="+",
        choices=["sala", "x", "y", "direccion", "camara", "doblones", "equipo", "inventario", "azar"],
    )
    opt = parser.parse_args()
    opt.informe.mkdir(exist_ok=True, parents=True)
    stats = {}
    for folder in opt.referencias:
        ref = json.loads((folder / "original.json").read_bytes())
        name = initials(ref)
        ensure(name not in stats, (folder, "ruta duplicada"))
        path = opt.trazas / (name + ".jsonl")
        if not path.is_file():
            path = opt.trazas / (ref["ruta"] + name[1:] + ".jsonl")
        row, data = compare(folder, path, not opt.sin_imagenes, opt.reproducir)
        table(opt.informe / (name + ".csv"), data)
        stats[name] = row
        print(name, len(data), "marcas", row["difieren"], flush=True)
    ordered = [stats[key] for key in sorted(stats)]
    (opt.informe / "contraste.json").write_text(
        json.dumps(ordered, ensure_ascii=False, indent=2) + "\n", "utf8"
    )
    table(opt.informe / "resumen.csv", [{k: v for k, v in s.items() if k != "difieren"} for s in ordered])
    if opt.matriz:
        required = {
            f"{leader}-{''.join(order)}-{mode}"
            for leader in "HT"
            for order in permutations("CMO")
            for mode in ("continua", "recargas")
        }
        ensure(set(stats) == required, ("faltan rutas", sorted(required - stats.keys())))
    for key in opt.exigir or ():
        missing = {n: s["difieren"][key] for n, s in stats.items() if key in s["difieren"]}
        ensure(not missing, (key, missing))


if __name__ == "__main__":
    main()
