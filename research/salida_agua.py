"""Compara la recogida bajo el muelle y la transición a LF 83 con los discos VGA."""
import json
import struct
from bloques import children, index_disks, read_block, require, root, transform
from vestuario import extract


def load_json(path):
    return json.loads((root / path).read_text('utf8'))


def local_room(disk, room):
    data = (root / f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
    tag, table = read_block(data, 6)
    require(tag == b'FO', disk)
    tag, lf = read_block(data, dict(struct.iter_unpack('<BI', table[7:]))[room])
    require(tag == b'LF' and int.from_bytes(lf[6:8],'little') == room, room)
    return lf[8:]


def costumes(underwater):
    directory, = [b for _, tag, b in children((root/'MONKEY/000.LFL').read_bytes(),0) if tag == b'0C']
    for disk, room, number in [(2,42,38), (5,48,35), (5,17,66)]:
        lf = underwater if room == 42 else local_room(disk,room)
        loc, offset = struct.unpack_from('<BI',directory,8+5*number)
        tag, co = read_block(lf,offset)
        file = root / f'src/salas/DISK_{disk:04}/LE/LF_{room:04}/CO_{number:04}'
        require(loc == room and tag == b'CO' and co == file.read_bytes(), number)
        _, _, actions, _ = extract(file)
        meta = load_json(f'assets/animations/{number:04}.json')
        require(json.loads(json.dumps(actions)) == meta['actions'], ('acciones',number))
        if number == 66:
            require(actions[24] == {0:dict(loop=False, frames=[4,4,3,3])}, 'salida al muelle')
        elif number == 35:
            require(actions[27][3] == dict(loop=False, frames=[
                8,8,'control120',9,9,10,10,'control120',11,11]), 'subida')
        else:
            blank = 'counter'
            require(actions[34] == {
                2:dict(loop=False,frames=[12,35,35,12]),
                6:dict(loop=False,frames=[13,blank,blank,32,32,33,33,34,34,13]),
                10:dict(loop=False,frames=[14,blank,blank,14,15,15,16,16]),
                11:dict(loop=True,frames=[4,4,5,5,6,6,7,7]),
                12:dict(loop=True,frames=[8,8,9,9,10,10,11,11,blank,blank,blank]),
            }, 'recogida')


def main():
    records = index_disks(root/'MONKEY')
    lf = local_room(2,42)
    costumes(lf)
    _, ro = read_block(lf,0)
    bx, = [b for _, tag, b in children(ro,6) if tag == b'BX']
    require(bx[6] == 2, 'número de zonas')
    scene = load_json('game/rooms/0042.json')
    for i, x in enumerate([300,74]):
        coords = [184,128,184,128,x,128,x,128]
        require(struct.unpack_from('<8hBBH',bx,7+i*20) == (*coords,1,0,255), ('BX',i))
        require(sum(scene['areas'][i]['corners'],[]) == coords, ('mapa',i))
    for obj, x, y, facing in [(586,137,127,0), (950,252,119,1), (585,292,120,1)]:
        body = records[42,f'OC_{obj:04}'][2]
        require(struct.unpack_from('<HH',body,13) == (x,y) and body[17]&7 == facing,obj)
        item, = [e for e in scene['objects'] if e['id'] == obj]
        require(item['approach'] == [x,y] and item['facing'] == facing, ('destino',obj))

    def check(room,name,pc,raw):
        body = records[room,name][2]
        start = 0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
        data = bytes.fromhex(raw) if isinstance(raw,str) else raw
        require(body.startswith(data,start+pc), (room,name,hex(pc)))

    book = load_json('game/dialogues/muelle.json')
    def speech(key):
        return b'\xff\x03'.join(page.encode('cp850') for page in book[key])+b'\0'

    check(10,'SC_0001',0x760,'1a13000600')
    check(53,'LS_0217',0x2F6,'1000009201c8000001001900')
    check(53,'LS_0217',0x317,'2992010e')
    check(53,'LS_0217',0x345,'1000009201c80000010004002992010e')
    check(42,'EN',0x34,'10000092010800000e000b0007b603015db603019800ff')
    check(42,'EN',0x4B,'9301000126040402ff1a2000cc001aa3008000')
    check(42,'EN',0xBD,'2ac9ff2acdff2ad1ff3001008000')
    require(records[42,'EX'][2] == bytes.fromhex(
        '190000004558 1a20000400 9301000d0c0c0d0404040802ff 00'), 'EX completo de LF 42')
    check(42,'OC_0586',0x2C,'1000004a024800000f0006000acbff1803000a03ff00')
    check(42,'OC_0585',0x20,'0ac8ff00')
    check(42,'LS_0203',0,'40ff62cd3001000062d1680000d0a8000003000ad2ff62c92d0b00')
    check(42,'LS_0203',0x1B,'910100fa9101000880504a02'+'80'*8)
    check(42,'LS_0203',0x2F,'10000092014800000e005b00b60100b603ae810100')
    check(42,'LS_0203',0x44,b'\x94\x01\x00\x0f'+speech('replace'))
    check(42,'LS_0203',0x7C,'ae02910100032e1e000005b603ff00ff0069920101002e1e0000')
    check(42,'LS_0203',0x96,'b601004902ae810100c00ac8ffa0')
    check(42,'LS_0200',0,bytes.fromhex('680000c9a800003f00d80f')+speech('tied'))
    check(42,'LS_0200',0x45,'18640040ff0a44010200ffdd0100019600019500ff9e010029018000ae810100')
    check(42,'LS_0200',0x65,'a83300180093010001230500ff910100fb91010006'+'80'*8)
    check(42,'LS_0200',0x82,'78c300030008001a140104001805001a14010500')
    check(42,'LS_0200',0x96,'9301000a0101ffad0100538101002c017900c0d20100a0')
    check(10,'SC_0068',0x92,'5ac30001001a53a0006001001ac52000600200a0')
    check(83,'EN',0xA1,'481401040006000ac9ff180d00481401050006000acbff18000000')
    for name, pc in [('LS_0201',0x37), ('LS_0203',0x59)]:
        check(83,name,pc,'a833003700dd0100019600019400ff910100f89301000142ffad010053'
              '810100f20098009101000680808080dd0100011600011400ff9301000101ff810100f5007900')
    print('LF 42 → 83, EX completo, objetos, zonas, diálogos, trajes 35/38/66 y SC 68 verificados.')


if __name__ == '__main__':
    main()
