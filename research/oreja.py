"""Contrasta SC91, los bucles y capas de LF12 y las pistas del traje 78."""
import json
import re
from pathlib import Path

from PIL import Image
from bloques import index_disks, parse_header, require
from planos_vga import compare, masks, unpack_pixels

root = Path(__file__).resolve().parents[1]


def verify_mouth(records, room):
    source = root / 'src/salas/DISK_0006/LE/LF_0012/RO'
    assets = root / 'assets'
    objects = {o['id']: o for o in room['objects']}
    for number in range(150, 157):
        disk, _, block = records[12, f'OI_{number:04}']
        require(disk == 6 and block == (source / f'OI_{number:04}').read_bytes(), ('OI', number))
        meta = parse_header(records[12, f'OC_{number:04}'][2], number)
        require(all(objects[number][key] == value for key, value in meta.items()), ('OC', number))
        x, y, w, h = (meta[k] for k in ('x', 'y', 'width', 'height'))
        expected = (784, 56, 64, 48) if number <= 152 else (792, 64, 48, 40)
        require((x, y, w, h) == expected, ('rectángulo de la boca', number))
        # Descomprimir las tiras del disco, sin tomar el PNG extraído como referencia.
        data = block[8:]
        pixels = unpack_pixels(data, w, h)
        compare(assets / f'objects/0012-{number:04}.png', 'P', (w, h), pixels)
        planes = list(masks(data, w, h))
        require(len(planes) == 1, ('planos de oclusión', number))
        compare(assets / f'object-masks/0012-{number:04}-1.png', '1', (w, h), planes[0])
        if number == 150:
            # La boca cerrada coincide en color con el fondo, pero no en oclusión.
            box = (x, y, x + w, y + h)
            with Image.open(assets / 'backgrounds/0012.png') as background:
                require(background.crop(box).tobytes() == pixels, 'boca cerrada sobre el fondo')
            with Image.open(assets / 'masks' / room['masks'][0]) as mask:
                base = mask.crop(box)
            closed = Image.frombytes('1', (w, h), planes[0])
            changes = {(x+i, y+j) for i in range(w) for j in range(h)
                       if base.getpixel((i, j)) != closed.getpixel((i, j))}
            require(changes == {(i, j) for i in (817, 820, 821) for j in (102, 103)},
                    'oclusión de OI 150 frente al fondo')


