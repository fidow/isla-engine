"""Comprueba el despacho de OC843 y el uso de la lente con el sol. Complementa catalejo.py."""
import ast
import json
import re
from pathlib import Path

from bloques import children, index_disks, require

root = Path(__file__).resolve().parents[1]


def verify():
    disks = index_disks(root / 'MONKEY')
    scripts = root / 'src/salas'
    texts = json.loads((root / 'game/dialogues/playa.json').read_text('utf8'))
    replies = json.loads((root / 'game/dialogues/respuestas.json').read_text('utf8'))
    directory, = (b for _, kind, b in children((root / 'MONKEY/000.LFL').read_bytes(), 0)
                  if kind == b'0O')
    for obj, mask in [(843,0x8060), (194,0x82), (193,0x800000), (191,0x4000), (192,0x4000)]:
        require(int.from_bytes(directory[8+4*obj:11+4*obj], 'little') == mask, ('0O', obj))

    def read(room, name, checks):
        disk, _, block = disks[room, name]
        folder = scripts / f'DISK_{disk:04}/LE/LF_{room:04}'
        path = (folder if name.startswith('SC') else folder / 'RO') / (name + '.sc')
        lines = path.read_text('utf8').splitlines()
        header = bytes.fromhex(lines[0].removeprefix('header '))
        require(block.startswith(header), path)
        code = {int(line[:4],16):line[6:] for line in lines[2:] if ': ' in line}
        for pc, fragment in checks.items():
            require(fragment in code[pc], (path, hex(pc), fragment))
        return code, block if name.startswith('OC') else block[len(header):]

    def pages(script, *offsets):
        code, raw = script
        out = []
        for pc in offsets:
            parts = re.findall(r'"[^"]*"', code[pc])
            end = min(i for i in code if i > pc)
            for part in parts:
                data = ast.literal_eval(part).encode('latin1')
                require(data in raw[pc:end], ('texto', hex(pc)))
                out.append(data.decode('cp850'))
        return out

    def waits(script, ranges):
        code, raw = script
        expected = {pc for start, n in ranges for pc in range(start, start+n)}
        actual = {pc for pc, line in code.items() if line == 'breakHere();'}
        require(expected == actual and all(raw[pc] == 0x80 for pc in expected), 'cesiones')

    assignments = []
    for room, target, entry, leave in [(11,154,0x1f,0x24), (15,200,0xb5,8), (16,154,0x79,0)]:
        for name, pc, value in [('EN',entry,target), ('EX',leave,0)]:
            _, raw = read(room, name, {pc:f'Var[242] = {value};'})
            require(raw[pc:pc+5] == bytes([0x1a,242,0,value,0]), ('Var242', room, name))
            assignments.append((f'LF_{room:04}', name, pc))
    found = [(p.parent.parent.name,p.stem,int(line[:4],16)) for p in scripts.rglob('*.sc')
             for line in p.read_bytes().splitlines() if b'Var[242] = ' in line]
    require(sorted(found) == sorted(assignments), 'asignaciones Var242')
    read(16, 'EN', {0x7e:'getObjectOwner(843)', 0x83:'VAR_RESULT == VAR_EGO',
                    0x8a:'lockScript(154)', 0x8d:'loadScript(154)'})
    read(16, 'OC_0247', {0x24:'unlockScript(154)'})
    read(10, 'SC_0004', {0x3be:'Var[107] == 8', 0x3ca:'startScript(8,[Var[108]])',
                        0x3d0:'Var[110] = Var[105]', 0x41b:'Var[110]', 0x420:'Var[109]',
                        0x451:'doSentence(Var[107],Var[108],Var[109])'})
    read(10, 'SC_0008', {5:'= 129', 0xa:'classOfIs', 0x1b:'> 132'})
    read(10, 'SC_0022', {0x21f:'VerbOps(130,[New(),Text("con")'})
    read(10, 'SC_0002', {0x20d:'Local[0] == 8', 0x227:'[135]', 0x237:'doSentence(11,Local[1],0)',
                        0x29a:'Local[4] = Local[2]', 0x2b2:'[136]', 0x2bb:'breakHere()',
                        0x2bc:'goto 0316', 0x39a:'startObject(Local[1],Local[0],[Local[2],Local[0]])'})
    fallback = read(10, 'SC_0003', {5:'Var[107]', 0x52:'== 1)', 0xa1:'== 9)'})
    for key, pc in [('look',0xa8), ('other',0x10e), ('open',0x59)]:
        require(pages(fallback, pc) == replies[key], key)
    require(texts['lensUse'] == replies['other'] and texts['lensOpen'] == replies['open'], 'SC3')

    optic = read(80, 'OC_0843', {
        0x2c:'Var[181] = 9', 0x32:'pickupObject(843)', 0x36:'classOfIs(843,[134])) goto 0073',
        0x66:'setClass(843,[6,130])', 0x73:'startScript(3,[])', 0x77:'Var[242]) goto 0086',
        0x7c:'startScript(Var[242],[Local[0]])', 0x86:'classOfIs(843,[134])) goto 00B2',
        0xb2:'startScript(3,[])', 0xb6:'classOfIs(843,[134])) goto 012C',
        0xbf:'Var[242]) goto 00CE', 0xc4:'startScript(Var[242],[Local[0]])'})
    require(optic[1][19:35] == bytes.fromhex('013600 087700 09b600 0b3200 5a2c00 00'), 'OC843')
    for key, pcs in [('opticOpen',[0x3f]), ('lensName',[0x5d]), ('opticUse',[0x8f]),
                     ('opticLook',[0xd3,0xde]), ('lensLook',[0x12c])]:
        require(pages(optic,*pcs) == texts[key], key)
    scope = read(16, 'SC_0154', {
        0:'classOfIs(843,[134])) goto 03B7', 9:'Local[0] = 0', 0x17:'walkActorToObject(VAR_EGO,248)',
        0x4d:'walkActorToObject(VAR_EGO,123)', 0x5e:'Costume(100)', 0x74:'delay(60)',
        0x86:'delay(30)', 0x9a:'delay(30)', 0x37e:'WaitForMessage()', 0x3b7:'startScript(3,[])'})
    waits(scope, [(0x68,12), (0x81,5), (0x95,5), (0x389,5), (0x399,5), (0x3a2,11)])

    en = read(15, 'EN', {0x8b:'getObjectOwner(843)', 0x90:'VAR_RESULT == VAR_EGO',
                         0x97:'loadCostume(63)', 0xba:'!Bit[542]', 0xbf:'breakHere()'})
    require(pages(en, 0xc0) == texts['riverHeat'], 'calor')
    sun = read(15, 'OC_0194', {0x2a:'Bit[542] = 1', 0x2f:'doSentence(8,Local[0],VAR_ME)',
                               0x36:'Bit[542] = 1', 0x67:'Bit[542] = 1', 0x94:'Bit[542] = 1'})
    require(sun[1][19:35] == bytes.fromhex('082a00 096700 0a3600 5a9300 ff9400 00'), 'OC194')
    require(pages(sun,0x43) == texts['sunWalk'] and pages(sun,0x6c) == texts['sunGlare'], 'sol')
    focus = read(15, 'LS_0200', {
        0:'classOfIs(843,[6])) goto 00DF', 9:'Local[0] == 194) goto 00D9', 0x10:'Bit[542] = 1',
        0x15:'Costume(63)', 0x2a:'animateCostume(VAR_EGO,244)', 0x2e:'WaitForActor(VAR_EGO)',
        0x32:'animateCostume(VAR_EGO,10)', 0x38:'getDist(VAR_EGO,191)', 0x3f:'<= 5) goto 0078',
        0x49:'putActor(12,232,115)', 0x4f:'animateCostume(12,6)', 0x5f:'putActorInRoom(12,0)',
        0x62:'classOfIs(193,[24])) goto 0075', 0x6b:'setClass(193,[152])', 0x72:'chainScript(44,[])',
        0x78:'getActorX(VAR_EGO)> - 20', 0x86:'Local[1] < 60', 0xb1:'getActorY(VAR_EGO)',
        0xb9:'putActor(12,Local[1],Local[2])', 0xbf:'animateCostume(12,6)',
        0xcf:'putActorInRoom(12,0)', 0xd2:'animateCostume(VAR_EGO,3)',
        0xd9:'startScript(3,[])', 0xdf:'startScript(3,[])'})
    waits(focus, [(0x36,2), (0x52,13), (0xc2,13)])
    require(pages(focus,0x8d) == texts['focusShade'], 'sombra')
    for n in (191,192):
        _, block = read(15, f'OC_{n:04}', {0x1d:'== 845', 0x24:'drawObject(193,255,255)',
                                         0x2b:'setClass(193,[24])', 0x32:'setOwnerOf(845,0)'})
        require(block[13:17] == bytes.fromhex('ff008800'), ('presa',n))
    read(15, 'OC_0163', {0x1bc:'Local[0] == 843', 0x1c3:'classOfIs(843,[134])',
                         0x1cc:'goto 015D', 0x1d2:'startScript(3,[])'})
    suit = json.loads((root / 'assets/animations/0063.json').read_text('utf8'))
    require(suit['actions']['26']['0'] == dict(loop=False, frames=['counter',*range(11),'counter']),
            'traje 63')
    print('OC843 y Var242 verificados en tres salas, con SC154, LS200 del río y el sol.')


if __name__ == '__main__':
    verify()
