"""Cruza respuestas literales de OC con el catálogo y los diálogos editables."""
import ast,csv,hashlib,io,json,re,sys
from collections import defaultdict
from pathlib import Path

root=Path(__file__).resolve().parents[1]
def direct(lines):
    header=bytes.fromhex(lines[0].removeprefix('header '))
    if header[4:6]!=b'OC':raise ValueError('Se esperaba OC')
    code={}
    for index,line in enumerate(lines[2:],2):
        match=re.fullmatch(r'([0-9A-F]{4}): (.+)',line)
        if match and index+1<len(lines) and re.fullmatch(r'[0-9A-F]{4}: halt\(\);',lines[index+1]):
            code[int(match[1],16)]=match[2]
    pos=19
    while header[pos]:
        verb=header[pos]
        offset=int.from_bytes(header[pos+1:pos+3],'little')
        pos+=3
        match=re.fullmatch(r'printEgo\(\[Text\((.+)\)\]\);',code.get(offset,''))
        if not match:continue
        parts=match[1].split(' + wait() + ')
        if not all(re.fullmatch(r'"(?:[^"\\]|\\[\\"]|\\x[0-9A-Fa-f]{2})*"',p) for p in parts):continue
        pages=tuple(ast.literal_eval(p).encode('latin1').decode('cp850') for p in parts)
        if any(any(ord(c)<32 for c in page) for page in pages):continue
        yield verb,offset,pages

def audit():
    catalogue=json.loads((root/'research/textos.json').read_bytes())
    editable=defaultdict(list)
    for path in sorted((root/'game/dialogues').glob('*.json')):
        data=json.loads(path.read_bytes())
        if not isinstance(data,dict):continue
        for key,pages in data.items():
            if isinstance(pages,list) and all(isinstance(s,str) for s in pages):
                editable[tuple(pages)].append(path.stem+'.'+key)
    # Las tablas de varias intervenciones se usan por porciones. Conservar
    # aparte las referencias de página y las dos convenciones tipográficas.
    def excerpts(pages):
        norm=lambda s:s.replace('`','"').replace('^','…')
        needle=tuple(map(norm,pages))
        for texts,keys in editable.items():
            for i in range(len(texts)-len(pages)+1):
                group=texts[i:i+len(pages)]
                if tuple(map(norm,group))==needle:
                    for key in keys:yield f'{key}[{i}:{i+len(pages)}]'
    results=[]
    with (root/'research/cobertura.csv').open(encoding='utf8') as f:
        for record in csv.DictReader(f):
            if not record['bloque'].startswith('OC_'):continue
            raw=(root/record['origen']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=record['sha256']:raise ValueError(record['origen'])
            room=int(record['sala_de_archivo'])
            obj=int(record['bloque'][3:])
            key=f'{room:03}:OC#{obj:04}'
            for verb,offset,pages in direct(raw.decode('utf8').splitlines()):
                # En los listados la comilla doble del juego se representa con un acento grave.
                variants=catalogue.get(key,[])
                if list(pages) not in variants:
                    pages=tuple(page.replace(chr(96),'"') for page in pages)
                    if list(pages) not in variants:continue
                results.append(dict(sala=room,objeto=obj,verbo=verb,inicio=f'{offset:04X}',
                    bloque=record['estado'],claves=editable.get(pages,[]),
                    fragmentos=[] if pages in editable else sorted(excerpts(pages))))
    return sorted(results,key=lambda r:(r['sala'],r['objeto'],r['verbo']))

if __name__=='__main__':
    rows=audit()
    output=Path(__file__).with_name('respuestas.csv')
    text=io.StringIO()
    writer=csv.DictWriter(text,fieldnames=rows[0],lineterminator='\n')
    writer.writeheader()
    for row in rows:
        writer.writerow({**row,'claves':'|'.join(row['claves']),'fragmentos':'|'.join(row['fragmentos'])})
    if '--check' in sys.argv:
        if output.read_text('utf8')!=text.getvalue():raise SystemExit('Índice de respuestas desactualizado')
    else:output.write_text(text.getvalue(),'utf8')
    print(len(rows),'respuestas literales,',sum(bool(r['claves']) for r in rows),'con clave exacta,',
          sum(bool(r['fragmentos']) for r in rows),'con referencia de páginas')
