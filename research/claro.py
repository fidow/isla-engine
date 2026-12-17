"""Coteja los guiones, objetos y zonas del claro del circo contra los discos."""
import json
import struct
from bloques import children, index_disks, read_block, require, root, transform


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    disk = (folder/'DISK05.LEC').read_bytes().translate(transform)
    tag, fo = read_block(disk,6)
    require(tag == b'FO',tag)
    tag, lf = read_block(disk,dict(struct.iter_unpack('<BI',fo[7:]))[52])
    require(tag == b'LF' and lf[6:8] == b'4\x00',52)
    tag, ro = read_block(lf,8)
    require(tag == b'RO',tag)
    bx, = [b for _, kind, b in children(ro,6) if kind == b'BX']
    scene = json.loads((root/'game/rooms/0052.json').read_text('utf8'))
    require(bx[6] == len(scene['areas']),52)
    for i, area in enumerate(scene['areas']):
        values = struct.unpack_from('<8hBBH',bx,7+i*20)
        require(values == (*sum(area['corners'],[]),area['depth'],area['flags'],area['scale']),
                (52,'BX',i))

    def script(name):
        disc, _, b = records[52,name]
        require(disc == 5,name)
        return b[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    colors = [(4,9),(11,10),(14,2),(5,4),(5,6),(3,1)]
    palette = b''.join(bytes.fromhex('483100040006003302') + struct.pack('<HH',a,b)
                       for a,b in colors)
    require(script('EN') == palette + bytes.fromhex(
        '30010710 2acaff 2ac9ff 2acbff 6ac8017002ff 6ac8017302ff 00'),'EN')
    require(script('EX') == bytes.fromhex('930100040802ff 00'),'EX')
    require(records[10,'SC_0001'][2][0x766:0x76b] == bytes.fromhex('1a13000600'),'SC 1')
    wait = bytes.fromhex('80 ac0440811300061600000204ff 2b0440')
    require(script('LS_0200') == bytes.fromhex(
        'ac034081004001010002ff ac024081004001020002ff 9a01400040 850140ff00ff00')
        + wait + bytes.fromhex('460140 c401400240deff 850340ff00ff00')
        + wait + bytes.fromhex('18beff a0'),'LS 200')
    require(script('LS_0201') == bytes.fromhex(
        '80 c300000100 440000e400f3ff 126e01 80 c300000100 780000e400f3ff 12a000 '
        '5d6303010600ff 18d6ff a0'),'LS 201')
    require(script('LS_0202') == bytes.fromhex(
        'fb00000100 48000006001f00 c300000100 440000c8000600 910100ff 19fe '
        '80 fb00000100 0800000600f3ff 80 18d1ff a0'),'LS 202')
    require(script('LS_0203') == bytes.fromhex(
        'fb00000100 44000007000300 181400 930100040802ff 80 fb00000100 4400000700f3ff '
        '930100041008ff 80 fb00000100 7800000800f3ff 18d5ff a0'),'LS 203')

    objects = {o['id']:o for o in scene['objects']}
    for n in (621,623,*range(624,630)):
        obj = objects[n]
        oc = script(f'OC_{n:04}')
        require([oc[9]*8,(oc[10]&127)*8,oc[11]*8,oc[17]&248] ==
                [obj[k] for k in ('x','y','width','height')],n)
        require(list(struct.unpack_from('<HH',oc,13)) == obj['approach'],n)
        if n >= 624:
            require(oc[19:] == b'\0\0' and oc[9:12] ==
                    bytes((9,0,3) if n < 627 else (17,2,3)),n)
    lines = json.loads((root/'game/dialogues/circo.json').read_text('utf8'))
    require(len(lines['tentPaid']) == len(lines['tentLook']) == 1,'OC 621 páginas')
    require(script('OC_0621')[19:] == bytes.fromhex('096900 0a2a00 00')
            + b'carpa del circo\0' + bytes.fromhex('2867800500 7233 183400 d80f')
            + lines['tentPaid'][0].encode('cp850')
            + bytes.fromhex('0000 d80f')
            + lines['tentLook'][0].encode('cp850') + b'\0\0','OC 621')
    require(script('OC_0623')[19:] == bytes.fromhex('0a1e00 00')
            + b'camino\0' + bytes.fromhex('24630355ffffffff 00'),'OC 623')
    print('LF 52 verificada en DISK05. EN, EX, LS 200–203, OC 621, 623–629, zonas y reloj SC 1.')


if __name__ == '__main__':
    main()
