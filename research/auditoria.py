"""Matriz finita de la auditoría VGA y validación de evidencias."""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
F = ROOT / "research/fidelidad"
MATRIX = ROOT / "FIDELITY.md"
BASE = "1.3.16"
OLD = frozenset(
    map(
        int,
        [
            "29",
            "33",
            "43",
            "57",
            "61",
            "99",
            "101",
            "117",
            "121",
            "149",
            "159",
            "161",
            "163",
            "171",
            "177",
            "179",
            "23",
            "41",
            "67",
            "75",
            "77",
            "89",
            "91",
            "93",
            "127",
            "129",
            "131",
            "137",
            "139",
            "143",
            "145",
            "153",
            "155",
            "173",
            "183",
            "189",
            "51",
            "71",
            "73",
            "105",
            "133",
            "135",
            "165",
            "187",
            "198",
            "201",
            "31",
            "45",
            "47",
            "55",
            "63",
            "79",
            "81",
            "85",
            "87",
            "107",
            "109",
            "113",
            "147",
            "157",
            "199",
            "27",
            "37",
            "39",
            "65",
            "69",
            "95",
            "97",
            "103",
            "123",
            "151",
            "167",
            "169",
            "185",
            "191",
            "197",
            "200",
            "202",
        ],
    )
)
OTHER = {59, 115, 119, 141, 53, 35, 49, 83, 195, 125, 175, 193}
STATES = {
    "P": "Pendiente",
    "I": "En investigación",
    "V": "Comparada y coincidente",
    "D": "Discrepancia detectada",
    "C": "Corregida y verificada contra el original",
    "B": "Bloqueada por una limitación técnica",
}
DONE = {"V", "C"}


def require(ok, detail):
    if not ok:
        raise ValueError(detail)


def read(path):
    def unique(pairs):
        result = {}
        for k, v in pairs:
            require(k not in result, ("Clave repetida", k))
            result[k] = v
        return result

    return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique)


def plan():
    groups = {}
    rows = {}
    old = set()
    roadmap = (ROOT / "ROADMAP.md").read_text(encoding="utf-8")
    for title, body in re.findall(r"^## (.+?)\n(.*?)(?=^## |\Z)", roadmap, re.MULTILINE | re.DOTALL):
        if title == "Otras entradas del plan histórico":
            break
        group = []
        for ident, subject, previous in re.findall(
            r"^\| R(\d+) \| (.*?) \| (.*) \|$", body, re.MULTILINE
        ):
            n = int(ident)
            require(n not in rows, ("Duplicado", n))
            links = []
            for text, path, anchor in re.findall(
                r"\[([^]]+)\]\((research/fidelidad/cierre-[a-z]+\.md)#r(\d+)\)", previous
            ):
                source = (ROOT / path).read_text(encoding="utf-8")
                require(anchor == ident and re.search(rf"^## R{ident}\s*$", source, re.MULTILINE), path)
                links.append(f"[{Path(path).stem[7:]}]({path}#r{ident})")
                if "limitación" in text.lower():
                    old.add(n)
            require(links, ident)
            rows[n] = (subject, links)
            group.append(n)
        if group:
            groups[title] = group
    require(
        old == OLD and set(rows) == OLD | OTHER and len(groups) == 5,
        "Revisar el catálogo inicial de 90 entradas y 78 limitaciones",
    )
    return groups, rows


def baseline():
    native = read(F / f"rutas-{BASE}.json")
    orders = read(F / f"tripulaciones-{BASE}.json")
    require(native["web_compared"] and orders["web_compared"], "Falta el cotejo interno web")
    places = {int(k): v for k, v in native["locations"].items()}
    require(len(places) == 87 and len(set(places.values())) == 87, "Censo de ubicaciones")
    visits = Counter(room for route in native["routes"].values() for _, room in route)
    require(set(visits) == set(places), "Faltan visitas en el censo")
    routes = {}
    for order, data in orders["orders"].items():
        require(sorted(order) == list("CMO"), order)
        for end, label in (("Herman", "H"), ("la tripulación", "T")):
            saved = data["saves"][end]
            require(
                "".join(item[1] for item in saved) == order and all(item[3] == 1 for item in saved), saved
            )
            for mode in ("continua", "recargas"):
                routes[f"{label}-{order}-{mode}"] = (end, order, mode)
    require(len(routes) == 24, "Se esperaban dos salidas, seis órdenes y dos modos")
    return places, visits, routes


