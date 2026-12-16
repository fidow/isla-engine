"""Recupera las dos animaciones cíclicas y la transición de la charca. Solo investigación."""
from pathlib import Path
import json,re,struct

root=Path(__file__).resolve().parents[1]
folder,=(root/'src/salas').glob('DISK_*/LE/LF_0040/RO')
script,=(root/'src/salas').glob('DISK_*/LE/LF_*/SC_0044.sc')
def read(p):
    return p.read_text('utf8')

objects={o['id']:o for o in json.loads(read(root/'game/rooms/0040.json'))['objects']}
def layer(key):
    obj=objects[key]
    png=root/f'assets/objects/0040-{key:04}.png'
    assert struct.unpack('>II',png.read_bytes()[16:24])==(obj['width'],obj['height']),key
    return dict(objeto=key,imagen=png.relative_to(root).as_posix(),origen=[obj['x'],obj['y']])

def cycle(local):
    code=read(folder/f'LS_{local:04}.sc')
    start=int(re.search(r'Local\[0\] = (\d+);',code)[1])
    end=int(re.search(r'Local\[0\] > (\d+)',code)[1])
    assert 'drawObject(Local[0],255,255)' in code and 'Local[0]++;' in code
    assert code.count('breakHere();')==1 and 'goto 0000;' in code
    layers=[layer(i) for i in range(start,end+1)]
    assert all(f['origen']==layers[0]['origen'] for f in layers)
    return dict(guion=local,esperas_por_fotograma=1,fotogramas=layers)

entry=read(folder/'EN.sc')
assert 'getState(567) == 1' in entry and 'setBoxFlags(2,128)' in entry
sequence=read(script).split('0154:')[1]
first=int(re.search(r'Local\[1\] = (\d+);',sequence)[1])
last=int(re.search(r'Local\[1\] > (\d+)',sequence)[1])
assert 'setState(Local[1],1)' in sequence
for key in [583,572,584,582]:
    assert f'setClass({key},[{152 if key in (583,572) else 24}])' in sequence
assert 'pickupObject(582)' in read(folder/'OC_0582.sc')
assert 'startScript(3,[])' in read(folder/'OC_0583.sc')
water=dict(estado=567,caja_bloqueada=2,capas=[layer(i) for i in range(first,last+1)],
           ciclos=[cycle(int(i)) for i in re.findall(r'startScript\((20[01]),',entry)],
           ocultos=[583,572],visibles=[layer(584)],al_recoger=layer(582))
assert len(water['ciclos'])==2
out=root/'research/charca.json'
out.write_text(json.dumps(water,ensure_ascii=False,indent=2)+'\n','utf8')
print(out)
