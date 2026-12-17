"""Coteja la puerta del bar, el recorrido de LS 218 y el regreso desde la cocina."""
import json
import struct
import sys
from bloques import children, index_disks, read_block, require, root, transform

sys.path.insert(0,str(root))
from editor.caminos import nearest, route_from


def main():
    records = index_disks(root/'MONKEY')
    disk = (root/'MONKEY/DISK02.LEC').read_bytes().translate(transform)
    tag, fo = read_block(disk,6)
    require(tag == b'FO',tag)
    locations = dict(struct.iter_unpack('<BI',fo[7:]))

    def room(number, door, expected):
        scene = json.loads((root/f'game/rooms/{number:04}.json').read_text('utf8'))
        tag, lf = read_block(disk,locations[number])
        require(tag == b'LF' and int.from_bytes(lf[6:8],'little') == number,number)
        tag, ro = read_block(lf,8)
        require(tag == b'RO',tag)
        bx, = [b for _, kind, b in children(ro,6) if kind == b'BX']
        require(bx[6] == len(scene['areas']),number)
        for i, area in enumerate(scene['areas']):
            values = struct.unpack_from('<8hBBH',bx,7+i*20)
            require(values == (*sum(area['corners'],[]),area['depth'],area['flags'],area['scale']),
                    (number,'BX',i))
        obj, = [o for o in scene['objects'] if o['id'] == door]
        oc = records[number,f'OC_{door:04}'][2]
        require(list(struct.unpack_from('<HH',oc,13)) == obj['approach'] == expected,door)
        return scene

    bar = room(28,323,[595,125])
    kitchen = room(41,894,[51,129])
    require(nearest(kitchen['areas'],[51,129]) == (0,[51,129]),'llegada por 894')
    areas = bar['areas']
    require(areas[10]['corners'] == [[638,116],[638,116],[591,126],[591,126]],'zona 10')
    areas[10]['flags'] = 128
    require(nearest(areas,[595,125]) == (9,[593,128]),'puerta con zona 10 bloqueada')
    areas[10]['flags'] = 0
    require(route_from(bar,[593,128],[660,120]) ==
            dict(path=[[593,128],[591,126],[638,116]],areas=[9,10]),'paso a cocina')

    def tail(number, name, offset, raw):
        disk_id, _, body = records[number,name]
        start = 0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
        require(disk_id == 2 and body[start+offset:] == bytes.fromhex(raw),(number,name,hex(offset)))

    tail(28,'EN',0x9E,'1a2000ca0030010a802ac8ff802ac9ff00')
    tail(28,'LS_0202',0,'4800400200570030010a8048024002000a00286e0005009a6b00b500'
         '486c0043010f0042cb810040810140810240ff182c0062cb78c3000300230003000006'
         '4800001c001800430000060004000036010c005600000628000003000ad8ff4204810040810140810240ffa0')
    tail(28,'LS_0203',0,'19fe78c30003004c00b601004301030000064800001c002100430000060044000036010b00'
         '0ad7ff0a0bff62001807001106ff62d862d9181b00ae8101004b000043016b00a8000006007743016b00ff'
         '0a0bff62004204810040810140810240ffa0')
    tail(28,'OC_0323',0x13,'012a00024300084d000a51005a5b000070756572746100'
         '680000d3a8000006000ad6ff1809000a19014301017e03ff000a1a014301017e03ff000a1fff00'
         '0f43010103000adaff000f43010008001ab50001001805001ab500020000')
    tail(28,'LS_0218',0,'40010200ff 30010a00 9e010094027800 ae810100 c0 bc4b00 247e0329ffffffff a0')
    tail(28,'EX',0,'1a2000040000')
    tail(41,'OC_0894',0x13,'012a00023400083e000a42005a51000070756572746100'
         '0a19017e03014301ff000a1a017e03014301ff000a1fff000f7e030108002443011cffffffff00'
         '0f7e030008001ab50001001805001ab500020000')
    tail(41,'EX',0,'2d07000c0d410c0e3000')
    tail(28,'LS_0205',0x46,'486500290006000ad8ff180700074301000ad3ffa0')
    print('LF 28/41, puertas 323/894, LS 202/203/218, salida y proyección del recorrido verificadas.')


if __name__ == '__main__':
    main()
