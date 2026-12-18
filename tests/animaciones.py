"""Prueba la edición HTTP y la exportación de un traje en una copia temporal."""
import hashlib
import json
import re
import shutil
import subprocess
import sys
import tempfile
import threading
from copy import deepcopy
from http.client import HTTPConnection
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


def request(server, path, body=None, status=200, origin=None):
    client = HTTPConnection("127.0.0.1", server.server_port, timeout=10)
    try:
        if body is None:
            client.request("GET", path)
        else:
            client.request("POST", path, json.dumps(body).encode(), {
                "Content-Type": "application/json", "Origin": origin or server.origin})
        response = client.getresponse()
        raw = response.read()
        assert response.status == status, (path, body, response.status, raw[:200])
        if status != 200:
            return
        if path.endswith(".png"):
            assert response.headers.get_content_type() == "image/png"
            return raw
        assert response.headers.get_content_type() == "application/json"
        return json.loads(raw)
    finally:
        client.close()


def exercise(server, temp):
    animations = temp / "assets/animations"
    sprites = temp / "assets/sprites"
    copies = temp / "copies"
    path = animations / "0075.json"
    original = path.read_bytes()
    revision = hashlib.sha256(original).hexdigest()
    data = json.loads(original)
    sprite = (sprites / "0075.png").read_bytes()
    ids = request(server, "/animations")
    assert ids == sorted(set(ids)) and "0075" in ids
    assert all(re.fullmatch(r"[0-9]{4}", key) and (animations / f"{key}.json").is_file()
               and (sprites / f"{key}.png").is_file() for key in ids)
    assert request(server, "/animation/0075") == {"revision": revision, "data": data}
    assert request(server, "/sprite/0075.png") == sprite
    for url in ("/animation/9999", "/animation/75", "/sprite/9999.png"):
        request(server, url, status=404)

    frames = [12, 8, 8, 7, 10, 11, 9]
    offsets = [{"frame": 7, "x": -17, "y": -42}, {"frame": 8, "x": 3, "y": -51}]
    edit = dict(id="0075", revision=revision, action="8", layer="0",
                frames=frames, loop=False, offsets=offsets)
    size = len(data["frames"])
    url = "/save-animation"
    request(server, url, edit, 403, origin="http://localhost.invalid")
    for invalid in (
        dict(id=75), dict(id="9999"), dict(action=8), dict(action="9999"),
        dict(layer=0), dict(layer="99"), dict(action="6", layer="1"),
        dict(loop=1), dict(frames=[]), dict(frames=[0]*513), dict(frames="7"),
        dict(frames=[-1]), dict(frames=[size]), dict(frames=[True]), dict(frames=[1.5]),
        dict(frames=["resume"]), dict(layer="1", frames=[7]), dict(layer="1", frames=["pause"]),
        dict(offsets={}), dict(offsets=offsets*2), dict(offsets=[{"frame": 7, "x": 1}]),
        dict(offsets=[dict(offsets[0], frame=size)]), dict(offsets=[dict(offsets[0], frame=-1)]),
        dict(offsets=[dict(offsets[0], frame=False)]), dict(offsets=[dict(offsets[0], x=1025)]),
        dict(offsets=[dict(offsets[0], y=-1025)]), dict(offsets=[dict(offsets[0], x=True)]),
        dict(offsets=[dict(offsets[0], y=0.5)]),
    ):
        request(server, url, dict(edit, **invalid), 400)
    assert path.read_bytes() == original and not list(copies.glob("*.json"))

    expected = deepcopy(data)
    expected["actions"]["8"]["0"] = {"frames": frames, "loop": False}
    for offset in offsets:
        expected["frames"][offset["frame"]].update(x=offset["x"], y=offset["y"])
    saved = request(server, url, edit)
    updated = path.read_bytes()
    digest = hashlib.sha256(updated).hexdigest()
    backup = copies / f"animacion-0075-{revision}.json"
    assert digest != revision and json.loads(updated) == expected
    assert saved == {"revision": digest, "data": expected}
    assert backup.read_bytes() == original
    request(server, url, dict(edit, frames=[7]), 409)
    assert path.read_bytes() == updated and request(server, "/animation/0075") == saved
    assert list(copies.glob("*.json")) == [backup] and backup.read_bytes() == original

    # Insertar pasos alrededor de un comando sin reenviar las celdas compartidas.
    second = dict(edit, revision=digest, layer="1", frames=[7, "resume", 8], loop=True, offsets=[])
    expected["actions"]["8"]["1"]["frames"] = second["frames"]
    saved = request(server, url, second)
    latest = path.read_bytes()
    assert saved == {"revision": hashlib.sha256(latest).hexdigest(), "data": expected}
    assert json.loads(latest) == expected
    assert (copies / f"animacion-0075-{digest}.json").read_bytes() == updated
    assert backup.read_bytes() == original
    assert (sprites / "0075.png").read_bytes() == sprite
    return expected


