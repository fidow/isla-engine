"""Coteja los tres retratos de la taberna y sus guiones locales en DISK02."""
import json
import re
import struct
from PIL import Image
from bloques import children, index_disks, require, root


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    directory, = [b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0O']
    h = bytes.fromhex

    def body(room,name):
        disk,_,block = records[room,name]
        require(disk==(1 if room==10 else 2),(room,name))
        return block[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    require(body(10,'SC_0001')[0x760:0x765]==h('1a13000600'),'intervalo de SC 1')
    require(body(10,'SC_0022')[0x31f:].startswith(h('7a3e0905a000a000030a1302')+
            b'<PUBLICIDAD>'+h('0007ff')),'verbo 62')
    for room,number,door,pc,end,colors in [
        (79,88,341,0x61,0x12f6,[(7,8),(7,5),(5,4)]),
        (81,89,347,0x73,0xec6,[(7,8),(15,7)]),
        (82,90,344,0x5e,0x5cd,[(3,1),(5,6),(2,8),(4,9),(3,7)])
    ]:
        script = body(room,f'SC_{number:04}')
        require(body(28,f'OC_{door:04}')[pc:pc+3]==bytes((10 if room==79 else 42,number,255)),door)
        require(script[9:16]==bytes((114,room))+h('1a20000e00') and script[end:end+2]==h('721c'),room)
        pause = 0x2f if room==82 else 0x34
        require(script[pause:pause+3]==h('808080'),('saludo',room))
        palette = b''.join(h('483100040006003302')+struct.pack('<HH',a,b) for a,b in colors)
        clear = {79:h('07450300'),81:h('07510300'),82:b''}[room]
        require(body(room,'EN')==palette+clear+bytes(1),('EN',room))
        scene = json.loads((root/f'game/rooms/{room:04}.json').read_text('utf8'))
        ref = root/f'src/salas/DISK_0002/LE/LF_{room:04}/RO'
        for obj in scene['objects']:
            n = obj['id']
            if n>897:
                continue
            oc = body(room,f'OC_{n:04}')
            require([oc[9]*8,(oc[10]&127)*8,oc[11]*8,oc[17]&248] ==
                    [obj[k] for k in ('x','y','width','height')],n)
            require(directory[8+4*n:12+4*n]==h('0000800f' if room==82 else '0000000f'),n)
            require(records[room,f'OI_{n:04}'][2]==(ref/f'OI_{n:04}').read_bytes(),('OI',n))
            require((root/f'assets/objects/{room:04}-{n:04}.png').read_bytes()==
                    (ref/f'OI_{n:04}.png').read_bytes(),('PNG',n))

    def frames(ids,cycles=1):
        return b''.join(struct.pack('<BHHH',5,obj,255,255)+h('80')*cycles for obj in ids)

    require(body(79,'LS_0200')==frames((838,839,841))+h('a0'),'79 LS 200')
    require(body(81,'LS_0200')==h('0f5103010500 07510300 80 680000c9 a800000300 0acaff')
            +frames((850,851,850,852))+h('a0'),'81 LS 200')
    require(body(82,'LS_0200')==h('0f5503010400 07550300')+frames((855,856,855,858))+h('a0'),
            '82 LS 200')
    for room,number,points in [
        (79,88,'00AB 04A9 08FD 0937 09B2 0A61 0D16 0E50 0EDC 0FB0 121A 1260'),
        (81,89,'0091 0613 06F5 0880 08E0 0932 0AEE 0BAC 0D76')
    ]:
        script = body(room,f'SC_{number:04}')
        wait = h('0ac8ff 80 680000c8 280000f6ff')
        require([m.start() for m in re.finditer(re.escape(wait),script)]==
                [int(pc,16) for pc in points.split()],number)
    require(body(81,'LS_0201')==h('a0') and body(81,'LS_0202')==h('62c9 07810300 a0'),
            '81 LS 201 y 202')
    estevan = body(81,'SC_0089')
    for pc in (0x793,0xbfd):
        require(estevan[pc:pc+10]==h('055103ff00ff00 0ac9ff'),pc)
    for pc in (0x879,0xe33):
        require(estevan[pc:pc+7]==h('0acaff 07510300'),pc)
    require(body(81,'OC_0897')[19:]==h('0000'),'897')
    vendor = body(82,'SC_0090')
    for pc,raw in [(0x42,'0ac8ff 0a20ff'),(0x214,'5801 18c101'),(0x2c4,'2e1e0000 2acaff ae02'),
                   (0x3da,'a805001201 680000ca 2800000300 2acaff'),(0x4ee,'180200 5800'),
                   (0x535,'62ca 7a3e07ff 1804fb'),(0x5aa,'0ac8ff ad01001c')]:
        require(vendor[pc:pc+len(h(raw))]==h(raw),('SC 90',pc))
    require(body(82,'LS_0202')==h('8080 7a3e06ff 2e1e0000 7a3e07ff 2e1e0000 18edff a0'),
            '82 LS 202')
    require(body(82,'LS_0201')==frames((857,854),2)+h('18ebff a0'),'82 LS 201')
    require(records[82,'OI_0854'][2][8:]==records[82,'OI_0857'][2][8:],'imágenes tras el ID')
    for n in (854,857):
        with Image.open(root/f'assets/objects/0082-{n:04}.png') as image:
            require(image.mode=='P' and image.size==(48,24) and image.getcolors()==[(1152,0)],n)
    files = root/'src/salas/DISK_0002/LE'
    for room in (81,82):
        for path in (files/f'LF_{room:04}').rglob('*.sc'):
            text = path.read_text('latin1')
            if room==82:
                require(not re.search(r'(?:start|chain)Script\(201,',text),path)
            elif path.stem!='LS_0202':
                require(not re.search(r'\b897\b',text),path)
    print('SC 88, 89 y 90 verificados. 21 esperas, cartel 62 y objetos 854, 857 y 897.')


if __name__ == '__main__':
    main()
