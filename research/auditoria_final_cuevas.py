"""Cruce de LF 39 y colores activos de las tres salas con CC.

Se parte de las marcas de partida_completa_vga.py. Para cada muestra se
leen cámara, guiones, intérprete de la paleta e imagen visible. Las
instantáneas se copian al directorio privado, nunca a los recursos.
"""

from argparse import ArgumentParser
from collections import Counter
import hashlib
import json
from pathlib import Path
from shutil import copyfile
from subprocess import run

import numpy as np
from partida_vga import Partida

GROUPS = {39: [(0, 192, 207)], 48: [(0, 163, 164)], 65: [(8, 192, 198), (9, 176, 191)]}
SLOW = (0x13, 0x14, 0x27, 0x28, 0x3B, 0x3C)
FAST = (0x13, 0x26, 0x39)


def require(ok, detail):
    if not ok:
        raise AssertionError(detail)


def restore(g, state):
    copyfile(state, g.path("inicio.estado"))
    return g.restore("inicio")


def cycles(g, limit):
    # Var 11 cambia al inicio del ciclo. El primer cuadro después del
    # cambio conserva la imagen de la última iteración completa.
    timer = g.var(11)
    row = None
    elapsed = 0
    for _ in range(limit):
        if timer != g.var(11):
            if elapsed >= 5:
                yield previous, np.asarray(g.a.rgb().convert("RGB"))[:144]
            elapsed = 0
            timer = g.var(11)
        elapsed += 1
        previous, row = row, read(g)
        g.step()


def read(g):
    a = g.actor(1)
    pc = {s[3]: s[4] for s in g.slots() if s[3] in (169, 170, 203)}
    return dict(frame=g.frame, timer=g.var(11), lf=g.lf, west=g.var(166), east=g.var(167),
                camera=g.camera, x=a["x"], y=a["y"], box=a["box"], moving=a["moving"],
                face=a["face"], pose=a["pose"], suit=a["suit"], guide=g.var(273),
                tracking=g.b(0x728C), center=g.var(2),
                target=g.var(163), level=g.var(264), slow=pc.get(169), fast=pc.get(170),
                cc=list(g.read(0x2F79, 16)), table=g.read(0x36B2 + 2 * 163, 90).hex(),
                # DD00 carga la tabla de 130 bytes. La acción de la capa 1 se conserva al girar.
                expression=g.w(0x68EE + 0x82 + 2) // 4,
                mouse=list(g.mouse), gate=pc.get(203), control=g.control[1],
                mushrooms=int(g.bit(536)) if g.lf == 65 else 0)


def cursor(row):
    lf = row["lf"]
    values = row["cc"]
    expected = GROUPS[lf]
    require([i for i, x in enumerate(values) if x] == [k for k, _, _ in expected],
            ("grupos activos", row))
    palette = np.frombuffer(bytes.fromhex(row["table"]), dtype="<u2")
    for k, lo, hi in expected:
        first = values[k]
        require(lo <= first <= hi, ("cursor", row))
        expected_colors = [lo + (first - i) % (hi - lo + 1) for i in range(lo, hi + 1)]
        require(palette[lo-163:hi-162].tolist() == expected_colors, ("índices", row))
    if lf == 65:
        # Mínimo común múltiplo de los dos intervalos.
        return next(i for i in range(112)
                    if i % 7 == values[8] - 192 and i % 16 == values[9] - 176)
    return values[0] - expected[0][1]


def parameters(row):
    pose = 0 if row["suit"] != 92 else 13 + row["guide"]
    slow = SLOW.index(row["slow"]) if row["slow"] else 0
    fast = FAST.index(row["fast"]) if row["fast"] else -1
    return [row["lf"], cursor(row), row["west"], row["east"], row["camera"],
            row["x"], row["y"], row["face"], pose, 40, -1, slow, fast]


