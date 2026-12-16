"""Extrae las intervenciones de Carla y comprueba el acceso a la prueba."""
import json,sys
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
verify('RO/LS_0201.sc','Costume(25)','putActor(5,384,75)')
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
group('061:SC#0121','''hide hello goAway business excuse true tired loss boy look love really''')
group('061:SC#0136','''show shock terrible sailing join meet - reject''')
path=root/'game/dialogues/carla.json'
if '--check' in sys.argv:
    edited=json.loads(path.read_text('utf8'))
    assert edited.keys()==lines.keys()
    assert all(isinstance(pages,list) and pages and all(p.strip() for p in pages) for pages in edited.values())
else:
    with path.open('x',encoding='utf8') as out:
        json.dump(lines,out,ensure_ascii=False,indent=2)
        out.write('\n')
print(len(lines),'intervenciones de la residencia, el combate y la tripulación')
