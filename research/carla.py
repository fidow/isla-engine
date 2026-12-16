"""Extrae las intervenciones de Carla y comprueba el acceso a la prueba."""
import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=json.loads((root/'research/textos.json').read_text('utf8'))
folder=next((root/'src/salas').rglob('LF_0061'))
def verify(name,*terms):
    data=(folder/name).read_text('latin1')
    for term in terms:
        assert term in data,(name,term)
verify('SC_0058.sc','loadRoom(62)','drawObject(723','getObjectOwner(402)','unless (Bit[19])',
       'unless (Var[281] < 3)','Var[283]++','Var[284] = 2')
verify('SC_0113.sc','loadRoom(44)','startScript(70,[1,58])','unless (Var[282] == 1)',
       'Bit[20] = 1','pickupObject(721)','startScript(68,[1])','chainScript(61,[])')
verify('RO/LS_0201.sc','Costume(25),TalkColor(10)','putActor(5,384,75)','startScript(200,[],F)')
def ordered(path,*terms):
    source=path.read_text('latin1')
    pos=0
    for term in terms:
        start=source.find(term,pos)
        assert start!=-1,(path,term)
        pos=start+len(term)
    return source
ordered(folder/'RO/EN.sc','isScriptRunning(64)','Resource.loadScript(121)',
        '0073: VAR_RESULT = isScriptRunning(64)','unless (VAR_RESULT)','startScript(121,[],F)')
inside=folder.parent/'LF_0044/RO'
ordered(inside/'EN.sc','isScriptRunning(136)','unless (VAR_RESULT)','unless (VAR_FIXEDDISK)',
        'Resource.lockCostume(68)','Resource.loadCostume(68)')
ordered(inside/'EX.sc','Resource.unlockCostume(68)')
turns=(folder/'RO/LS_0200.sc').read_text('latin1')
assert re.findall(r'animateCostume\(5,(\d+)\);\s+\w+: breakHere\(\);',turns)==['249','250','248','251']
assert 'goto 0000;' in turns
visit=ordered(folder/'SC_0121.sc','cutscene([2])','stopSound(Var[93])',
    'walkActorTo(VAR_EGO,202,137)','panCameraTo(304)','WaitForActor(VAR_EGO)','WaitForCamera()',
    'animateCostume(VAR_EGO,246)','print(VAR_EGO','animateCostume(VAR_EGO,247)',
    'isScriptRunning(64)','unless (!VAR_RESULT) goto 004C','beginOverride()','goto 0350',
    *(['breakHere()']*5),'stopScript(200)','animateCostume(5,244)','breakHere()','breakHere()',
    'putActorInRoom(5,44)','putActor(5,184,123)','putActorInRoom(11,44)','putActor(11,134,123)',
    'loadRoom(44)','startScript(17,[1])','breakHere()','breakHere()','print(11,','print(5,','WaitForMessage()',
    'unless (!Bit[325]) goto 0265','Bit[325] = 1','goto 032C','0265: print(11,',
    '032C: WaitForMessage()','032E: print(5,','0350: endOverride()',
    'putActorInRoom(5,61)','putActor(5,384,75)','putActorInRoom(11,61)','putActor(11,370,75)',
    'loadRoom(61)','startScript(17,[2])','setCameraAt(288)','startScript(200,[])','endCutscene()',
    'delay(60)','setClass(11,[150,148])','walkActorTo(11,475,83)','delay(60)','actorFollowCamera(VAR_EGO)')
assert re.findall(r'print\((\w+),',visit)==['VAR_EGO','11','5','11','5','11','5','11','11','5','11','5']
room=json.loads((root/'game/rooms/0061.json').read_bytes())
assert next(obj['approach'] for obj in room['objects'] if obj['id']==720)==[370,75]
assert room['width']==464 and room['width']<475
lines={}
def group(key,labels):
    for name,pages in zip(labels.split(),src[key],strict=True):
        if name=='-':
            assert not any(text.strip() for text in pages)
            continue
        assert name not in lines and all(text.strip() for text in pages)
        lines[name]=pages
group('061:OC#0720','meditating badIdea')
group('061:SC#0113','satisfied proof lesson')
group('044:ON#0721','shirt')
group('044:OC#0721','read care')
group('061:SC#0061','''already what leave good rematch friends abducted go laugh - away
    ridiculous whatIsIt ohNo ugly rescue crew dock - goodAgain''')
visit_keys='hide hello goAway business excuse true tired loss boy look love really'
group('061:SC#0121',visit_keys)
for key,statement in zip(visit_keys.split(),re.findall(r'print\(\w+,\[Text\((.*?)\)\]\);',visit),strict=True):
    pages=[json.loads(page).encode('latin1').decode('cp850').replace('\x0f','™')
           for page in statement.replace(r'\x',r'\u00').split(' + wait() + ')]
    assert lines[key]==pages,key
group('061:SC#0136','''show shock terrible sailing join meet - reject''')
path=root/'game/dialogues/carla.json'
if '--check' in sys.argv:
    edited=json.loads(path.read_text('utf8'))
    assert edited.keys()==lines.keys()
    assert all(isinstance(pages,list) and pages and all(p.strip() for p in pages) for pages in edited.values())
    for key in visit_keys.split():
        assert edited[key]==lines[key],key
    assert sum(len(lines[key]) for key in visit_keys.split())==19
else:
    with path.open('x',encoding='utf8') as out:
        json.dump(lines,out,ensure_ascii=False,indent=2)
        out.write('\n')
print(len(lines),'intervenciones de la residencia, el combate y la tripulación')
