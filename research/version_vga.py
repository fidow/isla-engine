"""Comprueba la cadena 28, la tecla 22 en los discos."""
from bloques import index_disks, require, root

records=index_disks(root/'MONKEY')
init=records[10,'SC_0001'][2][6:]
key=records[10,'SC_0020'][2][6:]
require(init[0x81:0x84]==bytes.fromhex('27 01 1c'),'SC 1, cadena 28')
edition=init[0x84:init.index(0,0x84)].decode('cp850')
require('app.notify(U"'+edition+'")' in (root/'engine/platform/main.cpp').read_text('utf8'),'versión VGA')
# Comparación de Local[1] con 22, tinta 9, referencia de cadena 28 y retorno por Var[105].
require(key[10:]==bytes.fromhex('48 01 40 16 00 0d 00 14 fc 01 09 0f ff 07 1c 00 00 '
                              '18 00 00 9a 69 00 00 40 a0'),'SC 20')
print(edition)
