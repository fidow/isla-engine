"""Contrasta en CAE2 extremos, interiores y prolongaciones de rampas VGA."""
from collections import Counter
import json
from math import gcd
import subprocess
import sys

from marcha import ROOT, prepare, require
from sonda_cuevas import project


def samples(areas):
    for i, area in enumerate(areas):
        segment = {tuple(p) for p in area['corners']}
        if len(segment)!=2 or area['flags']&128:
            continue
        (ax,ay),(bx,by) = sorted(segment)
        count = gcd(bx-ax,by-ay)
        for t in range(-1,count+2):
            x = ax+t*(bx-ax)//count
            y = ay+t*(by-ay)//count
            kind = 'exterior' if t<0 or t>count else 'extremo' if t in (0,count) else 'interior'
            yield i,x,y,kind


def check(exe):
    data = []
    expected = []
    groups = Counter()
    for path in sorted((ROOT/'game/rooms').glob('[0-9][0-9][0-9][0-9].json')):
        room = int(path.stem)
        areas = json.loads(path.read_bytes())['areas']
        points = list(samples(areas))
        if not points:
            continue
        dos = prepare(1,1,1,room,0)
        data.append(f'{len(areas)} {len(points)}')
        for area in areas:
            coords = [n for p in area['corners'] for n in p]
            data.append(' '.join(map(str,[area['flags'],*coords])))
        for i,x,y,kind in points:
            data.append(f'{x} {y}')
            expected.append(((room,i,x,y,kind),project(dos,x,y)))
            groups[kind]+=1
    result = subprocess.check_output([exe],input='\n'.join(data)+'\n',text=True).splitlines()
    require(len(result)==len(expected), len(result))
    diff = [(q,ref,row) for (q,ref),row in zip(expected,result)
            if ref!=tuple(map(int,row.split()))]
    print('Salas',len({q[0] for q,ref in expected}), 'rampas',
          len({q[:2] for q,ref in expected}),dict(groups))
    require(not diff,(len(diff),diff[:10]))
    print(len(result),'proyecciones de posición y área iguales en CAE2 y scriptFloor')


if __name__ == '__main__':
    check(sys.argv[1])
