"""Revisa las entradas de verbo, las clases y los textos de las salas 12 y 69."""
import ast
import json
import re
import struct
from pathlib import Path

from bloques import children, index_disks, require

root = Path(__file__).resolve().parents[1]


def verify():
    disks = index_disks(root / 'MONKEY')
    playa = json.loads((root / 'game/dialogues/playa.json').read_text('utf8'))
    generic = json.loads((root / 'game/dialogues/respuestas.json').read_text('utf8'))
    directory, = (b for _, kind, b in children((root / 'MONKEY/000.LFL').read_bytes(), 0)
                  if kind == b'0O')

    def classes(obj):
        i = 8 + 4*obj
        mask = int.from_bytes(directory[i:i+3], 'little')
        return {129+j for j in range(24) if mask & (1 << j)}

    def listing(room, name, checks):
        disk, _, block = disks[room, name]
        folder = root / f'src/salas/DISK_{disk:04}/LE/LF_{room:04}'
        path = (folder if name.startswith('SC') else folder / 'RO') / (name + '.sc')
        lines = path.read_text('utf8').splitlines()
        header = bytes.fromhex(lines[0].removeprefix('header '))
        require(block.startswith(header), path)
        code = dict(line.split(': ', 1) for line in lines[2:] if ': ' in line)
        for offset, fragment in checks.items():
            require(fragment in code[offset], (path, offset, fragment))
        # Los offsets OC cuentan desde la cabecera. Los de SC y LS, desde la primera orden.
        data = block if name.startswith('OC') else block[len(header):]

        def pages(*offsets):
            result = []
            for offset in offsets:
                literals = re.findall(r'"[^"]*"', code[offset])
                parts = [ast.literal_eval(literal).encode('latin1') for literal in literals]
                start = int(offset, 16)
                end = min(int(p, 16) for p in code if int(p, 16) > start)
                require(parts and b'\xff\x03'.join(parts) in data[start:end], (path, offset))
                for part in parts:
                    # Notación de las páginas editables para ^ y el control 0F de Mêlée Island.
                    result.append(part.decode('cp850').replace('^', '…').replace('\x0f', '™'))
            return result
        return pages

    objects = {}
    for room in (12, 69):
        data = json.loads((root / f'game/rooms/{room:04}.json').read_text('utf8'))
        objects.update({o['id']: o for o in data['objects']})
    entries = {}

    def obj(room, number, verbs, checks):
        name = f'OC_{number:04}'
        block = disks[room, name][2]
        table = {}
        i = 19
        while block[i]:
            table[block[i]] = int.from_bytes(block[i+1:i+3], 'little')
            i += 3
        require(table == verbs, (number, table))
        entries[number] = set(table)
        obj_data = objects[number]
        require(sorted(table) == sorted(obj_data['verbs']), ('verbos', number))
        require(list(struct.unpack_from('<hh', block, 13)) == obj_data['approach']
                and block[17] & 3 == obj_data['facing'], ('aproximación', number))
        return listing(room, name, checks)

    listing(10, 'SC_0022', {'002A': 'VerbOps(6,[New(),Text("Empujar")',
                            '003F': 'VerbOps(7,[New(),Text("Tirar")',
                            '009E': 'VerbOps(8,[New(),Text("Usar")',
                            '00B0': 'VerbOps(9,[New(),Text("Mirar")',
                            '0064': 'VerbOps(11,[New(),Text("Coger")',
                            '0077': 'VerbOps(13,[New(),Text("Hablar a")'})
    listing(10, 'SC_0023', {'003F': 'Var[107] == 13', '0046': '[141]', '0065': 'Local[0] = 0',
                            '0132': 'startObject(Local[0],90,[])'})
    listing(10, 'SC_0002', {
        '016A': 'getVerbEntryPoint(Local[1],Local[0])', '0171': 'unless (!VAR_RESULT) goto 0201',
        '018B': 'chainScript(3,[Local[0]])', '01C5': 'chainScript(3,[Local[0]])',
        '01D4': 'walkActorToObject(Local[3],Local[4])', '01E4': '<= 16) goto 01FB',
        '01F2': 'chainScript(3,[Local[0]])', '01FB': 'goto 02F0', '01FE': 'goto 03A6',
        '02D9': 'walkActorToObject(Local[3],Local[4])', '02E9': '> 16) goto 0316',
        '02F0': 'faceActor(Local[3],Local[4])', '0314': 'stopScript(0)',
        '032C': '[144]', '0335': 'Local[6] = 11', '033D': '[143]', '0346': 'Local[6] = 10',
        '034E': '[142]', '0357': 'Local[6] = 12', '035C': 'unless (Local[6]) goto 0395',
        '0361': 'getObjectOwner(Local[1])', '0366': 'VAR_RESULT == 15) goto 0395',
        '036D': '!= 10) goto 0395', '0374': '!= 9) goto 0395', '037B': '!= 13) goto 0395',
        '0387': 'animateCostume(VAR_EGO,Local[6])', '038C': 'delay(20)',
        '0390': 'animateCostume(VAR_EGO,3)', '039A': 'startObject(Local[1],Local[0],[Local[2],Local[0]])'})
    sc2 = disks[10, 'SC_0002'][2][6:]
    require(sc2[0x16a:0x176] == bytes.fromhex('cb000001400040 2800008b00'), 'SC2 selección')
    require(sc2[0x387:0x395] == bytes.fromhex('d101000640 2e140000 91010003 c0'), 'SC2 pose')

    def gestures(n, flags):
        # Tras la aproximación, suponiendo que el objeto está al alcance.
        pose = next((p for c, p in ((144, 11), (143, 10), (142, 12)) if c in flags), 0)
        if not pose or directory[8+4*n+3] & 15 != 15:
            return {}
        return {v:pose for v in entries[n] if v not in (9, 10, 13, 90)}
    fallback = listing(10, 'SC_0003', {'0005': 'Var[107]', '0075': '== 6)', '0082': '== 7)',
                                       '00A1': '== 9)', '00CD': '== 11)', '0129': 'doSentence(STOP)'})
    for key, offset in zip(('parrot', 'open', 'move', 'look', 'take', 'reach', 'other'),
                           ('0018', '0059', '0089', '00A8', '00D4', '00F4', '010E')):
        require(fallback(offset) == generic[key], key)

    idol = obj(69, 738, {6:0xc2, 7:0xc2, 9:0x31, 11:0x87, 13:0xef, 90:0xe9},
               {'00BE': 'pickupObject(VAR_ME)', '00E9': 'Var[181] = 9', '00EF': 'startScript(165,[])'})
    require(classes(738) == {135, 141, 144}, 'clases 738')
    require(idol('0031', '0087', '00C2') == playa['sanctuarySmall'], 'mini-ídolo')
    for n, facing in zip((734,735,736,737,738,739,740,741,743), (3,3,2,1,3,3,3,1,1)):
        if n in (740, 743):
            obj(69, n, {9:0x26, 11:0x2a, 13:0x34, 90:0x2e},
                {'0026':'startScript(200,[])', '002A':'startScript(201,[])',
                 '002E':'Var[181] = 9', '0034':'startScript(165,[])'})
        elif n != 738:
            obj(69, n, {6:0x34, 7:0x34, 9:0x2c, 11:0x30, 13:0x3e, 90:0x38},
                {'002C':'startScript(200,[])', '0030':'startScript(201,[])',
                 '0034':'startScript(202,[])', '0038':'Var[181] = 9', '003E':'startScript(165,[])'})
        require(classes(n) == ({135,141,144} if n == 738 else {141,144}), ('clases', n))
        require(objects[n]['facing'] == facing, ('orientación', n))
        expected = {11:11} if n in (740, 743) else {6:11, 7:11, 11:11}
        require(gestures(n, classes(n)) == expected, ('gesto SC2', n))
    for script, key in enumerate(('sanctuaryLook', 'sanctuaryTake', 'sanctuaryMove'), 200):
        pages = listing(69, f'LS_{script:04}', {'0000':'printEgo'})
        require(pages('0000') == playa[key], key)
    head = obj(69, 742, {8:0x73, 9:0x34, 13:0xa5},
               {'0073': 'Local[0] == 277', '00A1': 'startScript(3,[])', '00A5': 'startScript(165,[])'})
    ear = obj(69, 744, {8:0x95, 9:0x3c, 13:0xa6, 90:0x36},
              {'0036': 'Var[181] = 9', '0095': 'Local[0] == 277', '009C': 'startScript(91,[])',
               '00A2': 'startScript(3,[])', '00A6': 'startScript(165,[])'})
    require(classes(742) == classes(744) == {130, 141}, 'clases cabeza y oreja')
    require(head('0034', '007A') == playa['sanctuaryHead'], 'cabeza')
    require(ear('0041') == playa['sanctuaryEar'], 'oreja')
    nose = obj(12, 149, {6:0x2a, 7:0x26, 8:0x4f, 9:0x45},
               {'0026': 'startScript(204,[],F)', '004F': 'Local[0] == 842',
                '0083': 'Local[0] == 582', '008A': 'goto 0056', '0090': 'startScript(3,[])'})
    require(classes(149) == {130} and nose('002A', '0045', '0056') == playa['plazaNose'], 'nariz')
    listing(12, 'LS_0204', {'0027': 'startScript(202,[])', '0035': 'getDist(VAR_EGO,149)',
                            '0051': 'startScript(203,[],F)', '0054': 'isScriptRunning(43)',
                            '005D': 'startScript(205,[])'})

    for n in range(157, 160):
        obj(12, n, {9:0x2b, 13:0x32, 90:0x25}, {'0025': 'Var[181] = 9',
            '002B': f'startScript(206,[{n}])', '0032': 'startScript(165,[])'})
        require(classes(n) == ({134, 141} if n == 157 else {141}), n)
        require(objects[n]['facing'] == 3 and not gestures(n, classes(n)), ('fiambre', n))
    names = listing(12, 'LS_0206', {'0000': 'classOfIs(157,[134])', '0009': '= 157',
                    '000E': 'Local[1] == Local[0]', '0015': 'setClass(Local[1],[142])',
                    '001F': 'classOfIs(157,[134])', '0028': 'setClass(157,[6])',
                    '002F': 'setClass(Local[1],[143])', '0039': 'setClass(Local[1],[144])',
                    '0043': '> 159', '004A': 'classOfIs(Local[0],[142])',
                    '0066': 'classOfIs(Local[0],[143])'})
    require(names('0053', '006F', '0082') == playa['plazaNames'], 'LS206')

    def look(state, target):
        if 134 in state[157]:
            for n in range(157, 160):
                if n == target:
                    state[n].add(142)
                elif 134 in state[157]:
                    state[157].remove(134)
                    state[n].add(143)
                else:
                    state[n].add(144)
        return 0 if 142 in state[target] else 1 if 143 in state[target] else 2

    for first, expected in enumerate(([0,1,2], [1,0,2], [1,2,0]), 157):
        state = {n:classes(n) for n in range(157, 160)}
        require(look(state, first) == 0 and 134 not in state[157], first)
        for n, label in enumerate(expected, 157):
            require(state[n] == {141,142+label} and not gestures(n, state[n]), ('LS206', first, n))
        require([look(state, n) for n in range(157, 160)] == expected, first)

    targets = json.loads((root / 'game/objects/destinos.json').read_text('utf8'))['Talk']
    for room, expected in [(12, {62, 138, 141, 142, 143, 144, 157, 158, 159}),
                           (69, set(range(734, 745)))]:
        folder = root / f'src/salas/DISK_0006/LE/LF_{room:04}/RO'
        actual = {int(p.stem[3:]) for p in folder.glob('OC_*.sc')
                  if 'startScript(165,[])' in p.read_text('utf8')}
        require(actual == expected and all(141 in classes(n) and n in targets for n in actual),
                ('SC165', room))
    require(149 not in targets, 'nariz y Hablar')
    talk = listing(20, 'SC_0165', {'0000': 'getRandomNr(5)', '0015': 'Var[355] > 7',
                                   '01DD': 'Var[355] += 1'})
    require(talk('0009') == playa['pondHello'] and talk('001C') == playa['pondHurry'], 'SC165')
    for n, offset in enumerate(('0098', '00DF', '0103', '0151', '0196', '01B5')):
        require(talk(offset) == playa[f'pondTalk{n}'], ('SC165', n))
    monkey = listing(12, 'OC_0062', {'004F': 'Var[355] = 7', '0054': 'startScript(165,[])'})
    require(monkey('0028', '0069') == playa['plazaMonkey'], 'mono')
    print('Santuario verificado. Quince objetos, nueve ídolos con pose 11, tres asignaciones de LS206 y respuestas de SC3 y SC165.')


if __name__ == '__main__':
    verify()
