"""Contrasta los bordes de los mapas con los guiones recuperados. No se distribuye con el juego."""
from pathlib import Path
import json
import re

root = Path(__file__).resolve().parents[1]
source = (root/'game/rooms/archipielago.hpp').read_text('utf8')
rooms = dict(zip(['Jungle','West','Center','East','North'],range(2,7)))
original = {}
for room in rooms.values():
    data = json.loads((root/f'game/rooms/{room:04}.json').read_text('utf8'))
    for obj in data['objects']:
        key = obj['id']
        path, = (root/'src/salas').glob(f'DISK_*/LE/LF_{room:04}/RO/OC_{key:04}.sc')
        original[key] = path.read_text('utf8')

def destination(key, seen=()):
    assert key not in seen, seen
    src = original[key]
    call = re.search(r'startScript\(34,\[(\d+),(-?\d+),(-?\d+)\]\)',src)
    if call:
        return tuple(map(int,call.groups()))
    alias = re.search(r'startObject\((\d+),10,\[\]\)',src)
    if alias:
        return destination(int(alias[1]),seen+(key,))
    return None

routes = {}
for key, mode, target, sector, dx, dy in re.findall(
        r'\{(\d+),(\w+),L::(\w+),(\w+),(-?\d+),(-?\d+)\}',source):
    key = int(key)
    assert key not in routes,key
    assert (mode in ('Foot','Upper')) == (sector in ('Foot','Upper')), key
    routes[key] = rooms[target],int(dx),int(dy)
assert routes.pop(31)==(5,0,0)
assert 'putActorInRoom(VAR_EGO,5)' in original[31] and 'putActor(VAR_EGO,66,196)' in original[31]
assert 'id==31?Point{66,196}' in source
expected = {k:destination(k) for k in original if destination(k)}
assert routes==expected,(routes.items()-expected.items(),expected.items()-routes.items())
print(f'{len(routes)} bordes relativos y un salto fijo verificados')
