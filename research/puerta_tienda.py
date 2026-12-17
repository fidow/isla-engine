"""Verifica los accesos 401 y 446 y el mapa de la tienda contra los discos."""
from copy import deepcopy
import json
import struct
import sys
from bloques import children, index_disks, read_block, require, root, transform

sys.path.insert(0,str(root))
from editor.caminos import route_from


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    directory, = [b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0O']
    for n,raw in [(401,'0000000f'),(446,'0040000f')]:
        require(directory[8+n*4:12+n*4] == bytes.fromhex(raw),n)
    disk = (folder/'DISK03.LEC').read_bytes().translate(transform)
    _, fo = read_block(disk,6)
    tag,lf = read_block(disk,dict(struct.iter_unpack('<BI',fo[7:]))[30])
    require(tag == b'LF' and int.from_bytes(lf[6:8],'little') == 30,'LF 30')
    _, ro = read_block(lf,8)
    bx, = [b for _,kind,b in children(ro,6) if kind==b'BX']
    store = json.loads((root/'game/rooms/0030.json').read_text('utf8'))
    require(bx[6] == len(store['areas']) == 8,'BX')
    for i,area in enumerate(store['areas']):
        require(struct.unpack_from('<8hBBH',bx,7+i*20) ==
                (*sum(area['corners'],[]),area['depth'],area['flags'],area['scale']),('BX',i))
    routes = b''.join(bytes(sum(row,[])+[255]) for row in store['routes'])
    require(bx[7+20*8:] == routes,'rutas BX')

    def script(room,name):
        disc,_,block = records[room,name]
        require(room not in (30,34) or disc == 3,(room,name))
        return block[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    h = bytes.fromhex
    colors = [(15,1),(0,2),(0,3),(1,4),(11,6),(2,7),(5,8),(0,9),(0,11)]
    palette = b''.join(h('483100040006003302') + struct.pack('<HH',a,b) for a,b in colors)
    blocked = (2,3,7)
    boxes = b''.join(h('3001')+bytes((n,160)) for n in blocked)
    require(script(30,'EN') == palette + h('bc5d00 dd0100019700ff') + boxes + h(
        '68000078 2800004600 283f810800 1a3f810100 0acdff 16640003 1a65800000 '
        '68000040 a800000500 1a64000000 a864000d00 0ad1ff 07930100 2ac8ff '
        '180d00 2d0b00 5d9801019800ff 0ad0ff 0acbff 00'),'EN')
    require(script(30,'EX') == h('dd0100011700ff 00'),'EX')
    player = deepcopy(store)
    for n in blocked:
        require(store['areas'][n]['flags']==0,n)
        player['areas'][n]['flags'] = 160
    start = [80,126]
    require(route_from(store,start,[281,131]) ==
            dict(path=[start,[232,141],[275,148],[301,141],[281,131]],areas=[0,2,3,7]),'tendero')
    for point,y in [([281,131],131),([301,141],141),([275,148],141)]:
        require(route_from(player,start,point) == dict(path=[start,[232,y]],areas=[0]),point)
    for point in ([232,127],[232,135],[155,76],[173,78]):
        require(route_from(player,start,point)==route_from(store,start,point),point)

    inside = script(30,'OC_0401')
    outside = script(34,'OC_0446')
    require(list(struct.unpack_from('<HH',inside,13)) == start,'401')
    require(list(struct.unpack_from('<HH',outside,13)) == [671,120],'446')
    require(inside[19:0x2a] == h('013e00 026800 088800 0a8c00 5a2a00 00 70756572746100'),'verbos 401')
    require(inside[0x2a:0x3e] == h('0f9101000800 1ab5000100 180500 1ab5000200 00'),'sugerencia 401')
    require(inside[0x3e:0x8c] == h(
        '8f0700002300 40010200ff 910100f7 80 9101000a 8080 0a1901910101be01ff '
        '80 91010003 910100f4 c000 8f0700011900 40010200ff 9101000a 8080 91010003 '
        '0a1a01910101be01ff c000 0a1fff00'),'gestos 401')
    voodoo = script(29,'OC_0381')[0x2a:0x78]
    require(inside[0x3e:0x8c] == voodoo.replace(h('7d0101c401'),h('910101be01')),'381 y 401')
    require(inside[0x8c:] == h('0f9101010300 0accff 00'),'salida 401')
    require(script(30,'LS_0204')[:0x48] == h(
        '1a00400000 1000009201 c8000001000a00 2862800500 1a00400100 '
        '1000009a01 c8000001000a00 2863800500 5a00400100 48004000001000 '
        '0f9101010800 24be0122ffffffff 6200'),'LS 204')
    require(outside[19:] == h(
        '012a00 023400 083e00 0a4e00 5a4200 00 70756572746100 0a1901be01019101ff00 '
        '0a1a01be01019101ff00 0a1fff00 0fbe01000500 1ab500010000 0fbe01013000 '
        '28c5810b00 2491011effffffff 182000 9401000f') + b'Eso no es la iglesia.'
        + h('00 190abf010000 00'),'446')
    require(script(10,'SC_0025')[0xa:0x3a] == h(
        '8f0040005500 9d0040010600ff2100 40010200ff 87004001 a801400d00 '
        '9d0140010b00ff0400 87014001 1c02 c0 182b00'),'SC 25')
    require(script(10,'SC_0026')[0xa:] == h(
        '8f0040011e00 40010200ff 87004000 a801400d00 9d0140010b00ff0400 '
        '87014000 1c03 c0 a0'),'SC 26')
    print('LF 30 y 34 verificadas. EN, EX, BX, rutas de ambos actores, 401/446, SC 25 y 26.')


if __name__ == '__main__':
    main()
