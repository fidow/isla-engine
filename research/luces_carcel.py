"""Coteja las antorchas y la corrosión de las dos celdas de LF 31."""
import json
import struct
from bloques import children, index_disks, read_block, require, root, transform


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    directory, = [b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0O']
    disk = (folder/'DISK03.LEC').read_bytes().translate(transform)
    _,fo = read_block(disk,6)
    tag,lf = read_block(disk,dict(struct.iter_unpack('<BI',fo[7:]))[31])
    require(tag == b'LF' and int.from_bytes(lf[6:8],'little') == 31,'LF 31')
    _,ro = read_block(lf,8)
    blocks = list(children(ro,6))
    ids = [int.from_bytes(b[6:8],'little') for _,t,b in blocks if t==b'OC']
    images = {int.from_bytes(b[6:8],'little'):b for _,t,b in blocks if t==b'OI'}
    source = root/'src/salas/DISK_0003/LE/LF_0031/RO'
    scene = json.loads((root/'game/rooms/0031.json').read_text('utf8'))
    objects = {o['id']:o for o in scene['objects']}
    require(sorted(objects)==sorted(ids)==sorted(images)==[*range(413,433),893,925],'objetos')
    h = bytes.fromhex
    for n in ids:
        oc = records[31,f'OC_{n:04}'][2]
        obj = objects[n]
        require([oc[9]*8,(oc[10]&127)*8,oc[11]*8,oc[17]&248,oc[12]] ==
                [obj[k] for k in ('x','y','width','height','parent')],n)
        if oc[12]:
            parent = ids[oc[12]-1]
            require(parent == {416:414,417:415,420:414,421:414,422:415,423:415}[n],n)
            require(bool(oc[10]&128) == (n in (421,423)),n)
        if 419<=n<=432:
            require(oc[19:]==h('0000') and directory[8+n*4:12+n*4]==h('0000800f'),n)
        if n in (414,415) or 419<=n<=432:
            require(images[n]==(source/f'OI_{n:04}').read_bytes(),('OI',n))
            png = (root/f'assets/objects/0031-{n:04}.png').read_bytes()
            require(png==(source/f'OI_{n:04}.png').read_bytes(),('PNG',n))
            require(struct.unpack_from('>II',png,16)==(obj['width'],obj['height']),n)
    for i,base in enumerate((424,427,430)):
        matches = [n for n,o in objects.items() if (o['x'],o['y'],o['width'],o['height']) ==
                   (96+96*i,72,8 if i else 16,16)]
        require(sorted(matches)==list(range(base,base+3)),base)

    def script(name):
        disc,_,block = records[31,name]
        require(disc==3,name)
        return block[7 if name.startswith('LS_') else 6:]

    require(script('EN') == h(
        '6acf01a801ff 6acf01ab01ff 6acf01ae01ff 284c800300 2ac9ff 2886800300 2acdff '
        'a830811d00 0c0943 0c0143 0c0a2f 0c022f 0c0b2f 0c032f a833000600 0c0b44 0c0344 '
        '285aa003000600 0c0b17 0c0317 00'),'EN')
    require(script('EX') == h('0c0d43 0c0e2f 0c0f2f 0c0f17 0c0f44 00'),'EX')
    require(script('LS_0207') == h(
        'ac0140810040061600000202ff 8f014000edff 850140ff00ff00 80 18e2ff a0'),'LS 207')
    require(records[10,'SC_0001'][2][0x766:0x76b]==h('1a13000600'),'SC 1')
    escape = script('SC_0067')
    pour = h('91010007 6241 0c0d42 a9004000 a900400f')
    require(escape[0xf4:0x130] == pour + h(
        '5d9e01010c00ff 5da001010c00ff 14040fad4e6172696365732100 07a30100 '
        '1304070405ff 1e040f007600'),'vertido Otis')
    require(escape[0x356:0x375] == pour + h('5d9f01010c00ff 5da101010c00ff'),'vertido rata')
    for offset,layer in [(0x130,420),(0x375,422)]:
        interval = h('80')*5 + h('1c2f') + h('80')*15 + h('3c2f') + struct.pack('<BHB',7,layer,1)
        require(escape[offset:offset+len(interval)] == interval,('efecto 47',layer))
    require(escape[0x1ab:0x1b6]==h('0a19019e01ff 80 07a50101'),'apertura 414')
    require(escape[0x391:0x3a5]==h('2e3c0000 9301000101ff 079f0101 1c02 07a70101'),'apertura 415')
    print('LF 31 verificada. Tres antorchas, 22 objetos y dos intervalos del efecto 47.')


if __name__ == '__main__':
    main()