def validate(data, ids):
    require(set(data) == {"casos", "fallos", "internas"}, "Secciones desconocidas")
    cases = data["casos"]
    for key, case in cases.items():
        state = case["estado"]
        require(key in ids and state in STATES, key)
        if state in DONE:
            require(
                case.get("original") and case.get("motor") and case.get("medida"),
                f"Falta un contraste en {key}",
            )
            require(case["original"] != case["motor"] or case.get("pareada"), f"Misma fuente en {key}")
        if state == "C":
            require(case.get("regresion"), key)
        if state == "B":
            require(case.get("motivo"), key)
        for item in ("original", "motor", "regresion", "nota"):
            if item in case:
                f = (ROOT / case[item].partition("#")[0]).resolve()
                require(
                    ROOT in f.parents and f.is_file() and "build" not in f.relative_to(ROOT).parts,
                    (key, item),
                )
    for key, failure in data["fallos"].items():
        require(re.fullmatch("D[0-9]{3}", key) and failure["casos"], key)
        require(failure["estado"] in {"D", "C"}, key)
        for row in failure["casos"]:
            require(row in ids, (key, row))
            if failure["estado"] == "D":
                require(cases.get(row, {}).get("estado") not in DONE, (key, row))
        if failure["estado"] == "C":
            require(
                all(
                    failure.get(field) and (ROOT / failure[field].split("#")[0]).is_file()
                    for field in ("comparacion", "regresion")
                ),
                (key, "Faltan pruebas"),
            )
    for key, evidence in data["internas"].items():
        require(key in ids and (ROOT / evidence).is_file(), key)


def recorded(routes, places):
    """Los cierres se deciden por fila. Estas cuentas describen las mediciones parciales."""
    def rows(base, key):
        with (F / base).open(encoding="utf-8", newline="") as file:
            table = list(csv.DictReader(file))
        by_id = {r[key]: r for r in table}
        require(table and len(table) == len(by_id), f"Filas repetidas en {base}")
        return by_id

    pairs = rows("parejas-1.3.16.csv", "ruta")
    images = rows("imagenes-1.3.16.csv", "sala")
    require(set(pairs) == set(routes), "La medición no cubre las 24 rutas")
    require(set(map(int, images)) <= set(places), "Ubicación de imagen desconocida")
    count = 0
    for name, row in pairs.items():
        n = int(row["comparaciones"])
        require(n > 0 and n <= int(row["imagenes"]), name)
        require(int(row["cargas"]) == (3 if name.endswith("-recargas") else 0), name)
        require(all(int(row[key]) == n for key in ("sala", "saldo", "equipo", "orden")), (name, "orden de objetos y ruta"))
        for signature in ("original_sha256", "isla_sha256"):
            require(re.fullmatch(r"[a-f0-9]{64}", row[signature]), (name, signature))
        for key in ("capturas_verificadas", "reproducida"):
            require(row[key] == "True", (name, key))
        for key in ("sala", "saldo", "equipo", "mochila", "orden", "posicion"):
            require(0 <= int(row[key]) <= n, (name, key))
        count += n
    for k, row in images.items():
        n = int(row["parejas"])
        require(0 < int(row["marcas"]) <= n and 0 <= int(row["misma_vista"]) <= n, k)
        for key in ("escena_identica", "panel_identico"):
            require(0 <= int(row["cuadro_identico"]) <= int(row[key]) <= n, k)
        for name, maximum in (("escena", 46080), ("panel", 17920)):
            require(0 <= int(row[name + "_min"]) <= float(row[name + "_mediana"]) <= int(row[name + "_max"]) <= maximum, k)
    require(sum(int(r["parejas"]) for r in images.values()) == count, "Descuadre entre pruebas y cuadros")
    require(sum(int(r["misma_vista"]) for r in images.values()) == sum(int(r["posicion"]) for r in pairs.values()),
            "Las dos pruebas no usan el mismo criterio de posición")
    return pairs, images, count