def create_tracks(server, temp, data):
    path = temp / "assets/animations/0075.json"
    original = path.read_bytes()
    revision = hashlib.sha256(original).hexdigest()
    url = "/create-track"
    create = dict(id="0075", revision=revision, action="161", layer="0", frame=7)
    request(server, url, create, 403, origin="http://localhost.invalid")
    for bad in (
        dict(action="3"), dict(action=4), dict(action="0161"), dict(action="1024"),
        dict(action="１２"), dict(action="-4"), dict(layer=0), dict(layer="00"),
        dict(layer="16"), dict(layer="-1"), dict(frame=False), dict(frame=-1),
        dict(frame=len(data["frames"])), dict(frame="0"), dict(action="4", layer="0"),
        dict(action="6", layer="1"),  # Pista nula, reservada por el traje.
    ):
        request(server, url, dict(create, **bad), 400)
    assert path.read_bytes() == original
    for action, layer, frame in [("161", "0", 7), ("4", "15", 0), ("1023", "1", len(data["frames"])-1)]:
        before = path.read_bytes()
        change = dict(create, revision=revision, action=action, layer=layer, frame=frame)
        saved = request(server, url, change)
        data["actions"].setdefault(action, {})[layer] = {"frames": [frame], "loop": True}
        assert (temp / "copies" / f"animacion-0075-{revision}.json").read_bytes() == before
        revision = hashlib.sha256(path.read_bytes()).hexdigest()
        assert saved == {"revision": revision, "data": data}
        assert request(server, "/animation/0075") == saved
        request(server, url, change, 409)
        request(server, url, dict(change, revision=revision), 400)


def check_dialogues(server, change):
    actor = change["actors"][0]
    choice = dict(question="¿Dónde estamos?", answer="En la isla.")
    dialogue = dict(name="Lina", greeting="¡Hola, viajero!", choices=[
        choice, dict(question="¿Qué hora es?", answer="Es mediodía.")])

    def reject(value):
        body = dict(change, actors=[actor, dict(actor, dialogue=value)])
        request(server, "/save-actors", body, 400)

    for bad in (None, [], {}, dict(dialogue, extra=True), dict(dialogue, choices={}),
                dict(name="Lina", greeting="¡Hola!"), dict(dialogue, choices=[choice]*25)):
        reject(bad)
    for bad in (None, "texto", {"question": "¿Qué?"}, dict(choice, extra=True)):
        reject(dict(dialogue, choices=[choice, bad]))
    for bad in (None, False, 2, [], "Faro", "1faro", "_faro", "a-b", "a"*25):
        for field in ("topic", "nextTopic"):
            reject(dict(dialogue, choices=[choice, dict(choice, **{field: bad})]))
    for choices in (
        [choice, dict(choice, topic="")],
        [dict(choice, topic="faro", nextTopic="fin")],
        [dict(choice, nextTopic="fin"), dict(choice, topic="fin")],
        [dict(choice, nextTopic="ausente")],
        [choice, dict(choice, topic="aislado")],
        [choice, dict(choice, topic="a", nextTopic="b"), dict(choice, topic="b", nextTopic="a")],
    ):
        reject(dict(dialogue, choices=choices))
    for field, limit in (("name", 30), ("greeting", 240), ("question", 42), ("answer", 240)):
        for value in (None, 42, "", "   ", "dos\nlíneas", "con\ttabulador", "a\x00b", "ñ"*(limit+1)):
            if field in choice:
                reject(dict(dialogue, choices=[dict(choice, **{field: value})]))
            else:
                reject(dict(dialogue, **{field: value}))
    return dialogue


