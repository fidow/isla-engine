from pathlib import Path
import json,re
root=Path(__file__).resolve().parents[1]
lines=[]
for line in (root/'src/dialogos.txt').read_text('utf8').splitlines():
    if not line.startswith('[038:LS#0203]'):continue
    pages=line.split(']',1)[1].split(r'\255\003')
    if not pages[0].strip():continue
    lines.append([re.sub(r'\\(\d{3})',lambda m:bytes([int(m[1])]).decode('cp850'),page) for page in pages])
target=root/'game/dialogues/mirador.json'
target.parent.mkdir(exist_ok=True,parents=True)
target.write_text(json.dumps(lines,ensure_ascii=False,indent=2)+'\n',encoding='utf8')
