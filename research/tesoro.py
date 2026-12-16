"""Contrasta la excavación con los listados y recursos editables, sin escribirlos."""
import json,re
from pathlib import Path

root=Path(__file__).resolve().parents[1]
folder=next((root/'src/salas').rglob('LF_0064/RO'))
entry=(folder/'EN.sc').read_text('utf8')
script=(folder/'LS_0200.sc').read_text('utf8')
assert 'stopSound(Var[86])' in entry and 'getObjectOwner(410)' in entry
assert re.findall(r'Resource.loadSound\((\d+)\)',entry)==['59','60']
assert re.findall(r'Costume\(43\),Sound\((\d+)\)',script)==['59','59','60']
assert re.findall(r'delay\((\d+)\)',script)==['180','120','180','40','120']
assert re.findall(r'panCameraTo\((\d+)\)',script)==['160','336','160','336']
assert re.findall(r'animateCostume\(VAR_EGO,(\d+)\)',script)==[
    '246','6','2','11','3','7','8','3','6','2','250','9','8','7','246']
steps=dict(re.findall(r'^([0-9A-F]{4}): (.+)$',script,re.M))
for at,count in [(0x39,7),(0xDB,3),(0x11B,5),(0x124,4),(0x12C,4),(0x17A,7),(0x1F8,10),(0x206,7)]:
    assert all(steps[f'{at+i:04X}']=='breakHere();' for i in range(count))
    assert steps[f'{at+count:04X}']!='breakHere();'
assert steps['0007']=='goto 01AF;' and steps['01B9']=='goto 01BE;'
assert steps['0219']=='pickupObject(729);' and steps['0220']=='startScript(68,[3]);'
def read(path):return json.loads((root/path).read_bytes())
texts=read('game/dialogues/tesoro.json')
original=read('research/textos.json')['064:LS#0200']
assert [texts[key] for key in 'quick later bottom wow shirt size refill muchLater'.split()]==original[:-1]
tracks=read('assets/animations/0043.json')['actions']
for action,count in [(2,6),(6,7),(8,10),(7,7)]:
    assert len(tracks[str(action*4+2)]['0']['frames'])==count
for sound in [59,60]:
    assert read(f'assets/sounds/{sound:04}.json')['voices']
print('OK excavación, ocho textos, pausas, traje 43, efectos 59 y 60 y entrega de la camiseta')