def save_actors(server, temp):
    base = request(server, "/room/0038")
    url = "/save-actors"
    request(server, url, dict(room="0038", revision=base["revision"], actors=[]), 400)
    result = request(server, "/create-room", dict(room="0038", revision=base["revision"], title="Escenario"))
    room = result["id"]
    path = temp / "game/rooms" / f"{room}.json"
    original = path.read_bytes()
    revision = hashlib.sha256(original).hexdigest()
    scene = json.loads(original)
    assert scene["actors"] == []
    width, height = scene["width"], scene["height"]
    actor = dict(costume="0075", action="161", x=160, y=120)
    change = dict(room=room, revision=revision, actors=[actor])
    request(server, url, change, 403, origin="http://localhost.invalid")
    for bad in (None, {}, [actor]*33, [None], [dict(actor, name="Herman")], [{"costume": "0075"}]):
        request(server, url, dict(change, actors=bad), 400)
    for bad in (
        dict(costume=75), dict(costume="75"), dict(costume="9999"), dict(action=161),
        dict(action="0161"), dict(action="999"), dict(action="1024"), dict(costume="0015", action="2"),
        dict(costume="0002", action="27"),  # Todas las capas son nulas.
        dict(costume="0006", action="34"),  # Solo contiene el comando counter.
        dict(x=True), dict(y=1.5), dict(x=-1), dict(y=-1), dict(x=width), dict(y=height),
    ):
        request(server, url, dict(change, actors=[actor, dict(actor, **bad)]), 400)
    dialogue = check_dialogues(server, change)
    assert path.read_bytes() == original and not list((temp / "copies").glob("sala-*.json"))
    actors = [dict(actor, dialogue=dialogue),
              dict(actor, x=0, y=0, action="1023", dialogue=dict(name="Sol", greeting="¡Hola!", choices=[])),
              dict(actor, x=width-1, y=height-1, action="4")]
    saved = request(server, url, dict(change, actors=actors))
    digest = hashlib.sha256(path.read_bytes()).hexdigest()
    assert saved == {"revision": digest, "actors": actors}
    assert (temp / "copies" / f"sala-{room}-{revision}.json").read_bytes() == original
    request(server, url, change, 409)
    assert request(server, f"/room/{room}") == {"revision": digest, "room": dict(scene, actors=actors)}
    copy = request(server, "/create-room", dict(room=room, revision=digest, title="Copia"))
    clone = request(server, "/room/" + copy["id"])
    assert clone["room"]["actors"] == []
    assert json.loads(path.read_bytes())["actors"] == actors
    maximum = dict(name="Ñ"*30, greeting="á"*240, choices=[dict(question="¿"*42, answer="ó"*240)]*24)
    maximum["choices"][0] = dict(maximum["choices"][0], nextTopic="a"*24)
    maximum["choices"][-1] = dict(maximum["choices"][-1], topic="a"*24, nextTopic="inicio")
    minimum = dict(name="A", greeting="B", choices=[dict(question="C", answer="D")])
    cast = [dict(actor, dialogue=maximum), dict(actor, dialogue=minimum)] + [actor]*30
    many = request(server, url, dict(room=copy["id"], revision=clone["revision"], actors=cast))
    assert many["actors"] == cast
    bulk = dict(room=copy["id"], revision=many["revision"], actors=[dict(actor, dialogue=maximum)]*32)
    assert len(json.dumps(bulk,ensure_ascii=False).encode())>256000
    full = request(server, url, bulk)
    assert full["actors"] == bulk["actors"]
    cleared = request(server, url, dict(room=copy["id"], revision=full["revision"], actors=[]))
    assert cleared["actors"] == [] and request(server, "/room/" + copy["id"])["room"]["actors"] == []

    # La conversación de Copia desbloquea el cofre. Abrirlo habilita la
    # primera pregunta, que permanece oculta al comienzo de la prueba F7.
    questions = [
        dict(question="¿Cierras el cofre?", answer="Cerrado.",
             rule=dict(required="abierta", expected=True, change="abierta", value=False,
                       mode="any", extra=[dict(required="permiso", expected=True)])),
        dict(question="¿Me das la llave?", answer="Aquí tienes.",
             rule=dict(required="llave", expected=False, change="llave", value=True)),
        dict(question="¿Una pista?", answer="Mira en el cofre.",
             rule=dict(required="pista", expected=False, change="pista", value=True)),
    ]
    keeper = dict(actor, dialogue=dict(name="Vera", greeting="¿Qué necesitas?", choices=questions))
    branches = [
        dict(question="¿Y el faro?", answer="Hablemos del faro.", nextTopic="faro"),
        dict(question="¿Hay barcos?", answer="Uno."),
        dict(question="¿Queda lejos?", answer="Está cerca.", topic="inicio"),
        dict(question="¿Tienes la llave?", answer="Tómala.", nextTopic="faro",
             rule=dict(required="llave", expected=False, change="llave", value=True)),
        dict(question="¿Otro consejo?", answer="Mira arriba.", nextTopic="",
             rule=dict(required="pista", expected=False, change="pista", value=True)),
        dict(question="Volvamos.", answer="Vale.", topic="faro", nextTopic="inicio"),
        dict(question="Aquí está la llave.", answer="Adiós.", topic="faro", nextTopic="fin",
             rule=dict(required="llave", expected=True, change="llave", value=False)),
    ]
    guide = dict(actor, x=0, y=0, dialogue=dict(name="Leo", greeting="Hola.", choices=branches))
    saved = request(server, url, dict(room=copy["id"], revision=cleared["revision"], actors=[keeper, guide]))
    assert saved["actors"] == [keeper, guide]
    request(server, "/save-room", dict(room=copy["id"], revision=saved["revision"], id=496,
            title="Cofre", coords=[272, 0, 48, 112, 241, 106, 1], interactAtDistance=True,
            rule=dict(required="llave", expected=True, change="abierta", value=True,
                      mode="all", extra=[dict(required="pista", expected=True),
                                         dict(required="sellado", expected=False)],
                      blocked="Falta un requisito", success="Cofre abierto")))


