"""Revisa LS202 de LF59, sus posibles llamadas y el cartel sobre la puerta."""
import json
import re
from pathlib import Path

from PIL import Image, ImageChops

from bloques import children, index_disks, require

root = Path(__file__).resolve().parents[1]


def verify():
    disks = index_disks(root / 'MONKEY')
    scripts = root / 'src/salas'
    folder = scripts / 'DISK_0004/LE/LF_0059/RO'

    def read(room, name, checks):
        disk, _, block = disks[room, name]
        base = scripts / f'DISK_{disk:04}/LE/LF_{room:04}'
        path = (base if name.startswith('SC') else base / 'RO') / (name + '.sc')
        lines = path.read_text('utf8').splitlines()
        header = bytes.fromhex(lines[0].removeprefix('header '))
        require(block.startswith(header), path)
        code = {int(line[:4],16):line[6:] for line in lines[2:] if ': ' in line}
        for pc, fragment in checks.items():
            require(fragment in code[pc], (path, hex(pc), fragment))
        return block[len(header):]

    read(10, 'SC_0001', {0x760:'VAR_TIMER_NEXT = 6'})
    read(59, 'EN', {0x2e:'startScript(205,[],F)', 0x3a:'getActorRoom(3)',
                    0x3e:'VAR_RESULT != 59) goto 0054', 0x45:'!Bit[51]) goto 0054',
                    0x4a:'Var[195] >= 3) goto 0054', 0x51:'startScript(201,[])'})
    require(read(59, 'EX', {0:'halt()'}) == b'\0', 'EX59')
    read(59, 'LS_0201', {0x2f:'putActorInRoom(3,59)', 0x32:'putActor(3,325,118)',
                         0x38:'setState(682,1)', 0x3c:'startScript(56,[])'})
    read(59, 'LS_0205', {7:'Local[1] = 693', 0x69:'Local[2] = 710',
                         0x92:'drawObject(Local[3],255,255)', 0xa4:'goto 0000'})
    read(59, 'SC_0056', {0x2535:'loadRoomWithEgo(870,85,-1,-1)', 0x253d:'goto 3ED2',
                         0x2540:'walkActorTo(3,218,85)', 0x2546:'WaitForActor(3)',
                         0x2549:'putActorInRoom(3,0)', 0x254c:'startScript(26,[682])',
                         0x3a37:'goto 3E67', 0x3e67:'unless (VAR_OVERRIDE) goto 3E81',
                         0x3e75:'putActorInRoom(3,0)', 0x3e78:'startScript(26,[682])',
                         0x3ea9:'Bit[51] = 1', 0x3eb2:'getActorRoom(3)',
                         0x3eb6:'VAR_RESULT == 59) goto 3EC0', 0x3ebd:'goto 2540',
                         0x3ed2:'putActorInRoom(3,0)'})
    read(10, 'SC_0026', {0xa:'getState(Local[0]) == 1', 0x15:'setState(Local[0],0)',
                         0x2b:'startSound(3)'})
    delay = '((VAR_TIMER_NEXT * <VAR_RESULT = getRandomNr(2)>) + VAR_TIMER_NEXT)'
    body = read(59, 'LS_0202', {
        0:'getState(682) == 1) goto 003A', 6:'687 + <VAR_RESULT = getRandomNr(2)>',
        0x13:'drawObject(Local[0],255,255)', 0x1a:delay, 0x2b:'delayVariable(Local[1])',
        0x2e:'getState(682) == 0) goto 0006', 0x34:'startScript(202,[],F)', 0x37:'goto 006B',
        0x3a:'684 + <VAR_RESULT = getRandomNr(2)>', 0x47:'drawObject(Local[0],255,255)',
        0x4e:delay, 0x5f:'delayVariable(Local[1])', 0x62:'getState(682) == 1) goto 003A',
        0x68:'startScript(202,[],F)', 0x6b:'stopObjectCode()'})
    require(body[:6] == bytes.fromhex('0f aa02 01 3400'), 'estado 682')
    for pc, base, end_state in [(6,687,0), (0x3a,684,1)]:
        expected = (bytes.fromhex('ac004001') + base.to_bytes(2,'little')
                    + bytes.fromhex('061600000202ff 850040ff00ff00 ac014081130006160000020481130002ff'
                                    ' 2b0140 0faa02') + bytes([end_state]) + bytes.fromhex('d2ff 2acaff'))
        require(body[pc:pc+len(expected)] == expected, ('LS202', pc))

    # Las llamadas globales a 202 se interpretan en la sala activa en cada punto.
    calls = re.compile(rb'(?:startScript|chainScript)\(202[,)]')
    hits = []
    for path in scripts.rglob('*.sc'):
        if folder.parent not in path.parents and not path.name.startswith('SC_'):
            continue
        for line in path.read_bytes().splitlines():
            if calls.search(line):
                hits.append((path.stem, int(line[:4],16)))
    require(sorted(hits) == [('LS_0202',0x34), ('LS_0202',0x68), ('SC_0049',0x139),
                             ('SC_0089',0x879), ('SC_0089',0xe33), ('SC_0090',0x2c8),
                             ('SC_0090',0x3e8), ('SC_0105',0x259), ('SC_0149',0xfe)], hits)
    read(37, 'OC_0486', {0x59:'startScript(49,[],F)'})
    read(37, 'SC_0049', {0xa5:'actorFollowCamera(VAR_EGO)', 0x102:'actorFollowCamera(VAR_EGO)'})
    for room, script, pc, active in [(81,89,9,81), (82,90,9,82), (14,105,0x23a,14), (10,149,0x51,10)]:
        read(room, f'SC_{script:04}', {pc:f'loadRoom({active})'})

    # Incluir objetos transportables. Una llamada en el OC de otra sala
    # puede ejecutarse desde el inventario mientras se está en LF 59.
    indirect = {}
    hooks = {}
    callers = set()
    for path in scripts.rglob('*.sc'):
        number = int(next(p.name[3:] for p in path.parents if p.name.startswith('LF_')))
        for line in path.read_text('latin1').splitlines()[2:]:
            if not re.match('^[0-9A-F]{4}: ', line):
                continue
            pc = int(line[:4], 16)
            if re.search(r'(?:startScript|chainScript)\((?![0-9])', line):
                indirect[number, path.stem, pc] = line.split('(',1)[1].split(',',1)[0]
            match = re.search(r'(VAR_\w+_SCRIPT|Var\[(?:116|192|242)\]) = (\d+);', line)
            if match and (match[2]=='202' or match[1] in ('Var[192]', 'Var[242]')):
                hooks[number,path.stem,pc] = (match[1],int(match[2]))
            if re.search(r'(?:startScript|chainScript)\(70,', line):
                callers.add((number,path.stem,pc))
    require(indirect == {(10,'SC_0002',0x127):'Var[116]', (33,'SC_0047',0x35):'Var[192]',
                         (88,'SC_0070',0x84):'Local[1]', (80,'OC_0843',0x7c):'Var[242]',
                         (80,'OC_0843',0xc4):'Var[242]'}, indirect)
    for (number,name,pc),param in indirect.items():
        block = disks[number,name][2]
        start = pc + (6 if name.startswith('SC_') else 0)
        arg = {'Local[1]':0x4001, 'Var[116]':116, 'Var[192]':192, 'Var[242]':242}[param]
        require(block[start] in (0x8a,0xea) and block[start+1:start+3]==arg.to_bytes(2,'little'),
                (number,name,pc))
    require(callers == {(61,'SC_0113',0x36),(85,'SC_0111',0x5b)}, callers)
    read(61, 'SC_0113', {0x36:'startScript(70,[1,58])'})
    read(85, 'SC_0111', {0x5b:'startScript(70,[Local[3],200])'})
    require({num for (num,_,_),(_,value) in hooks.items() if value==202} == {21,28,53,57,72}, hooks)
    for var,values in [('Var[192]',{200,208}),('Var[242]',{0,154,200})]:
        require({v for key,v in hooks.values() if key==var}==values, var)
    for number,variable,at,restore in [(21,116,0,10),(28,32,0,4),(53,27,3,0),(57,33,0x10,2),
                                       (72,33,0xa,None)]:
        entry = next(pc for (num,name,pc),(_,v) in hooks.items() if num==number and name=='EN' and v==202)
        assign = disks[number,'EN'][2][6+entry:11+entry]
        require(assign==bytes([0x1a,variable,0,202,0]),('EN',number,assign))
        original = disks[number,'EX'][2][6+at:11+at]
        expected = [0x9a,variable,0,163,0] if restore is None else [0x1a,variable,0,restore,0]
        require(original==bytes(expected),('EX',number,original))
    print('Cinco llamadas con destino calculado y cinco instalaciones de 202 en otras salas')

    directory, = (b for _, kind, b in children((root / 'MONKEY/000.LFL').read_bytes(), 0)
                  if kind == b'0O')
    room = json.loads((root / 'game/rooms/0059.json').read_text('utf8'))
    objects = {o['id']:o for o in room['objects']}
    # La cabecera de 712 usa el índice local del OC en el disco, no el orden del JSON.
    order = [name for n, name in disks if n == 59 and name.startswith('OC_')]
    sign = disks[59,'OC_0712'][2]
    require(sign[12] == 16 and order[15] == 'OC_0682' and not sign[10] & 128, 'padre 712')
    pixels = {}
    for number in [682, *range(684,690)]:
        name = f'OC_{number:04}'
        block = disks[59,name][2]
        require(not read(59, name, {}) and block[19] == 0, ('sin verbos', number))
        entry = directory[8+4*number:12+4*number]
        require(entry == (b'\x20\0\0\x0f' if number == 682 else b'\0\0\x80\x0f'), ('0O', number))
        geom = (block[9]*8, (block[10]&127)*8, block[11]*8, block[17]&248, block[12])
        require(geom == (192,40,40,56 if number == 682 else 16,0), number)
        require(geom == tuple(objects[number][key] for key in ('x','y','width','height','parent')), number)
        image = f'OI_{number:04}'
        require((folder/image).read_bytes() == disks[59,image][2], image)
        png = root / f'assets/objects/0059-{number:04}.png'
        require(png.read_bytes() == (folder/(image+'.png')).read_bytes(), png)
        with Image.open(png) as im:
            require(im.mode == 'P' and im.size == geom[2:4], png)
            pixels[number] = im.copy()
    with Image.open(root / 'assets/backgrounds/0059.png') as background:
        closed = background.crop((192,40,232,56))
    for first, base in [(684,closed), (687,pixels[682].crop((0,0,40,16)))]:
        for i, count in enumerate([0,33,32]):
            diff = ImageChops.difference(pixels[first+i], base)
            require(640-diff.histogram()[0] == count, ('píxeles', first+i))
            require(diff.getbbox() == ((7,4,40,11) if i else None), ('rectángulo', first+i))
    print('LF59 verificada. Seis imágenes de LS202 y dos reinicios internos, sin llamada inicial identificada.')


if __name__ == '__main__':
    verify()
