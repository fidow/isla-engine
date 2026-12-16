"""Importación inicial de LS_0202. Los cambios se hacen en game/dialogues."""
import json,re
from pathlib import Path
root=Path(__file__).resolve().parents[1]
names="""askGovernor lostGovernor alreadyAnswered busy party nightlife riddle novel joke
help familiar frightened askName introduce correctName complain alias here profession
askVisitors leave ambition goodPlace stupidName worseName agreeAlias wrongName
shoutName whatever hereReply occupation duties visitors askIdentity spellName complainAgain
visitorsQuestion blind hereAgain farewell expected sheriff hereReplyAgain oh
saidThat shoes suggestions silence luck""".split()
lines=[s.partition(']')[2] for s in (root/'src/dialogos.txt').read_text('utf8').splitlines() if s.startswith('[038:LS#0202]')]
def decode(s):
    s=s.replace(r'\255\007\030\000','{apellido}').replace(r'\254\008    ','').replace(r'\015','™')
    return re.sub(r'\\(\d{3})',lambda m:bytes([int(m[1])]).decode('cp850'),s)
data={key:list(map(decode,s.split(r'\255\003'))) for key,s in zip(names,lines,strict=True) if key!='silence'}
(root/'game/dialogues/vigia.json').write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
