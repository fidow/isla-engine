"""Contrasta los textos editables del favor con los guiones extraídos del disco 8."""
import ast
import json
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1]
base = root/'src/salas/DISK_0008/LE/LF_0025/RO'
book = json.loads((root/'game/dialogues/playa.json').read_text('utf8'))
cpp = ''.join((root/'game/cinematics'/name).read_text('utf8') for name in ('favor.hpp','aldea.hpp'))
cpp += (root/'game/dialogues/favor.json').read_text('utf8')
pages_checked = options = 0
for script, suffix in [('LS_0213',''), ('LS_0216','Again'), ('OC_0310','Look')]:
    for line in (base/(script+'.sc')).read_text('utf8').splitlines():
        if 'Text(' not in line:
            continue
        pages = [ast.literal_eval('b'+v).decode('cp850').replace(chr(15),'').replace('^','…')
                 for v in re.findall('"[^"]*"',line)]
        if not ''.join(pages).strip():
            continue
        if pages_checked < 7:
            assert pages == [book['villageFavor'][pages_checked]], line
        else:
            key = suffix + line[:4]
            assert book['favor'+key] == pages and key+'"' in cpp, key
        pages_checked += len(pages)
        options += 'VerbOps' in line
assert (pages_checked, options) == (105, 28)
print(f'OK {pages_checked} páginas incluidas {options} opciones')
