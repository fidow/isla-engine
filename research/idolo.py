"""Control del segundo robo y de las cinco explicaciones del vestíbulo."""
from pathlib import Path
import json,re,sys

root=Path(__file__).resolve().parents[1]
src=root/'src/salas'
texts=json.loads((root/'research/textos.json').read_text('utf8'))
def read(path):
    return next(src.rglob(path)).read_text('latin1')
def check(data,*parts):
    pos=0
    for part in parts:
        pos=data.index(part,pos)+len(part)

theft=read('LF_0053/RO/LS_0211.sc')
landing=read('LF_0053/RO/LS_0215.sc')
trial=read('LF_0053/RO/LS_0212.sc')
portrait=read('LF_0023/SC_0116.sc')
check(theft,'startScript(213,[])','beginOverride()','setOwnerOf(890,14)','setOwnerOf(891,14)',
      'pickupObject(884)','setOwnerOf(893,14)','setState(633,0)','pickupObject(884)',
      'setOwnerOf(890,14)','setOwnerOf(891,14)','setOwnerOf(893,14)','setState(633,0)',
      'startScript(215,[])','startScript(212,[])')
check(landing,'Costume(88)','putActor(8,547,28)','drawObject(887,255,255)','animateCostume(8,6)',
      'putActorInRoom(12,53)','putActor(12,515,20)','animateCostume(12,13)','startSound(34)',
      'putActorInRoom(12,0)','delay(45)','animateCostume(8,7)','putActorInRoom(8,0)',
      'putActor(VAR_EGO,460,120)')
assert landing.split('startSound(34);',1)[1].split('putActorInRoom(12,0);',1)[0].count('breakHere();')==6
check(trial,'Costume(23)','Costume(77)','putActor(VAR_EGO,325,131)','putActor(9,375,131)',
      'Bit[419] = 1','putActor(10,540,28)','walkActorTo(10,400,131)','startScript(116,[])')
check(portrait,'loadRoom(23)','setState(943,0)','putActorInRoom(VAR_EGO,53)','putActor(VAR_EGO,365,131)')
for i in range(5):
    check(trial,f'Var[193] == {120+i}',f'Var[272] = {i}',f'Var[272] == {i}')
    check(portrait,f'Var[272] == {i}')
for i in range(4):assert portrait.count(f'Var[193] == {120+i}')==3
speech=texts['053:LS#0212']
closeup=texts['023:SC#0116']
branches=[dict(choice=speech[14+i],sheriff=speech[22+2*i],governor=speech[23+2*i],
               portrait=closeup[1+i]) for i in range(5)]
rounds=[closeup[i:i+4] for i in [6,12,20]]
data=dict(branches=branches,rounds=rounds,returnLine=closeup[31])
out=root/'research/idolo.json'
if '--check' in sys.argv:
    assert data==json.loads(out.read_text('utf8'))
else:
    with out.open('x',encoding='utf8') as file:
        json.dump(data,file,ensure_ascii=False,indent=2)
        file.write('\n')
if '--comparar' in sys.argv:
    story=json.loads((root/'game/dialogues/carcel.json').read_text('utf8'))
    code=(root/'game/cinematics/idolo.hpp').read_text('utf8')
    check(code,'flash=Clock::cycles(6)','landing=Clock::cycles(21)+Clock::delay(45)',
          'void window(','fx.pose=13','fx.pos={515,20}','effects.play(sounds::effect0034)',
          'void land(','{460,120}','if(tick==flash)fx.hide()')
    verbs={3:'Dar',8:'Usar',11:'Coger',60:'Tirar'}
    links={129:'en',130:'con',131:'en',132:'a'}
    names={i:texts[f'053:ON#{i:04}'][0][0].rstrip('@') for i in (890,891,941,942,884)}
    names[893]=texts['031:OC#0893'][0][0]
    actions=[]
    for line in theft.splitlines():
        change=re.search(r'setObjectName\((\d+),"([^"]+)"\)',line)
        if change:
            value=change[2].encode().decode('unicode_escape').encode('latin1').decode('cp850')
            names[int(change[1])]=value
        action=re.search(r'startScript\(218,\[([\d,]+)\]',line)
        if action:
            verb,subject,*pair=map(int,action[1].split(','))
            words=[verbs[verb],names[subject]]
            if pair:words.append(links[pair[0]]+' '+names[pair[1]])
            actions.append(words)
    keys=re.findall(r'[{]Order,\d+,"(\w+)"',code)
    for k,v in zip(keys,actions,strict=True):assert story[k]==v,(k,story[k],v)
    assert story['escape']==texts['053:LS#0215'][0]
    assert story['cheer']==texts['053:LS#0211'][1]
    print(len(keys),'órdenes verificadas')
    content=json.loads((root/'game/dialogues/gobernadora.json').read_text('utf8'))
    program=(root/'game/cinematics/gobernadora.hpp').read_text('utf8')
    assert list(content.values())==[pages for pages in speech+closeup if any(t.strip() for t in pages)]
    def table(name):
        block=program.split(name,1)[1].split('};',1)[0]
        return [re.findall(r'"([a-zA-Z]+)"',row) for row in block.splitlines() if '"' in row]
    for row,branch in zip(table('excuses[]='),branches,strict=True):
        assert [content[k] for k in row]==list(branch.values()),row
    for row,options in zip(table('replies[][4]='),rounds,strict=True):
        assert [content[k] for k in row]==options,row
    check(read('LF_0023/RO/LS_0200.sc'),'drawObject(955','drawObject(956','drawObject(955','drawObject(954')
    print(len(content),'intervenciones verificadas, incluidas las opciones y réplicas')
print(len(branches),'explicaciones y',len(rounds),'rondas en primer plano')
