"""Contrasta en la copia las delegaciones mutuas de Usar entre objetos de Mêlée."""
import json
from itertools import permutations
from bloques import index_disks, require, root

records=index_disks(root/'MONKEY')
items={333:41,410:30,497:38,630:53,683:59,889:53,890:53}
for item,room in items.items():
    raw=records[room,f'OC_{item:04}'][2]
    entries={}
    for pos in range(19,len(raw),3):
        verb=raw[pos]
        if not verb:break
        require(verb not in entries,(room,item,verb))
        entries[verb]=int.from_bytes(raw[pos+1:pos+3],'little')
    use=entries[8]
    require(raw[use:use+7]==bytes.fromhex('79 08 0040 0700 00'),(room,item,use))

sentence=records[10,'SC_0002'][2][6:]
require(sentence[:0x3a]==bytes.fromhex(
    'c8670002402400 c8680001401d00 466600 44660003001000 1a66000000 '
    'a867000600 4203810040ff 180500 1a66000000 9a67000140 9a68000240'),'SC 2')
reply=records[10,'SC_0003'][2][6:]
texts=json.loads((root/'game/dialogues/respuestas.json').read_bytes())
require(reply[0x10e:0x129]==bytes.fromhex('d8 0f')+texts['other'][0].encode('cp850')+bytes(1),'SC 3')

# Modelo de referencia desde una orden nueva. No presupone que todas las
# parejas se puedan conseguir a la vez ni que el menú exponga ambos órdenes.
for first,second in permutations(items,2):
    previous=(0,0)
    count=0
    pair=(first,second)
    for step in range(5):
        count=count+1 if previous==pair[::-1] else 0
        if count>3 and previous[0]:break
        previous=pair
        pair=pair[::-1]
    require(step==4 and count==4 and pair==(first,second),pair)
print('SC 2 y 3, siete entradas de Usar y 42 órdenes teóricas con reenvío mutuo')
