"""Importación offline de los textos y parejas de esgrima de la sala 88."""
from pathlib import Path
import json,re,sys

root=Path(__file__).resolve().parents[1]
folder=next((root/'src/salas').rglob('LF_0088'))
catalog=json.loads((root/'research/textos.json').read_text('utf8'))

def script(n):
    return (folder/f'SC_{n:04}.sc').read_text('latin1')

def phrases(n,count):
    indices=list(map(int,re.findall(r'unless \(Local\[0\] == (\d+)\)',script(n))))
    assert indices==list(range(1,count+1))
    return dict(zip(indices,catalog[f'088:SC#{n:04}'],strict=True))

attacks=phrases(82,37)
replies=phrases(83,21)
# SC_0084 consulta tres posiciones por ataque. SC_0087 escribe la primera.
assert 'Local[0] * 3' in script(84) and '(Local[4] > 3)' in script(84)
table={}
loops=re.findall(r'Var\[100\] = \((\d+) \* 3\);.*?Local\[0\] = (\d+);.*?SetStringChar\(29,Var\[100\],Local\[0\]\);.*?Var\[100\] \+= 3;.*?Local\[0\]\+\+;.*?unless \(Local\[0\] > (\d+)\)',script(87),re.S)
assert len(loops)==2
for first,start,limit in loops:
    for offset,reply in enumerate(range(int(start),int(limit)+1)):
        table[int(first)+offset]=reply
assert set(table)==set(range(1,33))
# Verificar por separado las premisas de juego que usa game/dialogues/duelos.hpp.
def verify(number,*fragments):
    source=script(number)
    for fragment in fragments:
        assert fragment in source,(number,fragment)

verify(80,'33 - 17','16 - 1','Bit[263 + Var[239]] = 1','Bit[140 + Var[239]] = 1',
       'Bit[181 + Var[239]] = 1','Local[0] > 20')
verify(79,'getRandomNr(10)','Var[100] < Var[267]','Bit[222 + Var[240]] = 1')
verify(87,'Var[350] = 5','Var[350] = 3','Var[284] == 2','Var[284] == 3',
       'Bit[181 + Local[0]] = 0','Bit[263 + Local[0]] = 0')
verify(71,'Var[280]++','Var[281]++','Var[281] >= 3')
verify(76,'Var[240] == 20','Var[240] == 21','Var[280]++')
verify(77,'Var[239] == 37','Var[280]++','Bit[181 + Var[239]] = 1')
verify(157,'Bit[140 + Local[0]]','Bit[181 + Local[0]]','Local[0] > 37')
verify(158,'Bit[222 + Local[0]]','Local[0] > 21')
master=next((root/'src/salas').rglob('LF_0061/SC_0058.sc')).read_text('latin1')
assert 'Var[281] < 3' in master and 'Var[284] = 2' in master
names='saludo plumero portero aliento perro vomito carrera granjero cicatriz panales soplon inteligencia modales asiento palabras simios'.split()
data={
    'pairs':{key:dict(pirate=attacks[i],master=attacks[i+16],reply=replies[table[i]]) for i,key in enumerate(names,1)},
    'unresolvedMaster':attacks[33],
    'defaultAttacks':[attacks[i] for i in range(34,37)],
    'defaultReplies':[replies[i] for i in range(17,21)],
    'yieldAttack':attacks[37],
    'yieldReply':replies[21],
}
assert all(table[i]==table[i+16] for i in range(1,17))
path=root/'game/duelos.json'
if '--check' in sys.argv:
    saved=json.loads(path.read_text('utf8'))
    assert saved.keys()==data.keys() and saved['pairs'].keys()==data['pairs'].keys()
    assert all(v.keys()==data['pairs'][k].keys() for k,v in saved['pairs'].items())
else:
    with path.open('x',encoding='utf8') as out:
        json.dump(data,out,ensure_ascii=False,indent=2)
        out.write('\n')
print(len(attacks),'ataques,',len(replies),'respuestas,',len(table),'correspondencias. El ataque 33 no tiene réplica ganadora.')