def compare(g, exe, rows, images):
    path = g.path("pantalla.rgba")
    data = "".join(" ".join(map(str, [*r["params"], int(r.get("last_strip", False)), r["expression"]])) + "\n" for r in rows)
    run([exe, path], input=data, text=True, check=True)
    pixels = np.fromfile(path, dtype=np.uint8).reshape(len(rows), 144, 320, 4)
    for row, shot, model in zip(rows, images, pixels, strict=True):
        # El DAC VGA expone seis bits por componente. No comparar el puntero.
        b = model[:, :, [2, 1, 0]] >> 2
        x, y = row["mouse"]
        area = np.s_[max(y-10, 0):y+11, max(x-10, 0):x+11]
        b[area] = 0
        # Un cuadro de refresco puede cortar el volcado VGA entre dos
        # franjas. Guardamos el error en el centro y la desviación exacta.
        sequence = shot if isinstance(shot, list) else [shot]
        a = sequence[0] >> 2
        a[area] = 0
        if len(sequence) > 1:
            row["shift"] = 0
            row["at_timer"] = int((a != b).any(axis=2).sum())
            if row["at_timer"]:
                for dt, adjacent in zip((-1, 1, 2), sequence[1:]):
                    sample = adjacent >> 2
                    sample[area] = 0
                    if np.array_equal(sample, b):
                        a, row["shift"] = sample, dt
                        break
        row["vga"] = hashlib.sha256(a.tobytes()).hexdigest()
        row["isla"] = hashlib.sha256(b.tobytes()).hexdigest()
        mask = (a != b).any(axis=2)
        row["different"] = int(mask.sum())
        if row["different"]:
            point = np.argwhere(mask)
            row["bounds"] = [point.min(axis=0).tolist(), point.max(axis=0).tolist()]

def saves(g, path):
    import guardado_vga

    result = {}
    files = [*sorted(path.glob("cueva_*.estado"))[:1],
             *(path / f"{n}.estado" for n in ("meathook_reclutado", "isla_entrada", "isla_setas"))]
    for slot, state in enumerate(files, 3):
        restore(g, state).step(141)
        groups = GROUPS[g.lf]
        trace = []

        def observe(v):
            timer = v.var(11)
            if not trace or trace[-1][0] != timer:
                trace.append((timer, []))
            curr = [v.b(0x2F79+k) for k, _, _ in groups]
            pcs = sorted((s[3], s[4]) for s in v.slots() if s[3] in (169, 170))
            trace[-1][1].append([v.frame, timer, curr, pcs])

        observe(g)
        g.observers.append(observe)
        try:
            file = guardado_vga.grabar(g, slot)
            data = file.read_bytes()
            # 2A72..2A7B guarda los 86 bytes desde DS 2F78. Localizamos
            # el bloque por los dos vectores de límites y las velocidades.
            needle = g.read(0x2F89, 56)
            require(data.count(needle) == 1, (state, "bloque CC"))
            offset = data.index(needle) - 16
            saved = [data[offset + k] for k, _, _ in groups]
            g.step(42)
            g.wait(lambda: [g.b(0x2F79+k) for k, _, _ in groups] != saved)
            before_load = len(trace)
            guardado_vga.cargar(g, slot)
        finally:
            g.observers.remove(observe)
        groups_by_timer = trace
        trace = [frames[-2] if len(frames) > 1 else frames[0] for _, frames in groups_by_timer]
        restored = next(i for i, row in enumerate(trace)
                        if i >= before_load and ((row[1]-trace[i-1][1]) & 65535) > 32768)
        enter = next(i for i, row in enumerate(trace[:before_load]) if row[1] == trace[restored][1])
        require(saved in [sample[2] for sample in groups_by_timer[enter][1]], ("archivo F5", state, saved))
        require(trace[restored-1][2] != saved, ("sin cambio previo", state, trace[restored-1]))
        resume = [r[2:] for r in trace[enter+1:enter+13]]
        after = [r[2:] for r in trace[restored+1:restored+13]]
        require(len(resume) == 12 and resume == after, (state, "fase al volver de F5", resume, after))
        result[state.stem] = dict(offset=offset, cursor=saved, changed=trace[restored-1][2],
                                  transition=resume, reloaded=after, bytes=len(data))
        print(state.stem, "F5", saved, "12 ciclos", flush=True)
    g.path("guardados.json").write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")

