"""Acceso de solo lectura al directorio 0N de la copia proporcionada."""
from pathlib import Path
import struct
from functools import lru_cache

root=Path(__file__).resolve().parents[1]
def chunk(data,pos,expected):
    size,tag=struct.unpack_from('<I2s',data,pos)
    if size<6 or pos+size>len(data) or tag!=expected:raise ValueError((pos,tag,expected,size))
    return data[pos:pos+size]

@lru_cache(maxsize=1)
def resources():
    idx=(root/'MONKEY/000.LFL').read_bytes()
    pos=0
    while pos<len(idx):
        record=chunk(idx,pos,idx[pos+4:pos+6])
        if record[4:6]==b'0N':break
        pos+=len(record)
    else:raise ValueError('Directorio 0N ausente')
    count,=struct.unpack_from('<H',record,6)
    if len(record)!=8+count*5:raise ValueError('Tamaño de 0N')
    entries=list(struct.iter_unpack('<BI',record[8:]))
    rooms={}
    for path in sorted((root/'MONKEY').glob('DISK*.LEC')):
        disk=path.read_bytes().translate(bytes(i^0x69 for i in range(256)))
        table=chunk(disk,6,b'FO')
        assert len(table)==7+5*table[6]
        for room,offset in struct.iter_unpack('<BI',table[7:]):
            block=chunk(disk,offset,b'LF')
            if room in rooms or int.from_bytes(block[6:8],'little')!=room:raise ValueError(room)
            rooms[room]=block[8:]
    result={}
    for id,(room,offset) in enumerate(entries):
        if room:
            result[id]=chunk(rooms[room],offset,b'RO' if room==94 else b'SO')
    return result

def ad(raw):
    wa=chunk(raw,6,b'WA')
    part=chunk(raw,6+len(wa),b'AD')
    return part[6:]

if __name__=='__main__':
    data=resources()
    paths={int(p.name[3:]):p for p in (root/'src/salas').glob('*/LE/*/SO_????')}
    assert len(data)==109 and len(paths)==88
    assert all(data[k]==p.read_bytes() for k,p in paths.items())
    assert set(data)-paths.keys()=={2,3,*range(150,169)}
    print('109 entradas localizadas, 88 idénticas a la extracción previa, 21 adicionales')
