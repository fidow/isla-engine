"""Cotejo estático de los controles de LF 18 y su enlace con LF 2."""
import json
import struct
from bloques import index_disks, require, root


def main():
    records = index_disks(root/'MONKEY')
    en = records[18,'EN'][2][6:]
    ex = records[18,'EX'][2][6:]
    levels, ground, objects = [records[18,f'LS_{n:04}'][2][7:] for n in (200,201,203)]
    require(records[2,'OC_0032'][2][0x1E:] == bytes.fromhex(
        'c38c000100a38d000100ad0100128101000b008f00910100fad2010000'), 'entrada desde LF 2')
    require(en[:0x34] == bytes.fromhex(
        '4831000400060033020b000800bc5f00930100014f040802ff130b0a0100ff'
        'fb004001000ac8810040ff1a2000c9001a2100cb00'), 'traje 79 y guiones 201/203')
    require(en[0x34:0x46] == bytes.fromhex('48310004002b0028328226001a3282010080'),
            'modo 4, bit 562 y cesión')
    require(en[0x46:0x48] == b'\xd8\x0f' and en[0x65:] == b'\x00\x00','printEgo y halt')
    text = en[0x48:0x65].decode('cp850')
    book = json.loads((root/'game/dialogues/playa.json').read_text('utf8'))
    require(book['crackFirst'] == [text] == ['¿Qué hay abajo, en la grieta?'],'crackFirst')
    refs = [(p.name,s[:4]) for p in (root/'src/salas').rglob('*.sc')
            for s in p.read_text('utf8').splitlines() if 'Bit[562]' in s]
    require(refs == [('EN.sc','003B'),('EN.sc','0040')], 'usos de Bit[562]')
    require(levels == bytes.fromhex(
        '1a0140000030810140124601404401400600f1ff'
        '440040050017001a0140000030810140804601404401400500f1ff184600'
        '48004005002b001a0140000030810140804601404401400400f1ff'
        '1a0140060030810140804601404401400600f1ff181400'
        '1a0140050030810140804601404401400600f1ffa0'), 'LS 200 zonas 0–4, 5 y 6')
    require(ground[:0x99] == bytes.fromhex(
        '48024002000f00286e000a00a8b50005009a6b00b500086b000a000c004204810040810140810240ff'
        '08004002000c004204810040810140810240ff19fe620262cbf5054014001500a805400c004204810040'
        '810140810240ff0a0bff0a0cff9a064014009a074015001a0340000030810340124603404403400600f1ff'
        '2d0b12610b140015007b04400b2d0b00fb034001000ac8810340ff'), 'LS 201 selección y actor 11')
    require(objects[:0x35] == bytes.fromhex(
        '62029a0540014090000001400800000f001600a80240110090000002404800000f0005009a05400240'
        '90000005404800000f00fa01'), 'LS 203 elección de objeto')
    for i, (obj, level) in enumerate([(252,4),(256,4),(257,5),(253,6),(73,6),(74,6),(114,6),(115,6)]):
        pc = 0x35+15*i
        require(objects[pc:pc+15] == struct.pack('<BHHHBHHBH',0x48,0x4005,obj,8,0x1A,0x4004,
                                                level,0x18,0xAD-pc-15),obj)
    require(objects[0xAD:0xB2] == bytes.fromhex('fb03400100'), 'zona del protagonista')
    require(ground[0x99:0x216] == objects[0xB2:0x22F], 'recorrido compartido de LS 201 y LS 203')
    for pc, raw in [(0xDD,'0ac8010500ff8101007f005900'), (0x129,'0ac8010500ff8e0100ff00'),
                    (0x1A0,'0ac8010600ff81010092003f00'), (0x1E2,'0ac8010400ff8e0100fe00')]:
        require(ground.startswith(bytes.fromhex(raw),pc), ('cambio de nivel',hex(pc)))
    require(ground[0x216:] == bytes.fromhex('fe010006400740a0'), 'caminar hasta el punto')
    require(objects[0x22F:] == bytes.fromhex('0a02810040810140810240ff8068000002280000f6ffa0'),
            'retomar SC 2 y esperar')
    require(records[18,'OC_0252'][2][0x1E:] == bytes.fromhex(
        'fb0000010004000004000e00ad010002e101008c008d00d2010000'), 'salida desde el borde')
    require(ex == bytes.fromhex('300100121a200004001a2100020000'), 'EX zona 0 y guiones 4/2')
    print('LF 18 EN/EX, bit 562, LS 200/201/203 y enlace OC 32/252 verificados.')


def palette():
    # La sonda dac_vga.py verifica primero qué se escribe en los puertos VGA.
    from PIL import Image
    from dac_vga import palettes
    table = dict(palettes())
    for room,expected in (('0018',(81,80,45870)),('0015',(145,139,68545))):
        raw = table[room]
        with Image.open(root/f'assets/backgrounds/{room}.png') as image:
            pixels = list(image.getdata())
        used = set(pixels)
        changed = {n for n in used if any(c!=round((c>>2)*255/63) for c in raw[3*n:3*n+3])}
        data = (len(used),len(changed),sum(n in changed for n in pixels))
        require(data==expected,(room,data))
        print(room, 'índices, índices afectados y píxeles', *data)


if __name__ == '__main__':
    main()
    palette()
