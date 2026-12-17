"""Contrasta SC 5, sus entradas y la respuesta de SC 2 con la copia de referencia."""
import json
from bloques import index_disks, require, root

records=index_disks(root/'MONKEY')

def script(room,name):
    return records[room,name][2][6:]

require(script(10,'SC_0001')[0x614:0x619]==bytes.fromhex('1a 1c 00 05 00'),'VAR_ENTRY_SCRIPT')
light=bytes.fromhex('70 0b 00 00')
require(script(10,'SC_0005')==light+b'\xa0','SC 5')
for room,offset in [(1,0x62),(20,0xd0),(62,0x34)]:
    require(script(room,'EN')[offset:offset+4]==light,(room,offset))

# Local[0] == 9 y VAR_CURRENT_LIGHTS == 0. En ambos saltos el destino es 016A.
branch=script(10,'SC_0002')[0x140:0x16a]
require(branch[:16]==bytes.fromhex('48 00 40 09 00 23 00 48 09 00 00 00 1c 00 d8 0f'),'SC 2, mirar')
require(branch[-4:]==bytes.fromhex('00 18 ab ff'),'SC 2, retorno a 0115')
lines=json.loads((root/'game/dialogues/respuestas.json').read_bytes())
require(lines['dark']==[branch[16:-4].decode('cp850')],'SC 2, texto')
print('SC 5, EN 1/20/62, SC 2 y respuesta de oscuridad contrastados')
