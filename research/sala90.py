"""Contrasta LF90 con los listados, la copia local y los textos editables."""
import ast
import json
import re
from pathlib import Path

from bloques import index_disks, require

root = Path(__file__).resolve().parents[1]


def check():
    records = index_disks(root / 'MONKEY')
    scripts = root / 'src/salas'

    def listing(room, name):
        disk, _, block = records[room, name]
        folder = scripts / f'DISK_{disk:04}/LE/LF_{room:04}'
        path = (folder if name.startswith('SC') else folder / 'RO') / (name + '.sc')
        lines = path.read_text('utf8').splitlines()
        require(block.startswith(bytes.fromhex(lines[0].removeprefix('header '))), path)
        return dict(line.split(': ', 1) for line in lines[2:] if ': ' in line)

    sc = {i: listing(90, f'SC_{i:04}') for i in (150, 151, 152, 153, 155, 156)}
    sc[1] = listing(10, 'SC_0001')
    sc[154] = listing(16, 'SC_0154')
    require('Var[242] = 154;' == listing(16, 'EN')['0079'], 'LF16 EN')
    require('startScript(Var[242]' in listing(80, 'OC_0843')['007C'], 'OC843')
    require(listing(90, 'EN')['0014'] == 'RoomColor(3,1);', 'LF90 EN')
    require(listing(90, 'EX') == {'0000': 'halt();'}, 'LF90 EX')

    def at(number, **expected):
        for offset, fragment in expected.items():
            require(fragment in sc[number][offset[1:]], (number, offset[1:], fragment))

    at(1, x06F5='!VAR_DEBUGMODE', x06FA='startScript(156,[])', x0760='VAR_TIMER_NEXT = 6',
       x0765='Local[0] == 0', x076C='SetScreen(0,200)', x0772='startScript(152,[])',
       x0776='isScriptRunning(152)', x077F='startScript(149,[])', x0799='VAR_VERB_SCRIPT = 4')
    at(150, x0000='[6,13,3,12,7,9,2,5,8]', x000D='getRandomNr(8)', x0018='getRandomNr(8)',
       x0023='+= 985', x0028='+= 976', x0044='getRandomNr(6)', x006A='-= 15')
    at(151, x0022='VAR_VERB_SCRIPT = 153', x0029='goto 009D', x00C9='delay(21)',
       x00DF='unless (Var[105])', x00F3='getRandomNr(Var[100])', x0189='getString(VAR_TALK_ACTOR)')
    at(152, x0028='InitCharset(4)', x0030='loadRoom(90)', x003B='startScript(151,[])',
       x0068='VAR_TMR_1', x006D='> 100', x0079='< 100', x0085='getRandomNr(1)',
       x009D='startScript(150,[])', x00BA='CopyString(25,Var[100])', x00BF='getString(VAR_HEAPSPACE)',
       x0111='VAR_VERB_SCRIPT = 155', x0127='Pos(160,140)', x014C='goto 00F3',
       x01B1='delay(30)', x01C6='goto 01EE', x01D2='getString(VAR_WALKTO_OBJ)', x01EB='goto 0093')
    at(153, x0000='Local[0] == 1', x000F='Var[105] = -1')
    at(155, x0000='Local[0] == 4', x0018='>= 48', x001F='<= 57', x0031='== 8', x0038='= 11')
    at(156, x0000='Var[100] = getRandomNr(232)', x0004='breakHere()', x0005='goto 0000')
    require(records[90, 'SC_0156'][2][6:] == bytes.fromhex('16 64 00 e8 80 18 f8 ff a0'), 'SC156')
    direct = re.compile(rb'(?:startScript|stopScript|chainScript|isScriptRunning)\(156[,)]')
    calls = [(path.name, line[:4]) for path in scripts.rglob('*.sc')
             for line in path.read_bytes().splitlines() if direct.search(line)]
    require(calls == [('SC_0001.sc', b'06FA')], ('SC156', calls))
    raw = records[90, 'SC_0152'][2][6:]
    require(raw[0x1de:0x1e4] == bytes(6), 'SC152 halt')
    for pos, end, string in [(0xbf, 0xcd, 40), (0x127, 0x138, 39), (0x1d2, 0x1de, 38)]:
        require(bytes([255, 7, string, 0]) in raw[pos:end], ('SC152', pos))

    # Los literales de los listados conservan escapes hexadecimales y espacios.
    def extract(offset):
        words = re.findall(r'"[^"]*"', sc[151][offset])
        parts = [ast.literal_eval(word).encode('latin1') for word in words]
        require(len(parts) == (2 if offset == '0189' else 1), offset)
        pos = int(offset, 16)
        end = min(int(addr, 16) for addr in sc[151] if int(addr, 16) > pos)
        block = records[90, 'SC_0151'][2][6:]
        require(b'\xff\x07\x19\x00'.join(parts) in block[pos:end], ('SC151', offset))
        return '{spaces}'.join(part.decode('cp850') for part in parts)

    groups = dict(greetings='002C 0043 0063', enter='009F', prompt='0209',
                  variants='0108 0138 015D', reply='0189', spaces='01B5 01C0 01CC 01D7 01E5 01F1 01FE')
    texts = json.loads((root / 'game/dialogues/sala90.json').read_text('utf8'))
    for key, offsets in groups.items():
        require(texts[key] == [extract(offset) for offset in offsets.split()], key)
    require(texts['prompt'][0][21:] == 'XXXX', 'SC151 prompt')
    room = json.loads((root / 'game/rooms/0090.json').read_text('utf8'))
    require((room['width'], room['height']) == (320, 200), 'LF90')
    require(sorted(obj['id'] for obj in room['objects']) == list(range(976, 994)), 'OC976..993')
    for obj in room['objects']:
        oc = records[90, 'OC_%04d' % obj['id']][2]
        require((obj['x'], obj['y'], obj['width'], obj['height']) ==
                (oc[9] * 8, (oc[10] & 127) * 8, oc[11] * 8, oc[17] & 248), obj['id'])
    print('LF90 verificada con 18 objetos y 16 cadenas de SC151. SC154 pertenece a LF16.')


if __name__ == '__main__':
    check()
