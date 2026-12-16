"""Compara el trazado del editor con engine/navigation/path.hpp en los mapas base."""
import json,random,subprocess,sys
from pathlib import Path
from tempfile import TemporaryDirectory
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from editor.servidor import room_ids
from editor.caminos import preview,PathError,connections,apply_paths,direct_links,rebuild_routes
from copy import deepcopy

def maps():
    for room in room_ids:
        scene=json.loads((root/'game/rooms'/f'{room}.json').read_text('utf8'))
        yield room,scene
        if room=='0039':continue
        shapes=[a['corners'] for a in scene['areas']]
        source,x,y=next((i,x,y) for i,a in enumerate(scene['areas']) if not a['flags']&128
                        for x,y in a['corners'] if 0<=x<scene['width'] and 0<=y<scene['height'])
        u=x+9 if x+9<scene['width'] else x-9
        v=y+7 if y+7<scene['height'] else y-7
        rectangle=[[x,y],[u,y],[u,v],[x,v]]
        extended=deepcopy(scene)
        apply_paths(extended,shapes+[rectangle],[[source,len(shapes),True]],[source])
        assert extended['areas'][:-1]==scene['areas']
        assert direct_links(extended)==direct_links(scene)|{(source,len(shapes))}
        yield room,extended
        if len(scene['areas'])<2:continue
        original=direct_links(scene)
        copy=deepcopy(scene)
        rebuild_routes(copy,original)
        assert scene['routes']==copy['routes'],room
        for opened in (True,False):
            candidate=next(((a,b) for a,b,state in connections(scene,shapes) if state!=opened),None)
            if candidate is None:continue
            a,b=candidate
            changed=deepcopy(scene)
            apply_paths(changed,shapes,[[a,b,opened]])
            assert direct_links(changed)==original^{candidate}
            yield room,changed

def prepare():
    rng=random.Random(560)
    data=[]
    cases=[]
    for room,scene in maps():
        areas=scene['areas']
        if not any(not a['flags']&128 for a in areas):continue
        data.append(len(areas))
        for a in areas:
            data.extend(v for point in a['corners'] for v in point)
            data.append(a['flags'])
        data.append(len(scene['routes']))
        for row in scene['routes']:
            data.append(len(row))
            data.extend(v for rule in row for v in rule)
        data.append(60)
        for _ in range(60):
            points=[[rng.randrange(scene['width']),rng.randrange(scene['height'])] for _ in range(2)]
            data.extend(points[0]+points[1])
            try:expected=preview(scene,points)['path']
            except PathError:expected=[]
            cases.append((room,points,expected))
    return ' '.join(map(str,data)),cases

def compare(exe):
    data,cases=prepare()
    result=subprocess.run([exe],input=data,capture_output=True,text=True,check=True)
    lines=result.stdout.splitlines()
    assert len(lines)==len(cases)
    errors=[]
    for line,(room,points,expected) in zip(lines,cases):
        values=list(map(int,line.split()))
        actual=[values[i:i+2] for i in range(0,len(values),2)]
        if expected!=actual:errors.append((room,points,expected,actual))
    if errors:raise AssertionError((len(errors),errors[:3]))
    print('OK',len(cases),'rutas en',len(set(c[0] for c in cases)),'salas')

if __name__=='__main__':
    if len(sys.argv)>1:compare(sys.argv[1])
    else:
        with TemporaryDirectory() as work:
            exe=Path(work)/'caminos'
            subprocess.run(['c++','-std=c++20','-I.', 'tests/contrastar_caminos.cpp','-o',exe],cwd=root,check=True)
            compare(exe)
