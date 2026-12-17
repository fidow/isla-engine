"""Comprobación de SC45 y las cinco parejas EN/EX con la copia local."""
import json
import re
from pathlib import Path

from bloques import index_disks, require

root = Path(__file__).resolve().parents[1]


def verify():
    disks = index_disks(root / 'MONKEY')
    scripts = root / 'src/salas'

    def read(room, name, checks):
        disk, _, block = disks[room, name]
        folder = scripts / f'DISK_{disk:04}/LE/LF_{room:04}'
        path = (folder if name.startswith('SC') else folder / 'RO') / (name + '.sc')
        lines = path.read_text('utf8').splitlines()
        require(block[:6] == bytes.fromhex(lines[0].removeprefix('header ')), path)
        code = {int(line[:4], 16): line[6:] for line in lines[2:] if ': ' in line}
        for offset, fragment in checks.items():
            require(fragment in code[offset], (path, hex(offset), fragment))
        return code, block[6:]

    _, init = read(10, 'SC_0001', {0x737:'PseudoRoom(1,2,3,4)', 0x760:'VAR_TIMER_NEXT = 6'})
    require(init[0x737:0x73d] == bytes([0xcc, 1, 130, 131, 132, 0]), 'playas virtuales')
    require(init[0x760:0x765] == bytes.fromhex('1a13000600'), 'reloj')
    read(70, 'SC_0128', {5:'unlockCostume(17)', 0x14:'unlockScript(45)'})
    read(15, 'SC_0044', {0xe1:'putActorInRoom(VAR_EGO,4)', 0xee:'actorFollowCamera(10)',
                         0xf9:'VAR_TIMER_NEXT = 12', 0x133:'VAR_TIMER_NEXT = Local[0]'})

    # Sigue ambas salidas de cada condición. Todos los caminos que terminan
    # deben alcanzar el inicio de la pareja (o su parada en EX).
    def mandatory(code, offset):
        next_addr = dict(zip(code, list(code)[1:]))
        todo, seen = [0], set()
        while todo:
            pc = todo.pop()
            if pc in seen:
                continue
            seen.add(pc)
            if pc == offset:
                continue
            line = code[pc]
            require(line not in ('halt();', 'stopObjectCode();') and pc in next_addr, (pc, offset))
            jump = re.search(r'goto ([0-9A-F]{4});$', line)
            if jump:
                todo.append(int(jump[1], 16))
            if not line.startswith('goto '):
                todo.append(next_addr[pc])
        require(offset in seen, ('sin acceso', offset))

    rooms = {1:(0x12b,0x34), 11:(0x5e,0x29), 15:(0xa3,6), 20:(0x7c,0), 80:(0x48,0xf)}
    for room, (start, stop) in rooms.items():
        en, body = read(room, 'EN', {start:'startScript(45,[3],F,R)',
                                     start+6:'startScript(45,[4],F,R)'})
        require(body[start:start+12] == bytes.fromhex('6a2d010300ff 6a2d010400ff'), ('EN', room))
        mandatory(en, start)
        if room == 1:
            for pc, alias in [(0x66,130), (0xa3,131), (0xec,132)]:
                require(f'VAR_ROOM == {alias}' in en[pc], alias)
            require(en[0xa0] == en[0xe9] == 'goto 011A;' and '!Bit[361]' in en[0x137], 'LF1')
        if room == 20:
            require('lockCostume(17)' in en[0x27] and 'lockScript(45)' in en[0x39]
                    and 'Bit[398]' in en[0x88], 'LF20')
        ex, body = read(room, 'EX', {stop:'stopScript(45)'})
        require(body[stop:stop+2] == bytes.fromhex('622d'), ('EX', room))
        mandatory(ex, stop)
        for actor in (3, 4):
            require((f'putActorInRoom({actor},0);' in ex.values()) == (room == 20), ('EX', actor, room))
            require((f'setClass({actor},[21]);' in ex.values()) == (room == 20), ('clase', actor, room))

    direct = re.compile(rb'(?:startScript|stopScript|chainScript)\(45[,)]')
    calls = [(p.parent.parent.name, p.stem, int(line[:4],16)) for p in scripts.rglob('*.sc')
             for line in p.read_bytes().splitlines() if direct.search(line)]
    expected = [(f'LF_{room:04}', name, offset) for room, (start, stop) in rooms.items()
                for name, offset in [('EN', start), ('EN', start+6), ('EX', stop)]]
    require(sorted(calls) == sorted(expected), 'llamadas directas SC45')

    code, raw = read(20, 'SC_0045', {
        0:'Costume(17),WalkSpeed(1,1)', 9:'[150,149]', 0x13:'animateCostume(Local[0],250)',
        0x17:'Scale(255),Elevation(0)', 0x20:'WalkAnimNr(27),InitAnimNr(28),StandAnimNr(28)',
        0x39:'VAR_ROOM == 20', 0x4d:'VAR_ROOM == 11', 0x66:'VAR_ROOM == 15', 0x89:'VAR_ROOM == 80',
        0xb1:'Local[3] - Local[5]', 0xbc:'> 250', 0xc3:'= 250', 0xc8:'getRandomNr(Var[100])',
        0xd6:'Local[4] - Local[6]', 0xe1:'> 250', 0xe8:'= 250', 0xed:'getRandomNr(Var[100])',
        0xfb:'putActorInRoom(Local[0],VAR_ROOM)', 0x100:'putActor(Local[0],Local[1],Local[2])',
        0x107:'getRandomNr(50)> - 25', 0x11b:'getRandomNr(6)> - 3',
        0x12f:'unless (Local[7]) goto 015D', 0x134:'getActorX(Local[0])> - VAR_CAMERA_POS_X',
        0x142:'> 100', 0x149:'-= 20', 0x151:'< -100', 0x158:'+= 20',
        0x15d:'< Local[5]', 0x164:'Local[5] + 10', 0x16f:'> Local[3]', 0x176:'Local[3] - 10',
        0x181:'< Local[6]', 0x188:'Local[6] + 5', 0x193:'> Local[4]', 0x19a:'Local[4] - 5',
        0x1a5:'walkActorTo(Local[0],Local[1],Local[2])', 0x1ac:'WaitForActor(Local[0])',
        0x1b0:'goto 0107'})
    require(raw[0x1a5:] == bytes.fromhex('fe004001400240 ae810040 1854ff a0'), 'espera SC45')
    require(not any('delay(' in s or 'breakHere(' in s for s in code.values()), 'pausa SC45')

    def bounds(room):
        # Solo el prefijo de constantes, hasta 00B1. No ejecuta el guion.
        values = {}
        pc = 0x2a
        while pc < 0xb1:
            line = code[pc]
            if match := re.fullmatch(r'Local\[(\d+)\] = (\d+);', line):
                var, value = map(int, match.groups())
                require(raw[pc:pc+5] == bytes([0x1a,var,0x40]) + value.to_bytes(2,'little'), pc)
                values[var] = value
                pc += 5
            elif match := re.fullmatch(r'unless \(VAR_ROOM == (\d+)\) goto (\w+);', line):
                pc = pc+7 if room == int(match[1]) else int(match[2],16)
            else:
                require(line == 'goto 00B1;', pc)
                break
        return tuple(values[k] for k in (5,3,6,4,7))

    limits = {20:(0,500,0,32,1), 11:(0,450,35,88,1), 15:(243,334,16,53,0), 80:(20,300,25,66,1)}
    for room in (1, 130, 131, 132):
        limits[room] = (0,320,0,32,1)
    for room, expected in limits.items():
        require(bounds(room) == expected, ('límites', room))
    actions = json.loads((root / 'assets/animations/0017.json').read_text('utf8'))['actions']
    for action in range(108,116):
        require(actions[str(action)]['0'] == dict(loop=True, frames=[int(action<110)]*2), action)
    print('SC45 verificado en cinco recursos y las tres playas 130, 131 y 132.')


if __name__ == '__main__':
    verify()
