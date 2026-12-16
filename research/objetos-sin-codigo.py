"""Cruza registros OC sin código con datos editables y referencias directas de la sala."""
import csv
from PIL import Image
import hashlib
import json
from pathlib import Path
import re
import struct
import sys
from collections import defaultdict
from lotes import instructions

here = Path(__file__).resolve().parent
root = here.parent
uses = re.compile(r'\b(drawObject|setState|getState|setClass|classOfIs|setObjectName|getObjectOwner|setOwnerOf)\(\s*(\d+)\b')
actors = re.compile(r'\b(putActorAtObject|walkActorToObject)\([^,]+,\s*(\d+)\b')
def parse_header(header, number):
    if (len(header)<21 or header[4:6]!=b'OC' or int.from_bytes(header[:4],'little')!=len(header)
        or int.from_bytes(header[6:8],'little')!=number or header[18:20]!=b'\x14\x00'
        or header[-1]!=0 or b'\x00' in header[20:-1]):
        raise ValueError(f'Cabecera inesperada en el objeto {number}')
    return dict(id=number,name=header[20:-1].decode('cp850'),x=header[9]*8,y=(header[10]&127)*8,
                width=header[11]*8,height=header[17]&248,parent=header[12],
                approach=list(struct.unpack_from('<hh',header,13)),facing=header[17]&3,verbs=[])

def audit():
    rooms={}
    links=defaultdict(set)
    empty={}
    image_files={}
    with (here/'cobertura.csv').open(encoding='utf8') as f:
        for record in csv.DictReader(f):
            room=int(record['sala_de_archivo'])
            name=record['bloque']
            raw=(root/record['origen']).read_bytes()
            if hashlib.sha256(raw).hexdigest()!=record['sha256']:
                raise ValueError(record['origen'])
            text=raw.decode('utf8')
            code=instructions(text)
            if not code and name.startswith('OC_'):
                number=int(name[3:])
                header=bytes.fromhex(text.splitlines()[0].removeprefix('header '))
                empty[room,number]=parse_header(header,number)
                image_files[room,number]=(root/record['origen']).with_name(f'OI_{number:04}')
            for line in code:
                for method,number in uses.findall(line)+actors.findall(line):
                    links[room,int(number)].add(name+'/'+method)
    items=[]
    for (room,number),obj in sorted(empty.items()):
        if room not in rooms:
            scene=json.loads((root/f'game/rooms/{room:04}.json').read_text('utf8'))
            rooms[room]={o['id']:o for o in scene['objects']}
        current=rooms[room].get(number,{})
        png=f'assets/objects/{room:04}-{number:04}.png'
        image=image_files[room,number].read_bytes()
        if len(image)<8 or struct.unpack_from('<I2sH',image)!=(len(image),b'OI',number):
            raise ValueError(image_files[room,number])
        if len(image)>8:
            with Image.open(root/png) as picture:
                if picture.size!=(obj['width'],obj['height']):raise ValueError(png)
                picture.verify()
        items.append(dict(sala=room,objeto=number,nombre=obj['name'],bytes_imagen=len(image)-8,
                          diferencias=[key for key,v in obj.items() if current.get(key)!=v],
                          png=png if (root/png).is_file() else None,
                          referencias=sorted(links[room,number])))
    return dict(resumen=dict(registros=len(items),salas=len(rooms),
                distintos=sum(bool(i['diferencias']) for i in items),
                sin_datos_imagen=sum(i["bytes_imagen"]==0 for i in items),
                con_png=sum(bool(i['png']) for i in items),
                con_referencia_directa=sum(bool(i['referencias']) for i in items)),objetos=items)

if __name__=='__main__':
    report=audit()
    data=json.dumps(report,indent=2,ensure_ascii=False)+'\n'
    path=here/'objetos-sin-codigo.json'
    print(report['resumen'])
    if '--check' in sys.argv:
        if path.read_text('utf8')!=data:raise SystemExit('Inventario desactualizado')
    else:path.write_text(data,'utf8')
