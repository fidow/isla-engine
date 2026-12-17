"""Compara el retrato y ambos saludos de Carla con los discos."""
import json
import struct
from PIL import Image
from bloques import children, index_disks, read_block, require, root, transform


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    h = bytes.fromhex
    directory, = [b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0O']
    require(directory[8+4*723:12+4*723]==h('0000000f'),'723 inicial')
    disk = (folder/'DISK04.LEC').read_bytes().translate(transform)
    _,fo = read_block(disk,6)
    _,lf = read_block(disk,dict(struct.iter_unpack('<BI',fo[7:]))[62])
    _,ro = read_block(lf,8)
    bm, = [b for _,t,b in children(ro,6) if t==b'BM']
    ref = root/'src/salas/DISK_0004/LE/LF_0062/RO'
    require(bm==(ref/'BM').read_bytes(),'BM')
    require(records[62,'OI_0723'][2]==(ref/'OI_0723').read_bytes(),'OI')
    for name,file,size,counts in [
            ('BM','backgrounds/0062',(320,144),(260,337,15,0)),
            ('OI_0723','objects/0062-0723',(88,80),(24,264,0,0))]:
        png = root/f'assets/{file}.png'
        require(png.read_bytes()==(ref/f'{name}.png').read_bytes(),name)
        with Image.open(png) as im:
            require(im.size==size and im.mode=='P',name)
            histogram = im.histogram()
            require(tuple(histogram[i] for i in (8,6,2,10))==counts,name)

    def body(a,n):
        disc,_,block = records[a,n]
        require(disc==(4 if a==62 else 1),n)
        return block if n.startswith('OC_') else block[6:]

    require(body(10,'SC_0001')[0x614:0x619]==h('1a1c000500'),'SC 1')
    require(body(10,'SC_0005')==h('700b0000a0'),'SC 5')
    changes = b''.join(h('483100040006003302')+struct.pack('<HH',a,b)
                       for a,b in [(4,8),(5,6),(3,2),(15,10)])
    require(body(62,'EN')==changes+h('700b000000'),'EN 62')
    require(body(62,'EX')==h('00'),'EX 62')
    require(body(62,'OC_0723')==h('150000004f43d3020017050b000000000050140000'),'OC 723')
    esgrima = json.loads((root/'game/dialogues/esgrima.json').read_text('utf8'))
    carla = json.loads((root/'game/dialogues/carla.json').read_text('utf8'))

    def line(key):
        text, = (esgrima if key in esgrima else carla)[key]
        return h('14ff010a00f00008000f')+text.encode('cp850')+bytes(1)

    sc58 = body(61,'SC_0058')
    draw = h('ae02 05d302ff00ff00')
    require(sc58[:0x109]==(
        h('5801 18ed00 481b010000e600 723e 07d30200 2e1e0000 2815807500 1a15800100')+
        line('dare')+draw+line('denied')+h('185c00')+line('return')+draw+line('again')+
        h('ae02 2e0a0000 a805000d00 14ff0f2000 1a15800100 180200 5800 d20100')),'SC 58')
    require(sc58[0x109:0x110]==h('481b0100001701') and
            sc58[0x6a6:0x6a9]==h('461b01'),'reintentos')
    require(body(61,'SC_0061')[:0x87]==(
        h('9a00402000 1a20000e00 0a11010500ff 1a016000000000 1a016001000000 40ff 5801 185700 723e 07d30200 2e1e0000')+
        line('already')+h('ae02 07d30201')+line('what')+
        h('ae02 2e0a0000 c0 d20100 1105f8 80 1105f8')),'SC 61')
    print('LF 62, OC 723, SC 1/5 y saludos SC 58/61 verificados en los discos.')


if __name__=='__main__':
    main()
