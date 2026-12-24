"""Comprueba el retrato de la sala 89, sus paletas y las dos preguntas."""
import json
from pathlib import Path
import re
import sys
from PIL import Image

root=Path(__file__).resolve().parents[1]
folder=root/'src/salas/DISK_0003/LE/LF_0089'

def check(name,*terms):
    text=(folder/f'{name}.sc').read_text('latin1')
    pos=0
    for term in terms:
        at=text.find(term,pos)
        assert at!=-1,(name,term)
        pos=at+len(term)
    return text

def colors(values):
    return [f'SetPalColor({color},{index})' for color,index in zip(values,(10,3,11),strict=True)]

check('RO/EN','VAR_VIDEOMODE == 4','RoomColor(7,8)','startScript(17,[1])','SetScreen(0,200)','startScript(202,[],F)')
check('RO/EX',*colors([10,3,11]),'SetScreen(0,144)')
check('RO/LS_0200','Local[0] = (2 + <VAR_RESULT = getRandomNr(1)>)','Local[1] = (Local[0] + 8)',
      *colors(['Local[0]']*3),'breakHere()',*colors(['Local[1]']*3),'breakHere()',
      'getRandomNr(1)','unless (VAR_RESULT) goto 0059',*colors([15]*3),'0059: stopObjectCode()')
check('RO/LS_0201',*colors([6,12,7]))
check('RO/LS_0202','startScript(200,[],F)','0003: breakHere()','isScriptRunning(200)',
      'unless (!VAR_RESULT) goto 0003','getRandomNr(20)','delayVariable(Local[0])',
      'startScript(201,[],F)','(30 + <VAR_RESULT = getRandomNr(30)>)','delayVariable(Local[0])','goto 0000')
scene=json.loads((root/'game/rooms/0089.json').read_bytes())
assert (scene['width'],scene['height'])==(320,200)
assert [(o['id'],o['x'],o['y'],o['width'],o['height']) for o in scene['objects']]==[
    (283,192,64,56,16),(284,192,64,56,16),(285,80,80,56,8),(286,80,80,56,8),
    (287,192,64,56,16),(288,80,80,56,8),(289,96,104,32,16)]
for path in ['backgrounds/0089.png',*(f'objects/0089-{n:04d}.png' for n in range(283,290))]:
    with Image.open(root/'assets'/path) as image:
        assert image.mode=='P' and not any(image.histogram()[i] for i in (3,10,11)),path
with Image.open(root/'assets/sprites/0113.png') as image:
    assert all(image.histogram()[i] for i in (3,9,11))

def blink(first):
    return [f'drawObject({first},255,255)','breakHere()',f'drawObject({first+1},255,255)',
            'delay(20)',f'drawObject({first},255,255)','breakHere()',f'setState({first},0)']

script=check('SC_0135','startScript(160,[],F)','delay(60)',*blink(285),'delay(30)','003C: print',
    '00AA: print','drawObject(289,255,255)','WaitForMessage()','setState(289,0)','00C7: print',
    '0110: print','0131: startScript(140,[],F)','delay(60)',*blink(283),'WaitForMessage()','delay(60)',
    *blink(285),'delay(60)','0183: print','drawObject(288,255,255)','WaitForMessage()',
    'VAR_VERB_SCRIPT = 146','startScript(17,[5])','startScript(32,[])','Var[291] = 121',
    'Var[193] == 120','02D4: print','Var[193] == 121','030A: print','delay(30)',*blink(283),
    'WaitForMessage()','0362: print','WaitForMessage()','setState(288,0)','startScript(142,[])',
    'loadRoom(89)','delay(60)','Bit[436]','WaitForMessage()','delay(60)','startScript(143,[])',
    'loadRoom(89)','delay(60)','0451: print','0484: print','drawObject(288,255,255)',
    'drawObject(289,255,255)','WaitForMessage()','startScript(32,[])','Var[291] = 123',
    '0652: Var[193] = 0','0657: breakHere()','0658: unless (Var[193]) goto 0657',
    '065D: setState(289,0)','0661: breakHere()','0662: unless (Var[193] == 120)','0669: print','WaitForMessage()',
    'drawObject(287,255,255)','delay(120)','06A4: print','Var[193] == 121','goto 0669',
    'Var[193] == 122','06CD: print','Var[193] == 123','06F7: print','WaitForMessage()',
    'drawObject(287,255,255)','delay(60)','setState(287,0)','071B: print',
    '0751: WaitForMessage()','0753: delay(60)','endCutscene()','075B: startScript(127,[])')
assert 'WaitForMessage()' not in script[script.index('0110:'):script.index('0131:')]
texts=json.loads((root/'research/textos.json').read_bytes())['089:SC#0135']
lines=json.loads((root/'game/dialogues/desenlace.json').read_bytes())
offsets=re.findall(r'^([0-9A-F]+): .*Text\(',script,re.M)
assert len(offsets)==23
for offset,pages in zip(offsets,texts,strict=True):
    assert lines['end'+offset]==[p.replace('^','…').replace('{espacio}   ','') for p in pages],offset

choose=check('SC_0146','VAR_MOUSE_Y < Var[292]','stopScript(0)','(120 + ((VAR_MOUSE_Y - Var[292]) / 10))',
    'Local[1] > Var[291]','stopScript(0)','Var[100] = 120','VerbOps(Var[100],[Off()])',
    'Var[100] > 128','CursorHide()','UserputOff()','Pos(220,8),Text(getVerb(Local[1]))',
    '004A: WaitForMessage()','004C: Var[193] = Local[1]')