def click_frames(g, x, y, limit, destination=None):
    """Una orden con el cursor situado antes de pulsar. Sin cambiar la memoria."""
    g.move(x, y).step(12)
    timer = g.var(11)
    g.wait(lambda: g.var(11) != timer)
    g.step(3)
    records, images, history = [], [], []
    timer = g.var(11)

    earlier = None

    def capture(v):
        nonlocal timer, earlier
        image = np.asarray(v.a.rgb().convert("RGB"))[:144]
        if images and len(images[-1]) in (2, 3):
            images[-1].append(image)
        if timer != v.var(11):
            if len(history) >= 3:
                row = history[-2]
                row["sample"] = v.frame
                # Var[11] puede cambiar a menos de dos cuadros del nuevo
                # cursor. Recoger la tabla ya escrita de ese mismo ciclo.
                if records and row["lf"] == 39:
                    prev = records[-1]["cc"][0]
                    expected = 192 + (prev-191) % 16
                    # La rotación puede quedar a medias al tomar la muestra.
                    # Exigir los 16 índices completos de la fase prevista.
                    for sample in (row, history[-1], read(v)):
                        if sample["cc"][0] != expected:
                            continue
                        palette = np.frombuffer(bytes.fromhex(sample["table"]), dtype="<u2")
                        if palette[29:45].tolist() != [192 + (expected-i) % 16 for i in range(16)]:
                            continue
                        if sample is not row:
                            row.update(cc=sample["cc"], table=sample["table"],
                                       cc_sample=sample["frame"])
                        break
                    else:
                        raise AssertionError(("rotación incompleta de CC", expected, row))
                records.append(row)
                images.append([image, earlier])
            history.clear()
            timer = v.var(11)
        history.append(read(v))
        earlier = image

    capture(g)
    g.observers.append(capture)
    try:
        g.click(x, y, after=0)
        start = g.frame
        while g.frame - start < limit:
            if (records and destination is not None and records[-1]["camera"] == destination
                    and len(images[-1]) == 4):
                break
            if (destination is not None and len(records) > 10
                    and all(not row["moving"] and row["camera"] == records[0]["camera"]
                            for row in records[-5:])):
                break
            g.step()
    finally:
        g.observers.remove(capture)
    while images and len(images[-1]) < 4:
        g.step()
        images[-1].append(np.asarray(g.a.rgb().convert("RGB"))[:144])
    return records, images


def animate(rows, first):
    last_face, action, age, stride = -1, 0, 0, -1
    for i, row in enumerate(rows):
        face, pose = row["face"], row["pose"]
        moving = row["moving"] != 0
        if moving:
            stride = stride+1 if face == last_face else 0
        else:
            stride = -1
        if row["suit"] != 92:
            new = 0
        elif row["lf"] == 65:
            new = 17 if moving else 14
        elif pose >= 12:
            new = pose
        elif moving or pose == 3:
            # La ranura de SC 109 puede leer la pista antes o después de LS 207.
            new = 17 if first else 12
        else:
            new = 13 + row["guide"]
        age = age+1 if (new, face) == (action, last_face) else 0
        if not i and not moving:
            age = 40
        if row["lf"] == 65 and row["suit"] == 92 and pose == 3 and not moving:
            age = -1
        action, last_face = new, face
        row["params"] = parameters(row)
        row["params"][8:11] = action, age, stride


def engine_move(exe, rows, x, height):
    r = rows[0]
    start = [r["west"], r["east"], r["x"], r["y"], r["face"], x, height]
    p = run([exe, "--movimientos"], input=" ".join(map(str, start)) + "\n",
            text=True, capture_output=True, check=True)
    model = [list(map(int, line.split())) for line in p.stdout.splitlines()]
    before = len(rows)-len(model)
    require(before >= 0 and not any(r["moving"] for r in rows[:before]), ("origen", start, before))
    for row, move in zip(rows[before:], model, strict=True):
        expected = [row[k] for k in ("x", "y", "face", "camera")]
        require(expected == move[1:5], ("paso lateral", start, move, expected))
        require(move[5] == move[6], ("zancada y traje", move))
        row["model"] = move
        row["params"][10] = move[6]
    return len(model)


