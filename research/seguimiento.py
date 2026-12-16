"""Comprueba la ruta original de SC 64 y sus condiciones de sonido y acceso."""
import csv
from pathlib import Path
import re

base = Path(__file__).resolve().parent
with (base/'cobertura.csv').open(encoding='utf8') as file:
    paths = {(int(row['sala_de_archivo']), row['bloque']): base.parent/row['origen']
             for row in csv.DictReader(file)}

def check(room, block, *tokens):
    source = paths[room, block].read_text('latin1')
    pos = 0
    for token in tokens:
        start = source.find(token, pos)
        assert start != -1, (room, block, token)
        pos = start + len(token)
    return source

check(30, 'LS_0211', 'unless (!Bit[89]) goto 112F;', '1129: startScript(64,[34]);')
check(30, 'LS_0204', 'isScriptRunning(64)', 'stopScript(64)')
check(30, 'LS_0207', 'stopScript(64)')
script = check(30, 'SC_0064', 'Local[5] = 0;', 'Local[10] = 28;', '027B: stopScript(0)',
               'VAR_TMR_2 = 0', 'setClass(11,[Local[6]])', 'classOfIs(11,[150])',
               'setClass(11,[149])', 'WalkSpeed(2,2),Palette(4,8)', 'WalkSpeed(8,2)',
               'putActor(11,Local[7],Local[8])', 'animateCostume(11,Local[9])',
               'unless (VAR_ROOM == Local[0]) goto 0355', 'walkActorToObject(11,Local[5])',
               'walkActorTo(11,Local[3],Local[4])', 'Bit[539]', 'VAR_ROOM == 209',
               '!Bit[546]', 'startObject(662,6,[])', 'getState(502) == 0',
               'walkActorToObject(11,668)', 'getActorFacing(11)', 'VAR_RESULT == 3',
               'animateCostume(11,2)', 'animateCostume(11,6)', *(['breakHere()']*4),
               'VAR_ROOM == 61', 'stopScript(0)', 'startScript(64,[Local[1]],F)',
               '0355: breakHere()', 'unless (VAR_TMR_2 > Local[2]) goto 02D2',
               'putActorInRoom(11,0)', 'stopSound(Var[93])')
parts = re.split(r'unless \(Local\[0\] == (\d+)\) goto \w+;', script.split('027B: stopScript')[0])
route = []
for room, branch in zip(parts[1::2], parts[2::2]):
    values = {5: 0, 10: 28}
    values.update((int(k), int(v)) for k,v in re.findall(r'Local\[(\d+)\] = (\d+);', branch))
    seconds = int(re.search(r'Local\[2\] = \(60 \* (\d+)\)', branch)[1])
    target = values[5] or (values[3], values[4])
    route.append((int(room), values[1], seconds, values[7], values[8], target,
                  values.get(9), values[6], values[10]))
# Sala, siguiente, plazo, x, y, objeto o punto, orden de traje, clase, traje
assert route == [
    (34,35,30,744,125,442,249,22,28),
    (35,33,30,242,136,458,249,22,28),
    (33,85,60,774,134,435,248,22,28),
    (85,218,60,66,106,866,None,22,3),
    (218,215,30,154,93,(154,74),251,150,28),
    (215,203,30,255,85,666,251,150,28),
    (203,202,30,284,110,668,249,150,28),
    (202,205,30,265,110,668,249,150,28),
    (205,217,30,46,120,669,248,150,28),
    (217,209,30,154,84,(154,74),251,150,28),
    (209,61,30,111,125,662,249,22,28),
    (61,0,30,160,135,720,249,22,28)
], route

header = (base.parent/'game/rooms/seguimiento.hpp').read_text('utf8')
legs = [tuple(map(int, row)) for row in re.findall(
    r'\{(\d+),\{(\d+),(\d+)\},(\d+)\}', re.sub(r'\s+', '', header))]
assert legs == [(room,x,y,target if isinstance(target,int) else 0)
                for room,_,_,x,y,target,*_ in route], legs

check(34, 'EN', 'isScriptRunning(64)', 'VAR_VERB_SCRIPT = 201')
check(34, 'LS_0201', 'Local[0] == 2', 'Var[108] == 442', 'Var[107] == 10',
      'startScript(202,[])', 'goto 001E', 'stopSound(Var[93])', 'chainScript(4,')
check(34, 'LS_0202', 'isScriptRunning(64)', 'unless (VAR_RESULT)', 'isSoundRunning(Var[93])',
      'unless (!VAR_RESULT)', 'startSound(Var[93])')
check(34, 'EX', 'isScriptRunning(120)', 'unless (VAR_RESULT)', 'stopSound(Var[93])', 'VAR_VERB_SCRIPT = 4')
check(85, 'EN', 'isSoundRunning(Var[93])', 'unless (!VAR_RESULT)', 'startSound(Var[89])')
check(85, 'OC_0994', 'isScriptRunning(64)', 'startScript(64,[61],F)')
check(58, 'EN', 'isScriptRunning(64)', 'unless (!VAR_RESULT)', 'startSound(Var[86])')
check(58, 'OC_0666', 'VAR_ROOM == 215', 'getObjectOwner(449)', 'isScriptRunning(64)',
      'unless (!Bit[401])', 'Bit[401] = 1', 'loadRoomWithEgo(666,203')
check(58, 'LS_0205', 'isSoundRunning(Var[93])', 'Var[163] = Var[93]', 'Var[163] = Var[86]', 'stopSound(Var[163])')
for name in ('LS_0203','LS_0204'):
    check(58, name, 'startSound(37)', 'delay(30)', 'startSound(Var[163])')
check(61, 'EN', '0073: VAR_RESULT = isScriptRunning(64)', 'startScript(121,[],F)')
check(61, 'SC_0121', 'stopSound(Var[93])', 'isScriptRunning(64)')
print(len(route), 'tramos de SC 64 verificados, con acceso, puente y música')