assert 'VAR_MOUSE_X' not in choose
reset=(root/'src/salas/DISK_0001/LE/LF_0010/SC_0032.sc').read_text('latin1')
assert 'Var[229] = 49;' in reset
menus=re.findall(r'Var\[292\] = (\d+);(.*?)Var\[291\] = (\d+);',script,re.S)
assert [(y,last) for y,_,last in menus]==[('171','121'),('161','123')]
for (first,menu,last),expected in zip(menus,[
        [(120,171,'1'),(121,181,'2')],[(120,161,'1'),(121,210,None),(122,181,'2'),(123,191,'3')]],strict=True):
    y=int(first)
    assert f'Var[228] = {y};' in menu
    key=49
    entries=[]
    for statement in menu.splitlines():
        if 'Var[228] +=' in statement:y+=int(statement.split()[-1].rstrip(';'))
        if 'Exprmode Var[100]' in statement:verb=119+int(re.search(r'120 \+ (\d+)',statement)[1])
        if 'VerbOps(Var[100]' in statement:
            assert 'SetXY(0,Var[228])' in statement and 'Key(Var[229])' in statement
            entries.append((verb,y,chr(key)))
        if 'Var[229]++' in statement:key+=1
        if 'VerbOps(121,' in statement:
            assert 'SetXY(0,210)' in statement and 'Key(' not in statement
            entries.append((121,210,None))
    assert entries==expected,entries
    assert [v for v,_,_ in entries]==list(range(120,int(last)+1))
print('Sala 89, paleta, siete capas, 23 textos y seis entradas de respuesta contrastados')

credits=check('SC_0127','loadRoom(0)','SetScreen(0,200)','000D: delay(30)',
    'unless (Local[0]) goto 007E','startSound(Var[92])','007E: InitCharset(4)',
    '0A6D: print','0A8F: unless (VAR_FIXEDDISK) goto 0A97','0A94: startSound(Var[76])',
    '0B53: print','0B7C: delay(60)','0B80: drawBox(0,0,319,199,0)','0B8B: delay(30)',
    '0B8F: delay(60)','0B93: drawBox(0,0,319,199,0)','0B9E: delay(30)','0BA2: goto 0B53')
assert 'stopSound(' not in credits
cards=json.loads((root/'game/creditos.json').read_bytes())
assert len(cards)==16
assert cards[0]['lines'][0][2]==cards[-4]['lines'][0][2]
normal=credits[credits.index('007E:'):]
assert normal[:normal.index('0A94:')].count('drawBox(')==len(cards)-4
waits=[int(v) for v in re.findall(r'delay\((\d+)\);',normal)]
assert waits==[value for card in cards for value in (2*card['ticks'],30)]+[60,30]
def delay(n):
    return 3*(n//6+1)
assert delay(30)+sum(delay(c['ticks']*2)+delay(30) for c in cards[:-4])==2670
assert delay(30)+sum(delay(c['ticks']*2)+delay(30) for c in cards[:-1])==3033
assert cards[-1]['ticks']==30 and sum(waits[-3:])==120
assert sum(map(delay,waits[-4:]))==102
print('SC 127, 16 tarjetas, cambio de tema en la decimotercera y bucle de 102 pasos')


def compare_speech(executable):
    """Despacha los 17 print de SC 135 y las seis elecciones de SC 146."""
    import subprocess
    from balbuceo import DS, Clock, prepare, pixels, require

    c = Clock()
    instruction = prepare(c)
    c.byte(0x4f78, 89)
    c.write(0x3b9c, 200)
    script = c.records[89, 'SC_0135'][2][6:]
    slots = {0x21f:1, 0x263:2, 0x4c3:1, 0x535:2, 0x59d:3, 0x5f4:4}
    frames = {}
    for offset in offsets:
        pc = int(offset, 16)
        ink = 13 if script[pc:pc+4] == b'\x14\xff\x01\x0d' else 15
        if pc in slots:
            # SC 17(5) dejó los verbos 120–128 en las ranuras 1–9.
            # Entregar el texto sin normalizar a getVerb(Local[1]).
            slot = slots[pc]
            label = script[pc+(8 if pc==0x535 else 9):].split(b'\0',1)[0]
            c.write(0x6242, 119+slot)
            c.write(0x6fee+4*slot, 0)
            c.write(0x6ff0+4*slot, 0x4100)
            c.cpu.mem_write(0x41006, label+b'\0')
            instruction(89, 146, 0x3d, 0x4a)
            if pc in (0x4c3,0x535):
                require(b'\xfe\x08@@@' in c.cpu.mem_read(DS+0x2fd2,len(label)), offset)
                require(c.word(0x5978)==(273 if pc==0x4c3 else 270), offset)
        else:
            end = script.index(0,pc+(10 if ink==13 else 8))+1
            instruction(89, 135, pc, end)
        frames['end'+offset] = pixels(c, pc, 92 if ink==13 else 220, 8, ink)[1:]
        c.write(0x5978, 0)
    seen = set()
    for row in subprocess.check_output([executable,'--retrato-vga'],text=True).splitlines():
        key, *data = row.split()
        require(list(map(int,data))==frames[key], ('retrato',key))
        seen.add(key)
    require(seen==frames.keys(), sorted(frames.keys()-seen))
    total = sum(len(f)-1 for f in frames.values())
    print('Coinciden SC 135 y SC 146,',len(seen),'intervenciones,',total,'píxeles y sus contadores.')


if __name__ == '__main__' and len(sys.argv)>1:
    compare_speech(sys.argv[1])
