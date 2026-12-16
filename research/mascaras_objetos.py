"""Contrasta el decodificador VGA y deriva los cinco rellenos del espacio contiguo en disco."""
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys
from PIL import Image
from planos_vga import masks, compare

root=Path(__file__).resolve().parents[1]
def check():
    image=(root/'build/research/image.bin').read_bytes()
    # La llamada lejana de 04760 apunta a 0F55:4B98.
    opcode,ip,cs=struct.unpack_from('<BHH',image,0x4760)
    assert opcode==0x9a and cs*16+ip==0x140e8
    assert image[0x19d2f:0x19d32]==b'OI\0'
    assert image[0x3382:0x3385]==bytes.fromhex('050800')
    assert image[0x4bde:0x4be1]==bytes.fromhex('e885f9')
    for start,end,digest in [
        (0x3352,0x3400,'f26575fd916706a3bff6f73b47361badbe38d4cbfeac4814a393ea3f49403f0e'),
        (0x4afc,0x4bf2,'3b4686563d7321c91e502f3ed301d4109ff314f96db492d3db1a818b18a5cdba'),
        (0x4566,0x470a,'897f79225c18271c57510f9b2cbec1fd8d5545a0ea71440507a3eb905b8b353f'),
        (0x470a,0x4785,'3791b9496b67783dacbe749d96438ec9764d48326a10f6f9e31b49ae04de9a76'),
        (0x140e8,0x1412c,'834e0313483efdef2ae0c96db628a0b13a6620ede8fdf9c5b667cb9f020898c8')
    ]:
        assert sha256(image[start:end]).hexdigest()==digest
    assert image[0x1410d:0x14111]==bytes.fromhex('acaa03fb')
    assert image[0x1411a:0x1411d]==bytes.fromhex('a403fb')
    transform=bytes(i^0x69 for i in range(256))
    for disk,room,indices in [(2,28,{356:0xaa,357:0xa0,358:0x91,377:8}),(8,80,{842:0xc8})]:
        data=(root/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
        for obj,value in indices.items():
            raw=(root/f'src/salas/DISK_{disk:04}/LE/LF_{room:04}/RO/OI_{obj:04}').read_bytes()
            assert data.count(raw)==1 and int.from_bytes(raw[:4],'little')==len(raw)
            pos=data.index(raw)+len(raw)
            assert raw[-1]==0x82 and data[pos]==value
            partial=root/f'assets/object-masks/{room:04}-{obj:04}-1.json'
            rows=json.loads(partial.read_bytes())
            width,height=len(rows[0]),len(rows)
            assert list(masks(raw[8:],width,height,allow_missing=True))==[rows]
            assert sum(r.count('?') for r in rows)==16
            assert all(r.endswith('????????') for r in rows[-2:])
            packed=b''.join(int(r.replace('????????',f'{value:08b}'),2).to_bytes(width//8,'big') for r in rows)
            # Corroborar el resultado con una copia extendida solo en memoria.
            stream=bytearray(raw[8:])+bytes([value])
            offset=struct.unpack_from('<I',stream)[0]
            struct.pack_into('<H',stream,offset,len(stream)-offset)
            assert list(masks(stream,width,height))==[packed]
            dest=partial.with_suffix('.png')
            if '--extract' in sys.argv and not dest.exists():
                Image.frombytes('1',(width,height),packed).save(dest)
            compare(dest,'1',(width,height),packed)
            print(f'OI {obj} DISK{disk:02} +{pos} = {value:02X}')
if __name__=='__main__':
    check()
