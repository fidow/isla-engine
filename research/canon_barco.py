"""Cotejo estático de la cubierta, la mecha y el principio del vuelo."""
import hashlib
import json
import struct

from bloques import children, index_disks, read_block, require, root, transform
from efectos import encode
from indice_audio import ad, resources


def costume(data, number, expected):
    """Reasigna los índices de celdas según el primer uso de cada puntero de CO."""
    meta = json.loads((root / f'assets/animations/{number:04}.json').read_text('utf8'))
    sequence, table = struct.unpack_from('<HH', data, 24)
    cells = {}
    for action, (loop, frames) in expected.items():
        pos, = struct.unpack_from('<H', data, 58+action*2)
        mask, offset, length = struct.unpack_from('<HHB', data, pos)
        require(mask & 0x8000 and offset != 65535, (number, action))
        require(loop == (length < 128), (number, action, 'bucle'))
        start = sequence + offset
        decoded = []
        for cmd in data[start:start+(length & 127)+1]:
            if cmd >= 120:
                decoded.append({120:'control120', 123:'counter'}[cmd])
                continue
            ptr, = struct.unpack_from('<H', data, table+2*cmd)
            index = cells.setdefault(ptr, len(cells))
            info = meta['frames'][index]
            require(struct.unpack_from('<HHhhhh', data, ptr) ==
                    tuple(info[k] for k in ('w','h','x','y','dx','dy')), (number, index))
            decoded.append(index)
        require(decoded == frames, (number, action, 'secuencia'))
        require(meta['actions'][str(action)]['0'] == dict(loop=loop, frames=decoded),
                (number, action, 'JSON'))
    require(len(cells) == len(meta['frames']), number)


def assets(folder):
    tables = {tag:block for _, tag, block in children((folder / '000.LFL').read_bytes(), 0)}
    for obj, raw in [(260,'0240800f'), (264,'0200000f'), (265,'0000000f')]:
        require(tables[b'0O'][8+4*obj:12+4*obj] == bytes.fromhex(raw), obj)
    disk = (folder / 'DISK05.LEC').read_bytes().translate(transform)
    tag, fo = read_block(disk, 6)
    require(tag == b'FO', tag)
    tag, deck = read_block(disk, dict(struct.iter_unpack('<BI', fo[7:]))[19])
    require(tag == b'LF' and deck[6:8] == b'\x13\0', tag)
    actions = {
        80: {6:(True,[0]), 26:(False,[0,1,2,3,4,5,6,6]),
             30:(False,[7,8,9,10,10,11,12,13,14,15,16,17,18,18,17,19,20,20,19,17,
                        18,18,17,21,22,23,'control120',24,25,26])},
        81: {6:(True,[0]), 26:(False,[*range(1,11),9,*range(11,24)]),
             30:(True,[21,22,23,22,23,21,23,22,21,22,23])},
        82: {6:(True,['counter']), 26:(False,[*range(7),'counter'])},
    }
    for number, expected in actions.items():
        room, ptr = struct.unpack_from('<BI', tables[b'0C'], 8+5*number)
        tag, data = read_block(deck, 8+ptr)
        require(room == 19 and tag == b'CO', number)
        costume(data, number, expected)
    audio = resources()
    for number in (29, 30):
        sound = json.loads((root / f'assets/sounds/{number:04}.json').read_text('utf8'))
        require(encode(sound) == ad(audio[number]), ('AD', number))


def main():
    folder = root / 'MONKEY'
    records = index_disks(folder)
    assets(folder)
    require(records[10, 'SC_0001'][2][6+0x760:6+0x765] == bytes.fromhex('1a13000600'), 'SC1')

    def check(name, digest, parts):
        disk, _, block = records[19, name]
        if name == 'SC_0104':
            block = block[:6+0x60]
        require(disk == 5 and hashlib.sha256(block).hexdigest() == digest, name)
        offset = 0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
        for pc, raw in parts.items():
            require(block.startswith(bytes.fromhex(raw), offset+pc), (name, hex(pc)))

    check('EN', 'bbdaba1209ff06154c44bd1066808b4c06f0e3e3bb175c1c3b807501b8f6aa7e', {
        0x21:'a8020114003301a0008002', 0x3A:'3301a000c000',
        0x13A:'480201010008000aceff1a0201020000'})
    check('EX', '21abecc5baa05af31902461634641040a815423808bb04e99c585fbc5ca9720b', {
        0:'2d08002d05002d04000c0f020c0f190c0f0d3c1e00'})
    check('LS_0250', 'bd44f9f3996a7399f7635327fb03080b7b4d6df951cff01d0dfd1b3dfb67de90', {
        0:'9101000a13060a0151ff1106fa', 0x17:'2d06130106fc00520011060180910100035d0401011800ffa0'})
    check('LS_0251', 'd67462034104c42a2047a8484b4da0d458633dc0ea12cc2127ab88e6f04eab7a', {
        0:'0c021dd201001c1e110606', 0x0B:'80'*24, 0x23:'1106072e780000',
        0x2A:'a88f813e001a8f810000680000682800002d00', 0x3D:'1c1d2d06005d0401019800ff13070a0152ff',
        0x59:'1107fa2d0713010739013c001107063c1e180c003c1e2d06005d0401019800ffa0'})
    check('OC_0260', '7f68b71c65fa204ff489fcecdc55e640db555049d1063728e8f14e227e9a93ab', {
        0x20:'480040b70306002afbff1803000a03ff00695f0001002d060000'})
    check('OC_0264', '524ead6b32f25372fbf1cb0e54e2a72efc3e5bb66b791f5e5b11f59acdfc871f', {
        0x20:'0f0401002900', 0x66:'a80040580048004069003500', 0xC3:'0f04010006002afbff'})
    check('OC_0265', '64c97db87d824df6308cbe1d4bae79a6cd4ecc3b978786951dc93c341a32cc49', {
        0x2D:'680000fba80000080037090108ff', 0x50:'4800406900250040010200ff910100fb9101000c808080',
        0x67:'1a8f810100296900002969000f91010003c0', 0x98:'680000fba80000b7002802012f00',
        0xD5:'a88f814800100000b70088000001003600', 0x11C:'0a68ff18330062fb2d06005d0401019800ff'})
    check('SC_0104', 'd7a738fb478f376378852c64250d671413ad604907cb6ec9d69976e51c9406a5', {
        9:'580118cf000c03500c021d1e012d016c00126001ae0101ae03',
        0x22:'1101fa1301051d0150ff110106', 0x2F:'80'*8, 0x37:'110107',
        0x3A:'80'*31, 0x59:'2d06003c1e7257'})
    require(records[19,'SC_0104'][2][6+0xDD:6+0xDF] == bytes.fromhex('3c1e'), 'omisión')
    print('LF19, SC104 hasta 005E, trajes 80–82 y efectos 29–30 verificados.')


if __name__ == '__main__':
    main()
