"""Verifica los guiones y las trayectorias de los buitres con la copia local."""
import json
import re
from pathlib import Path

from bloques import index_disks, require

root = Path(__file__).resolve().parents[1]


def verify():
    records = index_disks(root / 'MONKEY')
    scripts = root / 'src/salas'

    def script(room, name, checks):
        disk, _, block = records[room, name]
        folder = scripts / f'DISK_{disk:04}/LE/LF_{room:04}'
        path = (folder if name.startswith('SC') else folder / 'RO') / (name + '.sc')
        lines = path.read_text('utf8').splitlines()
        require(block[:6] == bytes.fromhex(lines[0].removeprefix('header ')), path)
        code = dict(line.split(': ', 1) for line in lines[2:] if ': ' in line)
        for offset, fragment in checks.items():
            require(fragment in code[offset], (path, offset, fragment))
        return code, block[6:]

    script(10, 'SC_0001', {'0760': 'VAR_TIMER_NEXT = 6'})
    # La entrada en barca salta por encima de SC41. SC96 se comprueba antes.
    for room, (guard, table, test, trigger, skip) in enumerate([
        ('001D', '0022', 'Local[1] > 8', '015C', 'goto 0162'),
        ('000D', '0012', 'Local[1] >= 25', '0162', 'goto 0168'),
        ('001A', '001F', 'Local[1] >= 19', '012C', 'goto 01DA'),
        ('000D', '0012', 'Local[1] > 6', '009B', 'goto 0108'),
        ('000D', '0012', 'Local[1] > 10', '007C', 'goto 00C4'),
    ], 2):
        entry, body = script(room, 'EN', {guard: '!Bit[365]', table: 'startScript(96,[])',
                                          trigger: 'startScript(41,[]'})
        pos = int(trigger, 16)
        require(body[pos:pos+3] == bytes([42 if room == 4 else 10, 41, 255]), room)
        route = '\n'.join(line for addr, line in entry.items() if addr < trigger)
        require(0 <= route.find('getActorWalkBox(VAR_EGO)') < route.find(test)
                < route.find('startScript(36,[])') < route.find(skip), ('barca', room))
        _, body = script(room, 'EX', {'0035': 'stopScript(41)', '0037': 'stopScript(39)',
                                      '0039': 'stopScript(37)', '003B': 'stopScript(38)',
                                      '0050': 'putActorInRoom(3,0)', '0053': 'putActorInRoom(4,0)',
                                      '0056': 'Var[145] > 1', '005D': 'unlockCostume(5)'})
        require(body[0x35:0x3d] == bytes.fromhex('62 29 62 27 62 25 62 26'), ('EX', room))

    events = re.compile(rb'stopScript\(40\)|startScript\(40,|Var\[145\] = \d+;')
    hits = sorted((p.name, line[:4]) for p in scripts.rglob('*.sc')
                  for line in p.read_bytes().splitlines() if events.search(line))
    require(hits == [('SC_0040.sc', b'0004'), ('SC_0041.sc', b'0010'),
                     ('SC_0041.sc', b'0064')], ('SC40 y estado', hits))

    _, timer = script(2, 'SC_0040', {'0000': 'delay(600)', '0004': 'Var[145] = 1',
                                    '0009': 'Resource.unlockScript(40)'})
    require(timer == bytes.fromhex('2e 58 02 00 1a 91 00 01 00 0c 0d 28 a0'), 'SC40')
    _, control = script(2, 'SC_0041', {
        '0000': 'Var[145] == 0', '0007': 'isScriptRunning(40)', '0010': 'startScript(40,[])',
        '0013': 'goto 0083', '0016': 'Var[145] == 1', '001D': '(38,[3,180,240],R)',
        '0029': 'delay(120)', '002D': '(38,[4,270,240],R)', '0039': 'delay(420)',
        '0049': '(39,[3],R)', '004F': 'delay(60)', '0053': '(39,[4],R)',
        '0059': 'breakHere()', '005A': 'isScriptRunning(39)', '005E': 'goto 0059',
        '0063': 'breakHere()', '0064': 'Var[145] = 2', '0072': 'breakHere()',
        '0073': '(37,[3],F,R)', '0079': 'delay(60)', '007D': '(37,[4],F,R)'})
    for offset, delay in [(0x29, 120), (0x39, 420), (0x4f, 60), (0x79, 60)]:
        require(control[offset:offset+4] == b'\x2e' + delay.to_bytes(3, 'little'), offset)
    require(control[0x63:0x69] == bytes.fromhex('80 1a 91 00 02 00'), 'SC41 0063')

    script(2, 'SC_0038', {'000C': 'Costume(5)', '0055': 'Local[0],6', '0059': '-= 9',
                          '005E': '+= 6', '0071': 'breakHere()', '0072': '>= 200'})
    script(2, 'SC_0039', {'001C': 'Costume(5)', '002E': '= 486', '0033': '200 - 219',
                          '005B': 'Local[0],6', '005F': 'breakHere()', '0060': '-= 9',
                          '0065': '+= 6', '0078': '>= 143', '007F': '(37,[Local[0]],F,R)'})
    _, spiral = script(2, 'SC_0037', {
        '0033': 'Costume(5)', '003C': 'Costume(17)', '006E': 'Var[145] > 1',
        '0075': '= 2000', '007A': '= 1', '008B': 'getActorX(VAR_EGO)', '0090': 'getActorY(VAR_EGO)',
        '00A5': '= 9000', '00AA': '= 255', '00B9': '= 58', '00BE': 'GetStringChar(23,',
        '00EE': 'GetStringChar(22,', '0149': '-= 1', '0158': '+= 1', '0172': '-= 1',
        '0181': '+= 1', '01A6': 'Local[5] / 4', '01BF': '-= 5', '01D8': 'Local[0],27',
        '01DC': 'Scale(255),Name("buitre")', '01EA': '+= 1', '01EF': '-= 2',
        '01FB': '+= 64', '0200': '> 2000', '0207': '-= 150', '020C': 'breakHere()', '020D': 'goto 00BE'})
    poses = list(spiral[4:20])
    require(poses == [*range(25, 10, -1), 26], 'SC37 poses')
    table, raw = script(2, 'SC_0096', {'0350': 'stopObjectCode()'})
    y, x = [], []
    for string, values in [(22, y), (23, x)]:
        for i in range(64):
            pos = 0xd0 + 5 * ((string - 22) * 64 + i)
            value = raw[pos+4]
            require(raw[pos:pos+4] == bytes([39, 3, string, i])
                    and table[f'{pos:04X}'] == f'SetStringChar({string},{i},{value});', pos)
            values.append(128 - value if value > 127 else value)
    require(x == [100] + y[17:] + y[:16], 'SC96 ejes')
    source = (root / 'game/cinematics/buitres.hpp').read_text('utf8')
    for label, expected in [('horizontal', x), ('vertical', y), ('poses', poses)]:
        match = re.search(rf'\b{label}\[{len(expected)}\]\s*=\s*\{{([^}}]*)\}}', source)
        require(match and list(map(int, re.findall(r'-?\d+', match[1]))) == expected, label)

    def position(n):
        # Centro de referencia inmóvil. La división de negativos trunca hacia cero.
        index = (58 - 2*min(n, 51) - max(n-51, 0)) % 64
        radius = max(1950, 9000 - 150*n) // 100
        return (160 + int(x[index]*radius / 100), 100 + int(y[index]*radius / 100),
                poses[index//4] if n < 51 else 27, 255 - 5*n if n < 51 else 255)

    for n, expected in [(0, (234, 51, 11, 255)), (1, (221, 39, 11, 250)),
                        (47, (143, 107, 18, 20)), (50, (150, 115, 20, 5)),
                        (51, (153, 117, 27, 255)), (115, (153, 117, 27, 255))]:
        require(position(n) == expected, ('SC37', n, position(n)))
    for suit, actions in [(5, [6, *poses, 27]), (17, [27])]:
        data = json.loads((root / f'assets/animations/{suit:04}.json').read_text('utf8'))
        for action in actions:
            frames = data['actions'][str(4*action+2)]['0']['frames']
            require(frames == [1,2,3,4,5,5,4,3,2,1] if action == 6 else len(set(frames)) == 1,
                    (suit, action))
    print('Buitres verificados en cinco regiones, seis guiones, dos trajes y 128 valores de SC96.')


if __name__ == '__main__':
    verify()
