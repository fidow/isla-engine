"""Compara el traje 92 en cuatro orientaciones con el dibujante VGA y los planos de la sala 39."""
import json
import re
import subprocess
import sys
from functools import lru_cache

from escalado import renderer
from planos_vga import masks, need, root
from vestuario import extract

room = next((root / "src/salas").glob("*/LE/LF_0039/RO"))
pieces = json.loads((root / "game/rooms/laberinto.json").read_bytes())


@lru_cache(None)
def foreground(left, right, camera):
    # Las tiras OI sustituyen los bits del fondo incluso donde valen cero.
    plane = bytearray(next(masks((room/"BM").read_bytes()[6:], 640, 144)))
    for piece in (left, right):
        for number, x, y, *_ in pieces[piece-1]["layers"]:
            head = (room/f"OC_{number:04}.sc").read_text("utf8").splitlines()[0]
            raw = bytes.fromhex(head[7:])
            width, height = raw[11]*8, raw[17]&248
            data = (room/f"OI_{number:04}").read_bytes()[8:]
            local = next(masks(data, width, height), None)
            if local is None:
                continue
            need(x%8 == 0 and x+width <= 640 and y+height <= 144, number)
            stride = width//8
            for row in range(height):
                dest = (y+row)*80+x//8
                plane[dest:dest+stride] = local[row*stride:(row+1)*stride]
    return b"".join(plane[i:i+40] for i in range(camera//8, len(plane), 80))


def check(exe):
    path = next((root / "src/salas").glob("*/LE/LF_0025/CO_0092"))
    data = path.read_bytes()
    palette, cells, actions, _ = extract(path)
    offsets = list(cells)
    draw = renderer()
    records = subprocess.check_output([exe, "--perfiles-cuevas"], text=True).splitlines()
    expected = {(l, r, n) for l, west in enumerate(pieces[:10], 1)
                for r, east in enumerate(pieces[10:], 11) if west["group"] == east["group"]
                for ids in [{i for i, *_ in west["layers"]+east["layers"] if 507 <= i <= 510}]
                if ids for n in ids | {538}}
    need(len(expected) == len(records) == 58, len(records))
    combined = 2166136261
    hidden = [set() for _ in range(4)]
    for line in records:
        values = line.split()
        l, r, door, x, y, scale, depth = map(int, values[:7])
        expected.remove((l, r, door))
        need(depth in (0, 1), depth)
        camera = 320 if x >= 320 else 0
        mask = foreground(l, r, camera) if depth else None
        need(len(values) == 39, line)
        for facing in range(4):
            base = {}
            dx = dy = 0
            flip = facing == 0
            for layer in range(3):
                index = actions[4+facing][layer]["frames"][0]
                offset = offsets[index]
                frame = draw(data[offset:], scale, flip, x-camera, y, mask=mask, offset=(dx, dy))
                dx += cells[offset][2]["dx"]
                dy -= cells[offset][2]["dy"]
                base.update({m.start():m[0][0] for m in re.finditer(rb"[^\x00]", frame)})
            for index, actual in zip(actions[48+facing][3]["frames"], values[7+8*facing:15+8*facing], strict=True):
                raw = data[offsets[index]:]
                head = draw(raw, scale, flip, x-camera, y, mask=mask, offset=(dx, dy))
                whole = draw(raw, scale, flip, x-camera, y, offset=(dx, dy))
                visible = len(head)-head.count(0)
                total = len(whole)-whole.count(0)
                if visible < total:
                    hidden[facing].add((l, r, door))
                if facing == 2 and (l, r, door, index) == (1, 11, 508, 7):
                    need((total, visible) == (40, 33), (total, visible))
                pixels = base.copy()
                pixels.update({m.start():m[0][0] for m in re.finditer(rb"[^\x00]", head)})
                digest = 2166136261
                for i, color in sorted(pixels.items()):
                    digest = ((digest ^ i)*16777619) & 0xffffffff
                    digest = ((digest ^ (palette[color] or 256))*16777619) & 0xffffffff
                combined = ((combined ^ digest)*16777619) & 0xffffffff
                need(digest == int(actual, 16), (l, r, door, x, y, scale, facing, index, actual, hex(digest)))
    print(f"OK {len(records)*32} dibujos ({combined:08x}), entradas con recorte por orientación", list(map(len, hidden)))


if __name__ == "__main__":
    check(sys.argv[1])