def make():
    groups, rows = plan()
    places, visits, routes = baseline()
    pairs, images, count = recorded(routes, places)
    data = read(F / "vga-registro.json")
    cases, bugs = data["casos"], data["fallos"]
    rids = {f"R{n}" for n in rows}
    lids = {f"L{n}" for n in places}
    ids = rids | lids | set(routes)
    validate(data, ids)

    def state(key):
        if any(key in f["casos"] and f["estado"] == "D" for f in bugs.values()):
            return "D"
        return cases.get(key, {}).get("estado", "P")

    def label(key):
        case = cases.get(key, {})
        status = STATES[state(key)]
        note = case.get("nota", case.get("original"))
        if note:
            status = f"[{status}]({note})"
        if case.get("motivo"):
            status += " · " + case["motivo"]
        return status

    def pct(n, m):
        return f"{100 * n / m:.2f}".replace(".", ",") + " %"

    counts = Counter(state(key) for key in ids)
    closed = sum(counts[k] for k in DONE)
    verified = sum(state(k) in DONE for k in lids)
    finished = sum(state(k) in DONE for k in routes)
    fixes = sum(f["estado"] == "C" for f in bugs.values())
    lines = [
        "# Auditoría de fidelidad del modo VGA",
        "",
        f"**Contraste directo completado** · {closed}/{len(ids)} ({pct(closed, len(ids))}). Quedan {len(ids) - closed} comprobaciones. Se han verificado por completo {verified}/87 ubicaciones y {finished}/24 partidas pareadas.",
        "",
        f"**Cobertura funcional de referencia** · Las [partidas nativas y web de {BASE}](research/fidelidad/rutas-{BASE}.json) visitan {len(visits)}/87 ubicaciones ({pct(len(visits), 87)}). Hay [12 recorridos con 36 recargas internas](research/fidelidad/tripulaciones-{BASE}.json). La cobertura de escenas mide visitas. El porcentaje de contraste directo mide filas cerradas.",
        "",
        f"**Medición directa de 1.3.16** · Las [24 parejas](research/fidelidad/parejas-1.3.16.csv) llegan a los créditos. En los {count} puntos coinciden la sala lógica, los doblones, los reclutas y todo el inventario en orden. En {sum(int(r['posicion']) for r in pairs.values())} coinciden también la posición, la orientación y la cámara. "
        f"El [análisis visual](research/fidelidad/imagenes-1.3.16.csv) contiene {len(images)}/87 ubicaciones y {sum(int(r['cuadro_identico']) for r in images.values())} fotogramas idénticos de pantalla completa, incluido el puntero. "
        "Cada ubicación puede tener otras pruebas específicas. [Método y límites](research/fidelidad/partidas-completas-vga.md#cruce-de-1316).",
        "",
        f"**Discrepancias de esta auditoría** · {len(bugs)} detectadas, {fixes} corregidas y contrastadas, {len(bugs) - fixes} abiertas. El inventario recupera las 78 entradas con limitaciones de [ROADMAP.md](ROADMAP.md). Siguen abiertas {sum(state('R' + str(i)) not in DONE for i in OLD)} de esas 78.",
        "",
        "Cada fila tiene un alcance concreto. Se conservan las 90 fichas del plan, las 87 ubicaciones lógicas y las 24 combinaciones de partida. Las mediciones parciales figuran en sus notas. Toda limitación mantiene abierta la fila correspondiente, incluso cuando el resto de los ensayos coincida. Las incidencias pueden afectar a varias filas y se cuentan una sola vez.",
        "",
        "| Estado | Comprobaciones |",
        "|---|---:|",
        *[f"| {v} | {counts[k]} |" for k, v in STATES.items()],
        "",
        "## Discrepancias",
        "",
        "| ID | Afecta a | Observación | Estado |",
        "|---|---|---|---|",
    ]
    for key, item in bugs.items():
        note = item["observacion"]
        if item.get("comparacion"):
            note = f"[{note}]({item['comparacion']})"
        lines.append(f"| {key} | {', '.join(item['casos'])} | {note} | {STATES[item['estado']]} |")
    lines += [
        "",
        "## Registro del plan",
        "",
        "Los enlaces remiten a las mediciones previas. En las fichas se distinguen los datos de discos, las ejecuciones de rutinas originales bajo condiciones fijadas y las comprobaciones del motor. El alcance de una prueba de rutina se limita a las entradas y salidas observadas. Para verificar un juego completo se exige ejecución de ambos programas. R181 se conserva por la parte de [créditos](research/fidelidad/cierre-final.md#r181) en R133. Quedan fuera el editor, la distribución y el inventario de depuración.",
        "",
    ]
    for title, group in groups.items():
        lines += [
            f"### {title}",
            "",
            "| ID | Comprobación | Límite previo | Fichas | Estado actual |",
            "|---|---|---|---|---|",
        ]
        for n in group:
            title, links = rows[n]
            lines.append(
                f"| R{n} | {title} | {'Sí' if n in OLD else '—'} | {', '.join(links)} | {label('R' + str(n))} |"
            )
        lines += [""]
    lines += [
        "## Matriz de ubicaciones",
        "",
        "Se usan los identificadores de Location. La misma sala de datos puede tener entradas, objetos y guiones distintos. Las visitas corresponden a los dos recorridos base. Cada ubicación exige cotejar la entrada, los cambios y la salida, con fondos y paletas, máscaras y objetos, personajes, animaciones, cámara, voces de sonido, diálogos, acciones, inventario, guardado y tiempos que correspondan. También cuentan los primeros planos, transiciones y escenas intermedias de sus guiones.",
        "",
        "Las columnas de imágenes dan los pares de capturas disponibles y los que tienen el mismo pie, orientación, cámara y sala en la matriz de 1.3.16. Un cero solo se refiere a esta serie.",
        "",
        "| ID | Ubicación | Visitas internas | Imágenes | Misma vista | Contraste directo |",
        "|---|---|---:|---:|---:|---|",
    ]
    for n, name in sorted(places.items()):
        row = images.get(str(n), {})
        lines.append(f"| L{n} | {name} | {visits[n]} | {row.get('parejas', 0)} | {row.get('misma_vista', 0)} | {label('L' + str(n))} |")
    lines += [
        "",
        "## Partidas de principio a créditos",
        "",
        "C representa a Carla, M a Meathook y O a Otis. Se conservan los dos órdenes de las pruebas de la primera parte de las rutas del motor. Cada recorrido requiere marcas equivalentes de sala, puzles, inventario, final, créditos, tiempos acumulados y azar. Una instantánea del emulador solo facilita la repetición. Para las recargas hay que usar la función de guardado de cada juego.",
        "",
        "Se cuentan marcas, inventarios idénticos en cantidad y orden, y posiciones con orientación y cámara coincidentes. Se muestra la serie de 1.3.16.",
        "",
        "| ID | Salida | Reclutamiento | Partida | Marcas | Inventarios | Posiciones | Contraste directo |",
        "|---|---|---|---|---:|---:|---:|---|",
    ]
    for key, (end, order, mode) in sorted(routes.items()):
        row = pairs[key]
        lines.append(f"| {key} | {end} | {order} | {mode} | {row['comparaciones']} | {row['orden']} | {row['posicion']} | {label(key)} |")
    lines += [
        "",
        "## Reproducción",
        "",
        "El [protocolo](research/fidelidad/partidas-vga.md) explica qué se lee en la copia y cómo repetir la ruta. Actualizar el [registro](research/fidelidad/vga-registro.json) y ejecutar `python -B research/auditoria.py`. Añadir `--check` para comprobar el informe sin escribirlo.",
        "",
    ]
    return "\n".join(lines)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    doc = make()
    if args.check:
        require(MATRIX.read_text(encoding="utf-8") == doc, "FIDELITY.md no está actualizado")
    else:
        MATRIX.write_text(doc, encoding="utf-8", newline="\n")
    print(doc.splitlines()[2])
