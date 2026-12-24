"""Prueba controlada de ajuste y tinta de los mensajes sencillos de actor."""
from itertools import islice
import subprocess
from reloj_mirador import ROOT, require
from texto_actores import reference
from collections import Counter
import json,re,sys


def texts(value):
    if isinstance(value,dict):
        for v in value.values():
            yield from texts(v)
    if isinstance(value,list):
        for v in value:
            yield from texts(v)
    if isinstance(value,str):
        yield value


def cases(records, missing=None):
    strings = set()
    for path in (ROOT/'game/dialogues').rglob('*.json'):
        strings.update(texts(json.loads(path.read_bytes())))
    # Estas páginas deben coincidir en su propia clave y en su propia rama.
    # En SC 161 la carta 0370 conserva la mayúscula y omite la marca.
    playa = json.loads((ROOT/'game/dialogues/playa.json').read_bytes())
    callejon = json.loads((ROOT/'game/dialogues/callejon.json').read_bytes())
    checked = {
        (20,'SC_0161',0x003d,1): playa['memo0'][0],
        (20,'SC_0161',0x02d3,2): playa['memo2'][4],
        (20,'SC_0161',0x0370,1): playa['memo3'][0],
        (20,'SC_0161',0x048b,4): playa['memo4'][3],
        (20,'SC_0165',0x0098,1): playa['pondTalk0'][0],
        (25,'LS_0202',0x00e1,1): playa['villageIntro1'][1].replace('\n',' '),
        (25,'LS_0205',0x019d,1): playa['villageThanks'][12],
        (25,'LS_0213',0x0552,2): playa['favor0552'][1],
        (25,'LS_0213',0x0573,1): playa['favor0573'][0],
        (32,'LS_0200',0x054e,1): callejon['meet054E'][0],
    }
    total = Counter()
    seen = set()
    rooms = set()
    for path in sorted((ROOT/'src/salas').rglob('*.sc')):
        room = int(next(p.name[3:] for p in path.parents if p.name.startswith('LF_')))
        raw = records[room,path.stem][2]
        skip = 0 if path.stem.startswith('OC_') else 7 if path.stem.startswith('LS_') else 6
        for line in path.read_text('latin1').splitlines():
            match = re.match(r'^([0-9A-F]+): print(?:Ego\(|\((\d+),)\[Text\(',line)
            if not match:
                continue
            actor = int(match[2]) if match[2] else 1
            if actor<1 or actor>13:
                continue
            at = skip+int(match[1],16)
            if raw[at] not in (0x14,0xd8):
                total['orden variable']+=1
                continue
            start = at+(2 if raw[at]==0xd8 else 3)
            require(raw[start-1]==15,(room,path.stem,hex(at)))
            pages = raw[start:raw.index(0,start)].split(b'\xff\x03')
            for number,page in enumerate(pages,1):
                total['páginas']+=1
                if b'\xff' in page or b'\xfe' in page or not page.strip() or len(page)>250:
                    total['control']+=1
                    continue
                text = page.decode('cp850').replace(chr(15),'™')
                address = room,path.stem,at-skip,number
                if address in checked:
                    require(checked.pop(address)==text, address)
                # El glifo DOS 60h coincide en imagen y avance con el de 22h.
                variants = (text,text.replace(chr(96),'"'),text.replace('^','…'))
                if not any(value in strings for value in variants):
                    total['sin literal']+=1
                    if missing is not None:
                        missing.append((room,path.stem,at-skip,number,actor,text))
                # Probar también el renderizador con los literales del disco
                # que las traducciones del motor no conservan literalmente.
                if page in seen:
                    total['repetidas']+=1
                    continue
                seen.add(page)
                rooms.add(room)
                yield 160,106,0,15 if actor==1 else 7,page
    require(not checked, list(checked))
    print(dict(total),len(seen),'únicas',len(rooms),'salas')


def inventory():
    """Localiza diferencias de contenido sin confundirlas con las de dibujo."""
    from marcha_pueblo import disks
    missing = []
    list(cases(disks(), missing))
    def key(s):
        s = s.replace('™','').replace(chr(96),'"').replace('…','^')
        return ' '.join(s.split()).strip('" .').casefold()
    candidates = {}
    for path in sorted((ROOT/'game/dialogues').rglob('*.json')):
        for value in texts(json.loads(path.read_bytes())):
            candidates.setdefault(key(value), set()).add(path.name)
    lines = ['sala\tguion\tpc\tpágina\tactor\tcandidatos normalizados']
    matched = 0
    for room,block,pc,page,actor,text in sorted(missing):
        found = sorted(candidates.get(key(text), ()))
        matched += bool(found)
        lines.append(f'{room}\t{block}\t{pc:04X}\t{page}\t{actor}\t{", ".join(found) or "-"}')
    target = ROOT/'research/fidelidad/textos.tsv'
    target.write_bytes(('\n'.join(lines)+'\n').encode('utf-8'))
    print(len(missing),'diferencias,',matched,'con candidato,',len(missing)-matched,'sin candidato')


def compare(exe):
    # La sonda fija coordenadas y fuente para aislar las frases sencillas.
    # Los menús y las cartelas con InitCharset se miden por separado.
    rows = iter(reference(cases, face=2))
    pages = lines = pixels = 0
    failed = []
    while batch:=list(islice(rows,64)):
        inputs = []
        for x,y,camera,ink,raw,_,_ in batch:
            code = list(map(ord,raw.decode('cp850').replace(chr(15),'™')))
            inputs.append(' '.join(map(str,(x,y,camera,ink,len(code),*code))))
        result = subprocess.check_output([exe,'--texto'],input='\n'.join(inputs)+'\n',text=True)
        for (_,_,_,_,raw,wrapped,frame),line in zip(batch,result.splitlines(),strict=True):
            values = iter(map(int,line.split()))
            actual = dict(zip(values,values,strict=True))
            if actual!=frame:
                failed.append((raw.decode('cp850'),len(frame),len(actual)))
            pages += 1
            lines += len(wrapped)
            pixels += len(frame)
    print(pages,'páginas,',lines,'filas,',pixels,'píxeles y',len(failed),'discrepancias')
    require(pages and not failed,failed[:8])


if __name__ == '__main__':
    if sys.argv[1]=='--inventario':
        inventory()
    else:
        compare(sys.argv[1])