def resting(g, exe, paths):
    # OC 507 y 508. En la boca de tres accesos se puede detener a
    # Guybrush de espaldas con la guía activa. Probar también el caso
    # en que se ha consultado expresamente antes de cambiar de postura.
    from ruta_vga_final import Final

    samples = []
    for path in paths:
        previous = json.loads(g.path(f"{path.name}_colores.json").read_text(encoding="utf-8"))
        unique = {r["mark"]: r for r in previous if r["lf"] == 39}
        for mark, base in unique.items():
            pos = base["x"], base["y"]
            if pos == (293, 55):
                click = 318, 53
            elif pos in ((102, 56), (484, 56)):
                click = base["x"] - base["camera"], 1
            else:
                continue
            for look in (False, True):
                restore(g, path / (mark + ".estado")).step(310)
                initial_expression = read(g)["expression"]
                if look:
                    Final(g, lambda _: None).objeto(311, "l")
                    g.step(240)
                before = read(g)
                g.click(*click, after=645)
                row, image = next(cycles(g, 80))
                require(row["lf"] == 39 and row["face"] == 3 and not row["moving"] and row["suit"] == 92,
                        ("reposo de espaldas", path, mark, look, row))
                row.update(params=parameters(row), mark=mark, path=path.name, click=click,
                           look=look, initial=before["pose"], initial_expression=initial_expression)
                require(row["expression"] == (5 if look else initial_expression), ("acción de la cara",row))
                compare(g, exe, [row], [image])
                samples.append(row)
    out = g.path("reposo.json")
    out.write_text(json.dumps(samples, ensure_ascii=False), encoding="utf-8")
    print("Espaldas", len(samples), "muestras", flush=True)
    require(not any(t["different"] for t in samples), out)


def mushrooms(g, exe, path):
    from ruta_vga_final import Final

    restore(g, path / "isla_boca.estado")
    g.world(810, 51, after=1)
    Final(g, lambda _: None).libre(65)
    a = g.actor(1)
    require((g.hero, a["face"], g.camera) == ((67, 97), 2, 0), g.status())
    rows, _ = click_frames(g, 310, 118, 950)
    first = next(i for i, row in enumerate(rows) if row["moving"])
    last = next(i for i, row in enumerate(rows) if row["mushrooms"])
    samples = rows[first:last+1]
    result = run([exe, "--setas"], text=True, capture_output=True, check=True)
    states = [list(map(int, line.split())) for line in result.stdout.splitlines()]
    errors = []
    for i, (row, t) in enumerate(zip(samples, states)):
        expected = [i, row["x"], row["y"], row["face"], row["camera"], row["tracking"],
                    not row["control"], row["gate"] == 0x6A, row["mushrooms"]]
        actual = [*t[:6], t[6] != 0, *t[8:]]
        if actual != expected:
            errors.append([expected, actual])
    output = dict(errors=errors, original=samples, engine=states)
    out = g.path("setas.json")
    out.write_text(json.dumps(output, ensure_ascii=False), encoding="utf-8")
    print("Setas", len(samples), len(states), "ciclos distintos", len(errors), flush=True)
    require(len(samples) == len(states) and not errors, (out, len(errors), errors[:2]))


def pans(g, exe, paths, both=False):
    from ruta_vga_final import Final

    summary = Counter()
    for path in paths:
        total = 0
        results = []
        for state in sorted(path.glob("cueva_*.estado")):
            restore(g, state)
            f = Final(g, lambda _: None)
            target = g.var(163)
            x, y = f.puerta(target)
            if target not in (905, 906) and 0 <= x - g.camera <= 319:
                continue
            g.step(310)
            require(g.lf == 39 and g.camera in (0, 320), state)
            slots = {s[3]: s[0] for s in g.slots() if s[3] in (109, 207)}
            first = slots[109] < slots[207]
            x = 1 if g.camera else 318
            end = 0 if g.camera else 320
            y = 53 if both else f.altura(target)
            crossed = False
            for index, height in enumerate((y, 170-y)):
                if index and both:
                    restore(g, state).step(310)
                rows, images = click_frames(g, x, height, 1300, end)
                if rows[-1]["camera"] != end:
                    if both:
                        summary["sin barrido"] += 1
                    else:
                        g.step(125)
                    continue
                crossed = True
                lefts = [row["camera"] for row in rows]
                expected = list(range(8, 321, 8)) if end else list(range(312, -1, -8))
                require(lefts[-40:] == expected, ("franjas", state, lefts))
                rows[-1]["last_strip"] = True
                animate(rows, first)
                ticks = engine_move(exe, rows, x, height)
                compare(g, exe, rows, images)
                errors = [r for r in rows if r["different"]]
                results.append(dict(mark=state.stem, target=target, input=[x, height], first=first,
                                    different=len(errors), moves=ticks, rows=rows))
                total += len(rows)
                summary[(end, first)] += 1
                if not both:
                    break
            require(crossed, ("no hay cruce", state))
        out = g.path(f"{path.name}_barridos.json")
        out.write_text(json.dumps(results, ensure_ascii=False), encoding="utf-8")
        count = sum(r["different"] for r in results)
        print(path.name, "barridos", len(results), "cuadros", total, "distintos", count, flush=True)
        require(not count, (out, count))
    print("Borde final y orden de la lectura de SC 109", dict(summary))


