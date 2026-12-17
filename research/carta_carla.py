"""Coteja la entrega directa de la carta y los tramos comunes con SC 61."""
import json
import struct
import sys
from PIL import Image
from bloques import cache_plan, children, index_disks, read_block, require, root, transform
from vestuario import extract

sys.path.insert(0,str(root))
from editor.caminos import nearest, route_from


def costume(folder):
    directory, = [b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0C']
    room,offset = struct.unpack_from('<BI',directory,8+68*5)
    disk = (folder/'DISK05.LEC').read_bytes().translate(transform)
    _,fo = read_block(disk,6)
    tag,lf = read_block(disk,dict(struct.iter_unpack('<BI',fo[7:]))[room])
    require(room==19 and tag==b'LF','ubicación del traje 68')
    tag,co = read_block(lf[8:],offset)
    file = root/'src/salas/DISK_0005/LE/LF_0019/CO_0068'
    require(tag==b'CO' and co==file.read_bytes(),'CO 68')
    palette,cells,actions,mirror = extract(file)
    meta = json.loads((root/'assets/animations/0068.json').read_text('utf8'))
    require(meta['palette']==palette and meta['mirrorFlag']==mirror,'paleta 68')
    require(json.loads(json.dumps(actions))==meta['actions'],'pistas 68')
    require(actions[25][0]==dict(loop=False,frames=[0,6,7,7,6,6,7,8,8,6,9,9,2,2,2]),'mostrar')
    require(actions[29][0]==dict(loop=False,frames=[2,9,9,6,6,0]),'guardar')
    require(len(cells)==len(meta['frames'])==10,'celdas')
    with Image.open(root/'assets/sprites/0068.png') as image:
        for i,sprite,coords in cells.values():
            frame = meta['frames'][i]
            require(all(frame[k]==v for k,v in coords.items()),('desplazamiento',i))
            x,y = frame['u'],frame['v']
            require(sprite.size==(frame['w'],frame['h']) and
                    sprite.tobytes()==image.crop((x,y,x+frame['w'],y+frame['h'])).tobytes(),('celda',i))


def check_entry(payload):
    _,ops,guard=cache_plan(payload)
    require(guard==136 and ops==[('lockCostume',68),('loadCostume',68)],'reserva de CO 68')
    for active in (False,True):
        for fixed in (False,True):
            # Seguir los desplazamientos físicos de los dos saltos, incluso si
            # la primera condición impide consultar el tipo de almacenamiento.
            pc=4
            for value in (active,fixed):
                if pc==len(payload)-1:
                    break
                skip=struct.unpack_from('<h',payload,pc+3)[0]
                pc+=5+(0 if value else skip)
            require(pc==(14 if active and fixed else 20),(active,fixed,pc))
    for pos in (0,1,2,4,5,6,7,8,9,10,11,12,13,14,17,20):
        damaged=bytearray(payload)
        damaged[pos]^=1
        require(cache_plan(damaged) is None,('acepta alteración en EN 44',pos))


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    costume(folder)
    directory, = [b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0O']
    require(directory[8+4*720]&16,'clase 133 de Carla')
    h = bytes.fromhex

    def body(room,name):
        disk,_,block = records[room,name]
        require(disk==1,(room,name))
        return block[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    require(body(10,'SC_0001')[0x760:0x765]==h('1a13000600'),'SC 1')
    give = body(10,'SC_0002')
    require(give[0x3f:0x56]==h('4800400300fa00 4402400c005b00 9d0240018500ff4f00')
            and give[0x8c:0xa2]==h('f4000001000240 04000020000800 b7024050810140ff'),'SC 2')
    host = body(61,'OC_0720')
    require(h('505900') in host[19:38] and host[0x59:0x60]==h('0a88810040ff00'),'OC 720')
    check_entry(body(44,'EN'))
    require(body(44,'EN')==h('68000088 a800000b00 a833000600 0c0b44 0c0344 00')
            and body(44,'EX')==h('0c0f44 00'),'traje en LF 44')
    require(body(61,'EN')[0x55:0x73]==h(
        'a859800d00 2d0500 5dd002019800ff 180c00 68000088 2800000300 0ac9ff'),'regreso a LF 61')
    duel = body(61,'SC_0113')
    require(duel[6:13]==h('2814801701 722c') and duel[0x139:0x13c]==h('423dff'),'SC 113')
    note = body(61,'SC_0136')
    talk = body(61,'SC_0061')
    require(note[:0x41]==h(
        '40010200ff 62c8 1105f4 80 c0 480040ac03ee01 40010200ff '
        'ad01002c 81010086007b00 2d052c 0105b8007b00 910100f9 1105f8 722c 80 1105f8 110503 '
        '5801 18a001'),'SC 136 entrada')
    require(talk[0x195:0x1a9]==h('a830815000 ac64000178000103000201010003ff')
            and talk[0x330:0x341]==h('48c1007a00e401 1a59800100 5801 18be01'),'opción 122')
    require(note[0x41:0xb8]==talk[0x35e:0x3d5]==h(
        'a833005d00 a833003e00 e300000100 08000000000500 910100f5 80 f100000100 '
        '48000001001e00 9301000144ff 91010006') + h('80')*20 + h(
        '180b00 910100f7 8080 9101000a 80 1e0599007600 ae0105 1105f4 180c00 '
        '9101000a 4d0501001e ae0105 68000088 a800001300'),'mostrar y acercarse')
    require(note[0xcb:0xcf]==talk[0x3e8:0x3ec]==h('2e3c0000'),'pausa')
    require(note[0xf4:0x12c]==talk[0x412:0x44a]==h(
        'a833002f00 a833001e00 f100000100 48000044000f00 80 91010007 80808080 '
        '9301000101ff 180900 91010003 80 910100f6 180400 91010003'),'guardar')
    require(note[0x1e1:0x1fa]==talk[0x4ff:0x518]==h(
        'a805001200 14ff0f2000 9301000101ff 91010003 180200 5800'),'omisión')
    require(note[0x1fa:0x209]==h('c0 182700 182400 40010200ff 14050f')
            and note[0x219:0x227]==h('ae02 2e1e0000 c0 2ac8ff 6200 40ff'),'rechazo')
    require(note[0x227:0x27b]==talk[0x539:0x58d]==h(
        '1e05aa005a00 2e1e0000 1105ff 2d053d 010578014900 ad01003d 81010072014b00 '
        '910100f9 1105fb d20100 2e1e0000 5dd002019800ff 3605d202 ae0105 '
        '07d20201 1c02 2e1e0000 2d0500 07d20200 1c03 2e3c0000'),'puerta 722')
    require(note[0x27b:]==h('1a59800100 c0 a0'),'bit 89 al final')
    lines = json.loads((root/'game/dialogues/carla.json').read_text('utf8'))
    for data,keys,offsets in [
        (note,'show shock terrible sailing join meet reject',[0xb8,0xcf,0xdb,0x12c,0x16e,0x1bb,0x206]),
        (talk,'ridiculous whatIsIt ohNo ugly rescue crew dock',[0x341,0x3d5,0x3ec,0x3f9,0x44a,0x48c,0x4d9])
    ]:
        for key,pc in zip(keys.split(),offsets,strict=True):
            speaker = h('9401000f') if key in ('sailing','rescue') else h('14050f')
            pages = h('ff03').join(page.encode('cp850').replace(bytes([10]),h('ff01')) for page in lines[key])
            require(data[pc:].startswith(speaker+pages+h('00ae02')),key)

    inside = json.loads((root/'game/rooms/0044.json').read_text('utf8'))
    outside = json.loads((root/'game/rooms/0061.json').read_text('utf8'))
    for point in ([134,123],[184,123],[153,118],[170,90]):
        require(nearest(inside['areas'],point)==(0,point),point)
    door, = [o for o in outside['objects'] if o['id']==722]
    require(list(struct.unpack_from('<HH',body(61,'OC_0722'),13))==door['approach']==[368,67],722)
    require(route_from(outside,[376,73],door['approach'])==
            dict(path=[[376,73],[368,67]],areas=[7]),'camino a 722')
    print('SC 136 y 61 verificados. Traje 68, 14 intervenciones, puerta 722 y activación del bit 89.')


if __name__ == '__main__':
    main()
