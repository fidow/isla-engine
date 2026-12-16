"""Textos iniciales del vendedor y el mapa de baile."""
from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
src=json.loads((root/'research/textos.json').read_text('utf8'))
names="""returning unique backWithMoney hope justMap cousin repeatCode forget file see bet hush
sven what no code barber - idiot close enough limes tool ah business buy only rare veryRare hundred -
broke accept decline goodbye goodChoice leave noMoney""".split()
out={k:p for k,p in zip(names,src['035:LS#0218'],strict=True) if k!='-'}
for i,line in enumerate(src['063:EN#0063']):out['dance'+str(i)]=line
for key,pages in zip(['dock','bar','shop','wet','coast','tricked','lessons'],src['063:SC#0120'],strict=True):
    out[key]=[s.replace('\n',' ') for s in pages]
(root/'game/dialogues/vendedor.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n','utf8')
