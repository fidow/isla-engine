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
        assert cells == [tuple(cell[k] for k in ("u", "v", "w", "h", "x", "y"))
                         for cell in data["frames"]]
        for line in file:
            if line.strip() == "}};":
                break
            if line.strip() == "{8,{":
                assert next(file).strip() == "{0,0,{12,8,8,7,10,11,9}},"
                assert next(file).strip() == "{1,1,{7,-2,8}},"
                assert next(file).strip() == "{2,1,{-1}},"
                return
    raise AssertionError("Falta la acción 8 del traje 0075")


def main():
    with tempfile.TemporaryDirectory() as name:
        temp = Path(name)
        for folder in ("assets", "game", "editor"):
            shutil.copytree(ROOT / folder, temp / folder, ignore=shutil.ignore_patterns("__pycache__"))
        (temp / "tools").mkdir()
        for module in ("ramas.py", "recursos.py"):
            shutil.copyfile(ROOT / "tools" / module, temp / "tools" / module)
        sys.path.insert(0, str(temp))
        from editor.servidor import server
        with server(0, temp / "game/dialogues", temp / "copies") as http:
            worker = threading.Thread(target=http.serve_forever, daemon=True)
            worker.start()
            try:
                data = exercise(http, temp)
            finally:
                http.shutdown()
                worker.join()
        check_cpp(temp, data)
    print("OK animaciones · HTTP, validación, conflicto, respaldo y traje 0075 en C++")


if __name__ == "__main__":
    main()
