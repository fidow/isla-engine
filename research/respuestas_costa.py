"""Coteja las respuestas breves de costa y cocina con discos, listados y catálogo."""
import ast
import json
import re
from bloques import index_disks, require, root


# Sala, bloque, instrucción, entrada del catálogo y clave del diálogo editable.
# Dos pares de objetos comparten respuesta. Se verifican ambos emisores.
LINES = (
    (41,'OC_0378',0x0057,0,'kitchenBird'),
    (41,'OC_0901',0x004C,0,'kitchenBoil'),
    (41,'OC_0901',0x009B,1,'kitchenMeatStew'),
    (41,'OC_0901',0x00C5,2,'kitchenFishStew'),
    (41,'LS_0214',0x0087,4,'kitchenGrab'),
    (41,'OC_0901',0x00F2,3,'kitchenOn'),
    (41,'OC_0901',0x0105,4,'kitchenOff'),
    (41,'LS_0213',0x0007,0,'kitchenLeaf'),
    (41,'LS_0213',0x00A0,2,'kitchenMix'),
    (41,'LS_0213',0x0118,5,'kitchenReject'),
    (38,'OC_0498',0x002D,0,'lookoutSleep'),
    (28,'OC_0341',0x002F,0,'barMancomb'),
    (28,'OC_0344',0x0031,0,'barVendor'),
    (28,'OC_0347',0x002F,0,'barEstevan'),
    (35,'OC_0451',0x0021,0,'streetSign'),
    (35,'OC_0448',0x0037,0,'streetStare'),
    (35,'OC_0460',0x0051,0,'streetStare'),
    (28,'OC_0329',0x0023,0,'barCozy'),
    (28,'OC_0329',0x0037,1,'barUse'),
    (28,'OC_0353',0x002A,0,'barSleep'),
    (28,'OC_0368',0x002A,0,'barSleep'),
    (28,'OC_0356',0x002B,0,'barTalk'),
    (28,'OC_0356',0x0071,1,'barListen'),
    (28,'OC_0365',0x002B,0,'barBusy'),
    (41,'LS_0202',0x002B,0,'kitchenBoard'),
    (41,'OC_0331',0x0046,0,'kitchenMeat'),
    (41,'OC_0333',0x0039,0,'kitchenPan'),
    (41,'OC_0378',0x00DF,2,'kitchenFish'),
)


def original():
    records=index_disks(root/'MONKEY')
    catalogue=json.loads((root/'research/textos.json').read_bytes())
    result={}
    for room,block,offset,index,key in LINES:
        disk,_,raw=records[room,block]
        where=f'{room}/{block} {offset:04X} ({key})'
        path=root/f'src/salas/DISK_{disk:04}/LE/LF_{room:04}/RO/{block}.sc'
        actor={'OC_0448':3,'OC_0460':10}.get(block)
        command=f'print({actor},' if actor else 'printEgo('
        prefix=f'{offset:04X}: {command}'
        match=re.search('^'+re.escape(prefix)+r'\[Text\((.+)\)\]\);$',path.read_text('utf8'),re.M)
        require(match,where)
        parts=match[1].split(' + wait() + ')
        encoded=[ast.literal_eval(p).encode('latin1') for p in parts]
        header=bytes((0x14,actor,0x0F)) if actor else bytes.fromhex('d8 0f')
        data=raw[7:] if block.startswith('LS_') else raw
        require(data.startswith(header+bytes.fromhex('ff 03').join(encoded)+bytes(1),offset),where)
        pages=[part.decode('cp850') for part in encoded]
        # OC 451 lleva acentos graves en disco. Solo textos.json normaliza las comillas.
        normalized=[p.replace(chr(96),'"') for p in pages] if key=='streetSign' else pages
        require(catalogue[f'{room:03}:{block.replace("_","#")}'][index]==normalized,where)
        require(result.setdefault(key,pages)==pages,where)
    # OC 497 inserta Var[194] en plural. LS 217 sustituye las dos letras
    # de la cadena 26 en las posiciones 3 y 4 antes de cada graznido.
    coins=records[38,'OC_0497'][2]
    for key,offset in [('coinsOne',0x35),('coinsMany',0x4b)]:
        require(coins[offset:offset+2]==b'\xd8\x0f',key)
        encoded=coins[offset+2:].replace(b'\xff\x04\xc2\x00',b'{saldo}').split(b'\0',1)[0]
        result[key]=[encoded.decode('cp850')]
    bird=records[35,'LS_0217'][2][7:]
    require(bird[9:12]==bytes.fromhex('27 01 1a'),'cadena 26')
    template=bird[12:].split(b'\0',1)[0].decode('cp850')
    for pos in (3,4):
        require(bytes([0x27,0x23,26,pos,0,0x40]) in bird,'letra del graznido')
    result['streetSquawk']=[template[:3]+'{graznido}'+template[5:]]
    return result


if __name__=='__main__':
    book=json.loads((root/'game/dialogues/respuestas.json').read_bytes())
    expected=original()
    for key,pages in expected.items():
        require(book.get(key)==pages,'respuestas.json '+key)
    print(f'{len(LINES)} intervenciones fijas y 3 plantillas, {len(expected)} claves y '
          f'{sum(map(len,expected.values()))} páginas de costa y cocina verificadas.')
