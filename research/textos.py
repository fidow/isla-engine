"""Catálogo de referencia para migrar textos. No se usa durante el juego."""
from collections import defaultdict
from pathlib import Path
import json,re,sys

root=Path(__file__).resolve().parents[1]
def pages(value):
    def parameter(match):
        kind,low,high=map(int,match.groups())
        name={4:'numero',5:'verbo',6:'nombre',7:'texto'}[kind]
        return '{'+name+'_'+str(low+256*high)+'}'
    value=re.sub(r'\\25[45]\\00([4567])\\(\d{3})\\(\d{3})',parameter,value)
    for code,marker in {1:'\n',2:'{continuar}',3:'\f',8:'{espacio}'}.items():
        value=re.sub(r'\\25[45]\\00'+str(code),lambda m:marker,value)
    def symbol(match):
        n=int(match[1])
        if n==15:return '™'
        if n<32:return '{glifo_'+str(n)+'}'
        if n>=254:raise ValueError(value)
        return bytes([n]).decode('cp850')
    return re.sub(r'\\(\d{3})',symbol,value).split('\f')

catalog=defaultdict(list)
for row in (root/'src/dialogos.txt').read_text('utf8').splitlines():
    if row.startswith(';;'):continue
    block,text=row[1:].split(']',1)
    catalog[block].append(pages(text))

total=sum(map(len,catalog.values()))
assert total==4437
assert catalog['028:LS#0220'][1]==['Sí, sí, ya lo hemos visto.']
assert catalog['028:LS#0220'][2][-1]=='¿Cómo han ido las pruebas?'
target=root/'research/textos.json'
if '--check' in sys.argv:
    if json.loads(target.read_text('utf8'))!=catalog:raise SystemExit('Catálogo desactualizado')
else:
    target.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n','utf8')
print(total,'entradas en',len(catalog),'grupos,',sum(len(p) for g in catalog.values() for p in g),'páginas')
