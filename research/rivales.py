"""Importa la configuración de los viajeros de Mêlée sin ejecutar SCUMM."""
import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
src=json.loads((root/'research/textos.json').read_text('utf8'))
script=next((root/'src/salas').rglob('SC_0110.sc')).read_text('latin1')
profiles={}
for code,body in re.findall(r'unless \(Local\[0\] == ([2-7])\).*?;\n(.*?goto 01A5;)',script,re.S):
    def group(pattern):
        return int(re.search(pattern,body)[1])
    costume=group(r'Costume\((\d+)\)')
    assert costume==87
    talk,idle=map(int,re.search(r'TalkAnimNr\((\d+),(\d+)\)',body).groups())
    palette={k:int(v) for k,v in re.findall(r'Palette\((\d+),(\d+)\)',body)}
    profiles[code]=dict(skill=group(r'Var\[267\] = (\d+)'),costume=costume,
                        ink=group(r'TalkColor\((\d+)\)'),talk=talk,idle=idle,palette=palette)
assert set(profiles)==set('234567')
assert [profiles[str(i)]['skill'] for i in range(2,8)]==[7,8,6,7,4,4]
def subset(key,labels):
    return {k:[p.replace('\n',' ').replace('{numero_281}','{victorias}') for p in pages]
            for k,pages in zip(labels.split(),src[key],strict=True) if k!='-'}
encounters={
    **subset('085:LS#0202','dirty smelly bloody ugly'),
    **subset('049:LS#0200','''gutter risk leaveRoad important night speech roads challenge coins sorry
        hope pirateTalk tired spare mints obvious liar never apprentice lastCoin'''),
    **subset('088:SC#0071','- - yieldFirst yieldAgain uncle trick lostSword monkey win ready surrender'),
    **subset('088:SC#0079','- - rookie laugh classes repeated - invalid - - - - - -'),
    **subset('061:SC#0058','''dare denied return again - speak name jackets retry understood fresh remember
        doubt honest yes - unarmed face newspaper hopeless one barely wins enough finish score uh really
        agree defend well see ethics refuse truth size stock'''),
}
# SC 76 inserta la réplica elegida entre las dos partes de la frase.
repeat,=src['088:SC#0076'][0]
prefix,suffix=repeat.replace('"','`').split('{texto_24}')
encounters.update(repeatPrefix=[prefix],repeatSuffix=[suffix])
for path,data in [(root/'game/rivales.json',profiles),(root/'game/dialogues/esgrima.json',encounters)]:
    if '--check' in sys.argv:
        saved=json.loads(path.read_text('utf8'))
        assert saved==data,(path,sorted(key for key in saved.keys()|data.keys() if saved.get(key)!=data.get(key)))
    else:
        with path.open('x',encoding='utf8') as out:
            json.dump(data,out,ensure_ascii=False,indent=2,sort_keys=path.stem=='rivales')
            out.write('\n')
print(len(profiles),'variantes y',len(encounters),'intervenciones')
