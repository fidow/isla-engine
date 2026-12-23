"""Ramas del laberinto, los camarotes y el regreso desde el acantilado."""
import json
from struct import unpack_from
import subprocess
import sys

from tiempos_final import Clock, ROOT, require
from texto_actores import reference
from marcha import prepare, order
from sonda_cuevas import project


def reactions(c):
    c.add(39, 210, 1)
    script = c.records[39, 'LS_0210'][2][7:]
    # Las dos condiciones comparan Var[290] con 18. El salto de la
    # primera respuesta va directamente al fin del guion.
    for pc in (0x214, 0x237):
        require(script[pc] == 0x48 and unpack_from('<HH', script, pc+1) == (290, 18), pc)
    require(script[0x234] == 0x18 and 0x237 + unpack_from('<h', script, 0x235)[0] == 0x3d1,
            'salida del primer caso 18')
    count, detail = 0x7730 + 2*290, 0x7730 + 2*169
    c.write(0x6262, 529)
    offsets = []

    def visit(number, pc, _):
        if script[pc] == 0xd8:
            offsets.append(pc)
            c.jump(0x3d1)

    c.on_instruction = visit
    for target in range(1, 28):
        c.write(count, target - 1)
        c.write(detail, 526)
        # Reiniciar la ranura 1 después de stopObjectCode.
        c.byte(0x6053, 2)
        c.byte(0x60b7, 2)
        c.write(0x60cc, 210)
        c.write(0x6006, 0)
        c.write(0x6008, 0)
        c.step()
        require(c.word(count) == target and c.word(detail) == 529, (target, c.word(count), c.word(detail)))
    return offsets


def message(records, room, block, at, page=1):
    raw = records[room, block][2]
    base = 7 if block.startswith('LS_') else 6 if block.startswith('SC_') else 0
    start = base + at
    require(raw[start] in (0x14, 0xd8), (room, block, at))
    start += 2 if raw[start] == 0xd8 else 3
    require(raw[start-1] == 15, (room, block, at))
    return raw[start:raw.index(0, start)].split(b'\xff\x03')[page-1]


def text(page):
    return page.decode('cp850').replace(chr(15), '™').replace('^', '…')


def door(records, room, obj, verbs, target):
    raw = records[room, f'OC_{obj:04}'][2]
    found = {}
    i = 19
    while raw[i]:
        found[raw[i]] = unpack_from('<H', raw, i+1)[0]
        i += 3
    require(found == verbs, (obj, found))
    at = found[10]
    require(raw[at] == 0x24 and unpack_from('<HB', raw, at+1) == target, obj)
    require(raw[found[1]] == (0 if obj == 782 else 0xd8), obj)
    x, y = unpack_from('<HH', raw, 13)
    px, py, zone = project(prepare(x, y, 1, room, 0), x, y)
    facing = raw[17] & 3
    # El actor ya está en el punto proyectado y mira al lado contrario.
    frames = order(prepare(px, py, 1-facing, room, zone), px, py, arrival=facing)
    require(frames[-1][:3] == (px, py, facing), (obj, frames[-1]))
    print('OC', obj, 'posición y orientación finales', frames[-1][:3])
    return px, py


def check(exe):
    c = Clock()
    pages = json.loads((ROOT / 'game/dialogues/playa.json').read_bytes())
    offsets = reactions(c)
    require(offsets[17:19] == [0x21b, 0x272] and offsets[21] == 0x304, offsets)
    require(0x23e not in offsets and offsets[25:] == [0x38f, 0x38f], offsets)
    actual = [text(message(c.records, 39, 'LS_0210', pc)) for pc in offsets[:26]]
    require(actual == pages['mazeReactions'], actual)
    print('LS 210. 27 consultas, 25 respuestas y el cierre. La segunda condición 18 no se alcanza.')

    a = door(c.records, 73, 760, {1: 0x2f, 2: 0x2f, 10: 0x26}, (782, 75))
    b = door(c.records, 73, 761, {1: 0x32, 2: 0x32, 8: 0x29, 10: 0x29}, (804, 77))
    door(c.records, 75, 782, {1: 0x26, 2: 0x26, 10: 0x27}, (760, 73))
    fallback = json.loads((ROOT / 'game/dialogues/respuestas.json').read_bytes())['other'][0]
    script = c.records[10, 'SC_0002'][2][6:]
    require(script[0x16a:0x171] == bytes.fromhex('cb 00 00 01 40 00 40'), 'entrada de verbo')
    require(script[0x1f2:0x1f8] == bytes.fromhex('42 03 81 00 40 ff'), 'remisión a SC 3')
    require(text(message(c.records, 10, 'SC_0003', 0x10e)) == fallback, 'respuesta de SC 3')
    print('OC 760, 761 y 782. Tablas de verbos, destinos y respuesta general comprobados.')

    # Sala de procedencia, guion, orden, página, clave del motor, índice,
    # sala visible, posición de los pies y actor que habla.
    cases = [
        (39, 'LS_0210', 0x304, 1, 'mazeReactions', 21, 39, (276, 122), 0),
        (70, 'LS_0208', 0x1d1, 2, 'friends01D1', 1, 70, (158, 99), 6),
        (70, 'SC_0128', 0x5c, 1, 'dockReturn005C', 0, 83, (80, 121), 0),
        (73, 'OC_0760', 0x2f, 1, 'crewOpening', 0, 73, a, 0),
        (73, 'OC_0761', 0x32, 1, 'crewOpening', 0, 73, b, 0),
        (75, 'OC_0777', 0x37, 1, 'hullBirds', 0, 75, (192, 122), 0),
        (75, 'OC_0778', 0x37, 1, 'hullBirds', 0, 75, (192, 122), 0),
        (75, 'OC_0779', 0x37, 1, 'hullBirds', 1, 75, (192, 122), 0),
    ]

    # En la segunda campaña el punto (222,53) reparte tres mensajes
    # en dos filas. Las otras dos respuestas caben en una sola.
    for index, pc in enumerate((0xd2, 0x105, 0x136, 0x168, 0x194)):
        cases.append((25, 'OC_0311', pc, 1, 'mazeDirections', index, 39, (222, 53), 0))

    def selected(records):
        for room, block, at, page, key, index, scene, pos, who in cases:
            raw = message(records, room, block, at, page)
            require(text(raw) == pages[key][index], (key, index, text(raw), pages[key][index]))
            # Sala 75. X=192 centra al protagonista en una panorámica de 408 píxeles.
            camera = 32 if scene == 75 else 0
            yield (*pos, camera, 11 if who else 15, raw)

    rows = []
    total = 0
    for case, result in zip(cases, reference(selected), strict=True):
        _, block, _, _, key, index, scene, pos, who = case
        pixels = result[-1]
        total += len(pixels)
        row = ['speech', scene, who, *pos, key, index, len(pixels)]
        for pixel, color in pixels.items():
            row.extend((pixel, color))
        rows.append(' '.join(map(str, row)) + '\n')
    output = subprocess.check_output([exe], input=''.join(rows), text=True)
    names = (f'{c[1]} {c[2]:04X} página {c[3]}' for c in cases)
    differences = dict(zip(names, map(int, output.splitlines()), strict=True))
    require(not any(differences.values()), differences)
    print(len(rows), 'páginas,', total, 'píxeles de texto y ninguna diferencia de composición')


if __name__ == '__main__':
    check(sys.argv[1])
