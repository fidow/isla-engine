"""Coteja la salida por el agujero, la ofrenda y los gestos locales del poblado."""
import json
import struct
import sys
from bloques import children, index_disks, read_block, require, root, transform

sys.path.insert(0,str(root))
from editor.caminos import route_from


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    directory, = [b for _,tag,b in children((folder/'000.LFL').read_bytes(),0) if tag == b'0O']
    for door in (303,314):
        require(directory[8+4*door] & 32,('clase inicial 134',door))

    def script(room,name):
        disk,_,data = records[room,name]
        require(disk == 8,(room,name))
        return data[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    hut = json.loads((root/'game/rooms/0027.json').read_text('utf8'))
    disk = (folder/'DISK08.LEC').read_bytes().translate(transform)
    _, fo = read_block(disk,6)
    tag, lf = read_block(disk,dict(struct.iter_unpack('<BI',fo[7:]))[27])
    require(tag == b'LF' and int.from_bytes(lf[6:8],'little') == 27,'LF 27')
    _, ro = read_block(lf,8)
    bx, = [b for _,tag,b in children(ro,6) if tag == b'BX']
    require(bx[6] == len(hut['areas']),'BX')
    for i,area in enumerate(hut['areas']):
        require(struct.unpack_from('<8hBBH',bx,7+i*20) ==
                (*sum(area['corners'],[]),area['depth'],area['flags'],area['scale']),('BX',i))
    for obj,point in [(316,[100,140]),(321,[126,120])]:
        item, = [x for x in hut['objects'] if x['id']==obj]
        oc = script(27,f'OC_{obj:04}')
        require(list(struct.unpack_from('<HH',oc,13)) == item['approach'] == point,obj)
    for start,end,areas in [([100,140],[126,120],[4,0,1]),([126,120],[100,140],[1,0,4])]:
        route = route_from(hut,start,end)
        require(route['path'][-1] == end and route['areas'] == areas,route)

    h = bytes.fromhex
    require(script(27,'EN') == h(
        '48310004000600330201000800 0f3c01010b00 543c016167756a65726f00 '
        '0f2601000c00 0c09a4 0c01a4 0c09a3 0c01a3 1d3a01018600ff0600 0c0963 0c0163 00'),'EN 27')
    require(script(27,'EX') == h('0c0da4 0c0da3 00'),'EX 27')
    require(script(27,'OC_0314')[0x56:] == h('8f0700010800 242f0119ffffffff 00'),'OC 314')
    board = script(27,'OC_0316')
    require(board[19:44] == h('018000 02dc00 068000 07c600 08b000 093a00 0a0301 0b8000 00'),'verbos')
    require(board[0x103:0x151] == h(
        '0f3c01016f00 1d3a01018600ff3f00 1000004101 c8000001000600 0ac8ff 182a00 '
        '40010200ff 9101000b 80 80 c0 2863810b00 1a63810100 2a63ff 180e00 '
        'ad010006 8101007e004000 d20100 182700'),'OC 316')
    book = json.loads((root/'game/dialogues/playa.json').read_text('utf8'))
    require([board[pos+2:].split(bytes(1),1)[0].decode('cp850')
             for pos in (0x40,0x68,0x9c,0xe2,0x151)] == book['hutBoard'],'hutBoard')
    require(script(27,'LS_0200') == h('40ff 5801 185d00 910100f6 d80f')
            + book['hutTooBig'][0].encode('cp850') + h(
            '00 ae02 9e01007e007800 ae810100 910100f7 80 5800 29410100 2941010f '
            '07410100 5d4101011800ff b601003c01 ae810100 c0 190a3c010000 a0'),'LS 200')

    offer = script(25,'LS_0205')
    require(offer[:0x19] == h('5800 40010100ff 62cc 1a61800100 5dcc03019800ff 29e20200')
            and offer[0x239:] == h(
            '2d0500 2d0300 2d0400 07300100 07310100 07320100 07330100 '
            '072f0101 5d2f01010600ff 073a0101 5d3a01010600ff 62d4 07c40300 '
            '07c50300 1a20000400 c0 a0'),'LS 205')
    escape = script(25,'SC_0099')
    require(escape[:0x20] == h('40010300ff dd0100019600019500ff 9301001326ff ad010019 8101002b016600')
            and escape[0x56:0x7f] == h(
            '5801 181700 2e3c0000 9e010036016600 ae810100 910100f6 2e3c0000 c0 '
            '2ad2ff 2e1e0000 12a801 ae03'),'SC 99')
    pages = []
    for pos in (0x7f,0xc8,0xe0,0xfe,0x12d,0x187,0x1e5):
        text = escape[pos+3:].split(bytes(1),1)[0]
        pages.extend(part.decode('cp850') for part in text.split(h('ff03')))
    require(pages == [p.replace('\n',' ') for p in book['villageEscape']],'villageEscape')
    require(script(25,'LS_0210')[0x47:] == h(
        '5800 6263 0c0d63 dd0100011600011500ff 2d0500 2d0400 2d0300 c0 '
        'ad010006 8101007e004000 d20100 a0'),'LS 210')
    require(script(25,'EX') == h(
        '5da400019800ff 68000065 2800004600 68000064 2800003d00 5dcc03019800ff '
        '5d3601019800ff 1a20000400 2d0300 2d0400 2d0500 2d0800 1000003701 88000001001200 '
        '0c0f5c 0c0d64 0c0d6b 0c0d6c 0c0d6d 0c0d89 68000066 2800000300 0c0d66 '
        '0c0f4b 0c0d5c 0c0d5d 0c0d5e 0c0f22 0c0d65 1a74000a00 2d0700 00'),'EX 25')
    gesture = script(25,'LS_0215')
    require(gesture[:5] == h('1a00400300') and gesture[0x41:0x63] == h(
        'd100400240 ac0140010200061600000302013c0004ff 2b0140 d100400340 16004002'),'LS 215')
    print('LF 25 y 27 verificadas. Puertas, ofrenda, fuga, recorrido, gestos y textos.')


if __name__ == '__main__':
    main()