def verify():
    scripts = root / 'src/salas'
    records = index_disks(root / 'MONKEY')

    def read(room, name, checks):
        disk, _, block = records[room, name]
        folder = scripts / f'DISK_{disk:04}/LE/LF_{room:04}'
        path = (folder if name.startswith('SC') else folder / 'RO') / (name + '.sc')
        lines = path.read_text('utf8').splitlines()
        header = bytes.fromhex(lines[0].removeprefix('header '))
        require(block.startswith(header), path)
        code = dict(line.split(': ', 1) for line in lines[2:] if ': ' in line)
        for offset, fragment in checks.items():
            require(fragment in code[offset], (path, offset, fragment))
        return code, block[len(header):]

    read(10, 'SC_0001', {'0760': 'VAR_TIMER_NEXT = 6', '0B35': 'loadRoom(69)',
                         '0B37': 'pickupObject(738)'})
    read(20, 'SC_0093', {'0033': 'setOwnerOf(321,0)', '00BE': 'setOwnerOf(277,VAR_EGO)'})
    read(25, 'LS_0203', {'0036': 'Local[0] == 277', '003D': 'getState(156) == 1',
                         '0043': 'setOwnerOf(277,0)'})
    read(12, 'OC_0138', {'008B': 'getState(147) == 1', '0091': 'getState(156) == 1',
                         '0097': 'loadRoomWithEgo(731,65,-1,-1)', '00A2': 'startObject(160,10,[])'})
    read(12, 'OC_0160', {'001B': 'getState(156) == 0', '0021': 'putActorInRoom(VAR_EGO,69)',
                         '0025': 'putActor(VAR_EGO,186,120)', '002C': 'animateCostume(VAR_EGO,249)'})
    _, en = read(69, 'EN', {'0000': 'VAR_VIDEOMODE == 4', '0007': 'RoomColor(5,8)',
                            '000D': 'VAR_VIDEOMODE == 4', '0014': 'RoomColor(3,4)',
                            '001A': 'getObjectOwner(277)', '001F': 'VAR_RESULT == VAR_EGO',
                            '0026': 'Resource.loadCostume(78)', '0029': 'Resource.loadScript(91)'})
    require(en[0x26:] == bytes.fromhex('0c 03 4e 0c 01 5b 00'), 'EN69 precarga')
    read(69, 'OC_0744', {'0036': 'Var[181] = 9', '0095': 'Local[0] == 277',
                         '009C': 'startScript(91,[])', '00A2': 'startScript(3,[])'})
    oc = records[69, 'OC_0744'][2]
    require(oc[19:22] == bytes.fromhex('08 95 00') and oc[0x9c:0x9f] == bytes.fromhex('0a 5b ff'),
            'OC744 verbo 8')
    code, raw = read(69, 'SC_0091', {
        '0002': 'setClass(160,[152])', '0009': 'animateCostume(VAR_EGO,246)',
        '000D': 'WaitForActor(VAR_EGO)', '0011': 'Costume(78)', '0067': 'Costume(1)',
        '006D': 'putActorInRoom(VAR_EGO,12)', '0071': 'putActor(VAR_EGO,876,80)',
        '0078': 'animateCostume(VAR_EGO,248)', '007C': 'actorFollowCamera(VAR_EGO)',
        '007F': 'delay(30)', '0083': 'Local[0] = 151', '008F': 'breakHere()',
        '0093': 'Local[0] > 156', '009A': 'endCutscene()'})
    require(raw[0x7f:0x83] == bytes.fromhex('2e 1e 00 00'), 'SC91 regreso')
    offsets = [0x17, 0x35, 0x3f, 0x4a, 0x52, 0x5a, 0x67]
    starts = []
    elapsed = 0
    for i, (count, delay) in enumerate([(26, 0), (6, 0), (7, 0), (0, 120), (4, 0), (5, 30)]):
        start, end = offsets[i:i+2]
        pose = 6 + i
        starts.append(elapsed)
        instructions = [text for addr, text in code.items() if start <= int(addr, 16) < end]
        expected = [f'animateCostume(VAR_EGO,{pose});'] + ['breakHere();'] * count
        encoded = bytes([0x91, 1, 0, pose]) + bytes([0x80]) * count
        if delay:
            expected.append(f'delay({delay});')
            encoded += b'\x2e' + delay.to_bytes(3, 'little')
        require(instructions == expected and raw[start:end] == encoded, ('pose', pose))
        elapsed += count * 3 + (3 * (delay // 6 + 1) if delay else 0)
    require(starts == [0, 78, 96, 117, 180, 192] and elapsed == 225, 'pasos SC91')

    _, opening = read(12, 'LS_0200', {'0000': '= 151', '0005': 'drawObject(Local[0],255,255)',
                                      '000C': 'breakHere()', '000D': 'Local[0]++', '0010': '> 156'})
    _, closing = read(12, 'LS_0201', {'0000': '= 155', '0005': 'drawObject(Local[0],255,255)',
                                      '000C': 'breakHere()', '000D': 'Local[0]--', '0010': '< 150'})
    require(opening == raw[0x83:0x9a] + b'\xa0', 'SC91 y LS200')
    require(closing == bytes.fromhex('1a00409b00 850040ff00ff00 80 c60040 7800409600eeff a0'), 'LS201')
    room = json.loads((root / 'game/rooms/0012.json').read_text('utf8'))
    verify_mouth(records, room)
    tracks = json.loads((root / 'assets/animations/0078.json').read_text('utf8'))['actions']
    frames = [
        [0,1,2,3,4,4,5,6,6,7,7,8,9,9,10,11,12,12,13,14,15,15,16,17,18,19],
        [19,20,21,22,22,23], [23,23,24,25,25,26,27], [28,28,29,29,27,27],
        [27,27,27,30], [31,32,33,34,35]]
    for pose, cells in enumerate(frames, 6):
        track = tracks[str(pose*4+2)]
        require(track[str(int(pose == 11))] == dict(loop=pose == 9, frames=cells), ('traje 78', pose))
    require(tracks['42']['1'] == dict(loop=False, frames=['counter']*3+[31])
            and '0' not in tracks['46'], 'capas 10 y 11')

    # Una llamada a un guion local depende de la sala cargada al ejecutarse.
    calls = re.compile(rb'(?:startScript|chainScript)\((91|200|201),')
    found = {91: [], 200: [], 201: []}
    for path in scripts.rglob('*.sc'):
        for line in path.read_bytes().splitlines():
            match = calls.search(line)
            if not match:
                continue
            number = int(match[1])
            if number == 91 or 'LF_0012' in path.parts or path.name.startswith('SC_'):
                found[number].append((path.stem, line[:4]))
    require(found[91] == [('OC_0744', b'009C')], 'llamadas SC91')
    require(all(stem.startswith('SC_') for stem, _ in found[200]), 'llamadas locales LS200')
    require(sorted(found[201]) == [('SC_0060', b'187F'), ('SC_0089', b'079A'),
                                  ('SC_0089', b'0C04'), ('SC_0137', b'0BE2')], 'revisar LS201')
    read(37, 'LS_0203', {'0028': 'startScript(60,[],F)'})
    read(81, 'SC_0089', {'0009': 'loadRoom(81)', '0EC6': 'loadRoom(28)'})
    read(25, 'SC_0137', {'0140': 'loadRoom(86)', '0C26': 'loadRoom(0)'})
    print('SC91 y capas OI 150-156 verificadas. Poses en', starts, 'regreso en', elapsed,
          'apertura en', elapsed+18, 'fin en', elapsed+18+6*3)


if __name__ == '__main__':
    verify()