def hall(g, exe, path):
    result = []
    for mark, x, y in (("isla_setas", 310, 118), ("isla_setas", 7, 118),
                       ("isla_entrada", 4, 118), ("isla_entrada", 151, 122)):
        restore(g, path / f"{mark}.estado")
        g.step(180)
        rows, images = click_frames(g, x, y, 615)
        animate(rows, False)
        data = [[int(not i), r["x"], r["camera"], r["tracking"], *r["params"][-2:],
                 r["params"][1]] for i, r in enumerate(rows)]
        source = "".join(" ".join(map(str, t)) + "\n" for t in data)
        p = run([exe, "--pasillo"], input=source, text=True, capture_output=True, check=True)
        engine = [list(map(int, line.split())) for line in p.stdout.splitlines()]
        trace = []
        for i, (orig, state) in enumerate(zip(data, engine, strict=True)):
            if orig[2:] != state:
                trace.append([i, orig, state])
        compare(g, exe, rows, images)
        errors = [r for r in rows if r["different"]]
        result.append(dict(mark=mark, input=[x, y], trace=trace, different=len(errors), rows=rows))
        print(mark, x, "pasos", len(rows), "estados distintos", len(trace),
              "cuadros distintos", len(errors), flush=True)
    out = g.path("pasillo.json")
    out.write_text(json.dumps(result, ensure_ascii=False), encoding="utf-8")
    require(not any(t["trace"] or t["different"] for t in result), out)

def door_choices(g, exe, paths, report):
    # No se disparan clics nuevos. Cada cabecera de la partida íntegra
    # contiene la secuencia acumulada de entradas con su cuadro exacto.
    points = []
    for path in paths:
        snaps = []
        for state in (*path.glob("cueva_*.estado"), path / "acantilado.estado"):
            with state.open("rb") as file:
                record = json.loads(file.readline())
            snaps.append((record["frame"], state, record["events"]))
        _, _, final = sorted(snaps)[-1]
        rows = json.loads((report / f"{path.name}_colores.json").read_text(encoding="utf-8"))
        marks = {r["mark"]: r for r in rows if r["lf"] == 39}
        for frame, state, events in sorted(snaps)[:-1]:
            row = marks[state.stem]
            data = state.with_suffix(".ds").read_bytes()
            target = int.from_bytes(data[0x7730+2*163:0x7732+2*163], "little")
            require(target == row["target"], ("destino al esperar", path, state))
            require(final[:len(events)] == events, ("historial", path, state))
            following = next(t for t, _, _ in sorted(snaps) if t > frame)
            clicks = [[e["frame"], e["world_x"], e["y"]] for e in final[len(events):]
                      if e["type"] == "click" and e["frame"] < following]
            require(clicks, ("sin pulsación", path, state))
            label = [row[k] for k in ("west", "east", "camera", "x", "y", "target")]
            points.append(dict(path=path.name, mark=state.stem, frame=frame, guide=row["guide"],
                               state=label, clicks=clicks, next=following))
    source = "".join(" ".join(map(str, p["state"])) + "\n" for p in points)
    p = run([exe, "--puertas"], input=source, text=True, capture_output=True, check=True)
    for point, line in zip(points, p.stdout.splitlines(), strict=True):
        point["engine"] = list(map(int, line.split()))
        require(point["guide"] == point["engine"][0] and point["engine"][2] == 1,
                ("rumbo o acceso", point))
    # En los cruces con dos pasillos, también se puede cambiar de altura.
    # Probar ambos desde la misma instantánea si el jugador eligió el otro.
    routes = {path.name: path for path in paths}
    alternatives = 0
    for point in points:
        if point["engine"][1] != 905 or point["clicks"][-1][2] != 117:
            continue
        tests = []
        for y in (53, 117):
            restore(g, routes[point["path"]] / (point["mark"] + ".estado"))
            g.step(max(0, point["clicks"][-1][0] - g.frame - 5))
            left, goal, level = g.camera, g.var(163), g.var(264)
            g.click(1 if left else 318, y, after=950)
            result = [y, g.camera, *g.hero, g.var(163), g.var(264)]
            require((g.camera, g.var(163), g.var(264)) == (320-left, goal, level),
                    ("pasillo alternativo", point, result))
            tests.append(result)
        point["alternatives"] = tests
        alternatives += 1
    out = report / "puertas.json"
    out.write_text(json.dumps(points, ensure_ascii=False), encoding="utf-8")
    print("Pistas", len(points), "clics", sum(len(t["clicks"]) for t in points),
          "pasos dobles", alternatives, flush=True)

