"""Catálogo verificable de los puntos de entrada de objetos. Herramienta offline."""
from pathlib import Path
import csv,json,re,sys

base=Path(__file__).resolve().parent
root=base.parent
def load():
    with (base/'cobertura.csv').open(encoding='utf8') as f:
        return {(int(row['sala_de_archivo']),row['bloque']):(root/row['origen']).read_text('latin1')
                for row in csv.DictReader(f)}

def verbs(script):
    entries=re.findall(r'VerbOps\((\d+),\[New\(\),Text\("([^"]+)"\),Key\((\d+)\),SetXY\((\d+),(\d+)\),On\(\)\]\);',script)
    return {int(i):dict(nombre=title,tecla=chr(int(k)),posicion=[int(x),int(y)])
            for i,title,k,x,y in entries if 1<=int(i)<=13}

def describe(room,block,script,buttons):
    header=bytes.fromhex(script.splitlines()[0].removeprefix('header '))
    obj=int(block[3:])
    assert header[4:6]==b'OC' and int.from_bytes(header[6:8],'little')==obj
    name=header[header[18]:].split(b'\0')[0].decode('cp850').replace('\x0f','™')
    labels={int(offset,16) for offset in re.findall(r'^([\dA-F]{4}):',script,re.M)}
    actions=[]
    i=19
    while header[i]:
        command=header[i]
        offset=int.from_bytes(header[i+1:i+3],'little')
        if offset not in labels:raise ValueError((room,obj,command,offset))
        actions.append(dict(verbo=buttons[command]['nombre'] if command in buttons else None,
                            id_verbo=command,entrada=f'{offset:04X}'))
        i+=3
    assert i<header[18]
    return dict(sala=room,objeto=obj,nombre=name,acciones=actions)

def doors(room,block,script):
    for offset,command,args in re.findall(r'^([\dA-F]{4}): startScript\((25|26),\[(.*?)\](?:,[FR])*\);',script,re.M):
        def resolve(arg):
            if arg.isdecimal():return int(arg)
            if arg in ('','VAR_ME') and block.startswith('OC_'):return int(block[3:])
            return arg or 'VAR_ME'
        target,*other=args.split(',')
        yield dict(sala=room,bloque=block,posicion=offset,accion='Abrir' if command=='25' else 'Cerrar',
                   objeto=resolve(target),pareja=resolve(other[0]) if other else None)

def analyse():
    data=load()
    buttons=verbs(data[10,'SC_0022'])
    objects=[];calls=[]
    for (room,block),script in data.items():
        if block.startswith('OC_'):objects.append(describe(room,block,script,buttons))
        calls.extend(doors(room,block,script))
    assert len(calls)==sum(len(re.findall(r'startScript\(2[56],',s)) for s in data.values())
    assert len(objects)==939 and len(buttons)==12
    return dict(verbos=buttons,objetos=objects,aperturas_y_cierres=calls)

if __name__=='__main__':
    data=analyse()
    text=json.dumps(data,ensure_ascii=False,indent=2)+'\n'
    path=base/'objetos.json'
    if '--check' in sys.argv:assert path.read_text('utf8')==text
    else:path.write_text(text,encoding='utf8')
    print(len(data['objetos']),'objetos,',sum(len(o['acciones']) for o in data['objetos']),
          'entradas,',len(data['aperturas_y_cierres']),'llamadas de apertura o cierre')