def check_cpp(temp, data):
    header = temp / "recursos.hpp"
    subprocess.run([sys.executable, "-B", "tools/recursos.py", str(header)], cwd=temp, check=True)
    with header.open(encoding="utf8") as file:
        for line in file:
            if line.startswith("inline const Costume castaway{castawaySheet,"):
                break
        else:
            raise AssertionError("Falta el traje 0075 en recursos.hpp")
        # Comprobar la posición de cada celda dentro del traje, no solo su presencia.
        cells = [tuple(map(int, row.split(","))) for row in re.findall(r"\{([^{}]+)\}", next(file))]
        # Los dos últimos campos opcionales de Cell se inicializan en cero.
        assert all(len(row) in (6, 8) for row in cells)
        expanded = [row if len(row) == 8 else row + (0, 0) for row in cells]
        assert expanded == [tuple(cell[k] for k in ("u", "v", "w", "h", "x", "y", "dx", "dy"))
                            for cell in data["frames"]]
        found = set()
        for line in file:
            if line.strip() == "}};":
                break
            if line.strip() == "{8,{":
                assert next(file).strip() == "{0,0,{12,8,8,7,10,11,9}},"
                assert next(file).strip() == "{1,1,{7,-2,8}},"
                assert next(file).strip() == "{2,1,{-1}},"
                found.add(8)
            if line.strip() == "{161,{":
                assert next(file).strip() == "{0,1,{7,12}},"
                found.add(161)
        assert found == {8, 161}
        placements = next(line for line in file if "std::vector<std::vector<Placement>> actors=" in line)
        assert ('{&costume0075,161,{160,120},{U"Lina",U"¡Hola, viajero!",'
                '{{U"¿Dónde estamos?",U"En la isla."},{U"¿Qué hora es?",U"Es mediodía."}}},0}') in placements
        assert '{&costume0075,1023,{0,0},{U"Sol",U"¡Hola!",{}},0}' in placements
        assert '{U"¿Me das la llave?",U"Aquí tienes.",{"llave",false,"llave",true,U"",U""}}' in placements
        assert '{U"¿Cierras el cofre?",U"Cerrado.",{"abierta",true,"abierta",false,U"",U"",true,{{"permiso",true}}}}' in placements
        assert '{U"¿Y el faro?",U"Hablemos del faro.",{},"inicio","faro"}' in placements
        assert '{U"Volvamos.",U"Vale.",{},"faro","inicio"}' in placements
        assert '{U"Aquí está la llave.",U"Adiós.",{"llave",true,"llave",false,U"",U""},"faro","fin"}' in placements
        assert re.search(r"\{&costume0075,4,\{\d+,\d+\},\{\},0\}", placements)
    if "--cxx" in sys.argv:
        dest=ROOT/"build/prueba-actores"
        dest.mkdir(parents=True,exist_ok=True)
        shutil.copyfile(header,dest/"recursos.hpp")


def main():
    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        for folder in ("assets", "game", "editor"):
            shutil.copytree(ROOT / folder, temp / folder, ignore=shutil.ignore_patterns("__pycache__"))
        (temp / "tools").mkdir()
        for module in ("ramas.py", "recursos.py", "validar_inicio.py"):
            shutil.copyfile(ROOT / "tools" / module, temp / "tools" / module)
        sys.path.insert(0, str(temp))
        from editor.servidor import server
        with server(0, temp / "game/dialogues", temp / "copies") as http:
            worker = threading.Thread(target=http.serve_forever, daemon=True)
            worker.start()
            try:
                data = exercise(http, temp)
                create_tracks(http, temp, data)
                current=request(http, "/animation/0075")
                request(http,"/save-animation",dict(id="0075",revision=current["revision"],
                        action="161",layer="0",frames=[7,12],loop=True,offsets=[]))
                save_actors(http, temp)
            finally:
                http.shutdown()
                worker.join()
        check_cpp(temp, data)
    print("OK animaciones · pistas, actores, copias, conflictos, respaldos y exportación C++")


if __name__ == "__main__":
    main()