def pictures(g, exe, paths):
    total = Counter()
    guides = Counter()
    pairs = set()
    for path in paths:
        files = sorted(path.glob("cueva_*.estado"))
        files += [state for name in ("meathook_reclutado", "isla_entrada", "isla_setas")
                  if (state := path / (name + ".estado")).is_file()]
        require(files, ("sin estados", path))
        rows, images = [], []
        for state in files:
            restore(g, state)
            g.wait(lambda: (g.lf != 39 or g.var(273) < 4)
                   and not g.actor(1)["moving"] and not g.var(3), 5000, 3).step(125)
            # LS 212 puede iniciar el primer comentario después de decidir la pista.
            g.wait(lambda: not g.var(3) and g.actor(1)["pose"] != 4, 5000, 3).step(18)
            period = {39: 16, 48: 2, 65: 112}[g.lf]
            for i, (row, image) in enumerate(cycles(g, 9 * period + 20)):
                row["mark"] = state.stem
                args = row["params"] = parameters(row)
                if i == 0:
                    if row["lf"] == 39:
                        guides[row["guide"]] += 1
                        pairs.add((row["west"], row["east"]))
                    start = args
                else:
                    require(args[1] == (start[1] + i) % period, ("periodo CC", row))
                    if row["lf"] != 48:
                        require(args[-2] == (start[-2] + i) % 6, ("SC 169", row))
                        expected = -1 if start[-1] < 0 else (start[-1] + i) % 3
                        require(args[-1] == expected, ("SC 170", row))
                rows.append(row)
                images.append(image)
                if i + 1 == period:
                    break
            require(i + 1 == period, ("faltan muestras", state))
        compare(g, exe, rows, images)
        total.update(r["lf"] for r in rows)
        out = g.path(f"{path.name}_colores.json")
        out.write_text(json.dumps(rows, ensure_ascii=False), encoding="utf-8")
        errors = [r for r in rows if r["different"]]
        print(path.name, "cuadros", len(rows), "distintos", len(errors), flush=True)
        require(not errors, (out, len(errors), errors[:1]))
    print("Ciclos por sala", dict(total), "indicaciones", dict(guides), "parejas", len(pairs))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("motor")
    parser.add_argument("partida", type=Path)
    parser.add_argument("--ambas", action="store_true", help="Probar las dos alturas del barrido desde el mismo estado")
    parser.add_argument("--todas", action="store_true", help="Leer cada subcarpeta con créditos completos")
    parser.add_argument("--salida", type=Path, default=Path("build/privado/auditoria_cuevas"))
    parser.add_argument("--casos", nargs="+", choices=("reposo", "colores", "guardados", "barridos", "pasillo", "puertas", "setas"),
                        default=("colores", "guardados", "barridos", "pasillo", "puertas", "setas"))
    args = parser.parse_args()
    paths = ([args.partida] if not args.todas else
             sorted(d for d in args.partida.iterdir() if (d / "creditos.estado").is_file()))
    require(paths, ("sin partidas", args.partida))
    args.salida.mkdir(parents=True, exist_ok=True)
    with Partida(out=args.salida) as game:
        if "colores" in args.casos:
            pictures(game, args.motor, paths)
        if "puertas" in args.casos:
            door_choices(game, args.motor, paths, args.salida)
        if "guardados" in args.casos:
            saves(game, paths[0])
        if "barridos" in args.casos:
            pans(game, args.motor, paths, args.ambas)
        if "reposo" in args.casos:
            resting(game, args.motor, paths)
        if "setas" in args.casos:
            mushrooms(game, args.motor, paths[0])
        if "pasillo" in args.casos:
            hall(game, args.motor, paths[0])


if __name__ == "__main__":
    main()
