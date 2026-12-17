"""Coteja los RoomColor de entrada, su orden y la excepción del claro 215."""
import json
import re
import struct
from PIL import Image
from bloques import children, index_disks, read_block, require, root, transform


def check_image(room,disk,pairs,counts):
    data=(root/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
    _,fo=read_block(data,6)
    _,lf=read_block(data,dict(struct.iter_unpack('<BI',fo[7:]))[room])
    _,ro=read_block(lf,8)
    bm,=[b for _,kind,b in children(ro,6) if kind==b'BM']
    folder=root/f'src/salas/DISK_{disk:04}/LE/LF_{room:04}/RO'
    require(bm==(folder/'BM').read_bytes(),('BM',room))
    file=root/f'assets/backgrounds/{room:04}.png'
    require(file.read_bytes()==(folder/'BM.png').read_bytes(),('PNG',room))
    with Image.open(file) as im:
        hist=im.histogram()
        require(im.mode=='P' and [hist[target] for _,target in pairs]==counts,room)
    if not any(counts):
        for obj in (root/'assets/objects').glob(f'{room:04}-*.png'):
            with Image.open(obj) as im:
                hist=im.histogram()
                require(im.mode=='P' and not any(hist[t] for _,t in pairs),obj)


def main():
    records=index_disks(root/'MONKEY')
    expected={}
    h=bytes.fromhex
    pattern=re.compile(h('483100040006003302')+b'(.{4})',re.S)
    for (number,name),(disk,_,block) in sorted(records.items()):
        if name!='EN':
            continue
        data=block[6:]
        if not data:
            require(number==88,'EN vacío')
            continue
        path=root/f'src/salas/DISK_{disk:04}/LE/LF_{number:04}/RO/EN.sc'
        listing=path.read_text('utf8')
        listed=[(int(off,16),int(a),int(b)) for off,a,b in
                re.findall(r'^([0-9A-F]+): RoomColor\((\d+),(\d+)\);',listing,re.M)]
        found=[(m.start()+7,*struct.unpack('<HH',m[1])) for m in pattern.finditer(data)]
        require(len(listed)==listing.count('RoomColor(') and listed==found,number)
        for i,(off,a,b) in enumerate(found):
            require(a<16 and b<16,(number,off,a,b))
            key=number
            if (number,off)==(58,0x783):
                require(data[0x70a:0x711]==h('480400d7008f00'),'sala lógica 215')
                require(data[0x779:0x789]==h('0a08ff4831000400060033020f000400'),'claro')
                key=215
            else:
                require(off=={4:13,25:5,70:5}.get(number,0)+7+13*i,(number,off))
            expected.setdefault(f'{key:04}',[]).append([a,b])

    table=json.loads((root/'game/colores_modo4.json').read_text('utf8'))
    require(table==expected and all(type(i) is int for pairs in table.values()
            for pair in pairs for i in pair),'colores_modo4.json')
    require(len(table)==69 and sum(map(len,table.values()))==189,'recuento')
    require(table['0058']==[[15,8],[15,14],[5,4]] and table['0215']==[[15,4]],'bosque')
    sc=records[90,'SC_0152'][2][6:]
    require(sc[0x30:0x38]==h('725a330200000100') and
            sc[0x52:0x68]==h('08310004000900330201000100180600330203000100'),'SC 152')
    for room,counts in {9:[0],43:[0,0,0],49:[0,0,9756],60:[0,0],
                        69:[0,0],90:[0,64000]}.items():
        check_image(room,records[room,'EN'][0],table[f'{room:04}'],counts)
    print('189 RoomColor de 68 EN, incluido el claro 215. Seis fondos cotejados.')


if __name__=='__main__':
    main()
