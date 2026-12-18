"""Coteja la puerta del gimnasio y busca accesos a la sala 60 en los listados."""
import json
import re
import struct
import sys
from bloques import children, index_disks, require, root

sys.path.insert(0,str(root))
from editor.caminos import nearest


def main():
    folder = root/'MONKEY'
    records = index_disks(folder)
    directory, = [b for _,kind,b in children((folder/'000.LFL').read_bytes(),0) if kind==b'0O']
    h = bytes.fromhex

    def script(room,name):
        disk,_,block = records[room,name]
        require(room not in (43,60) or disk==4,(room,name))
        return block[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    for room,n,target,projected,verbs in [
        (43,592,[136,89],[136,89],[1,8,90]),(60,713,[58,115],[63,120],[1,2,10,90])
    ]:
        require(directory[8+n*4:12+n*4]==h('0000000f'),('estado y clases',n))
        scene = json.loads((root/f'game/rooms/{room:04}.json').read_text('utf8'))
        door, = [o for o in scene['objects'] if o['id']==n]
        oc = script(room,f'OC_{n:04}')
        require([oc[9]*8,(oc[10]&127)*8,oc[11]*8,oc[17]&248] ==
                [door[k] for k in ('x','y','width','height')],n)
        require(list(struct.unpack_from('<HH',oc,13))==door['approach']==target,n)
        require(nearest(scene['areas'],target)[1]==projected,n)
        require(door['verbs']==verbs==list(oc[19:19+3*len(verbs):3]),n)

    require(script(43,'EN') == h(
        '4831000400060033020f000700 4831000400060033020b000800 48310004000600330203000100 '
        '0c0939 0c0139 0c0b16 0c0316 0c0a31 0c0231 00'),'EN 43')
    require(script(43,'EX') == h('0c0d39 0c0f16 0c0e31 00'),'EX 43')
    require(script(60,'EN') == h(
        '4831000400060033020f000700 48310004000600330205000800 '
        '0c0b6b 0c036b 0c0a17 0c0217 0c0a32 0c0232 0c0962 0c0162 0c096e 0c016e 0c098b 0c018b 00'),'EN 60')
    require(script(60,'EX') == h('0c0e6b 0c0e17 0c0e32 0c0d62 0c0d6e 0c0d8b 00'),'EX 60')
    require(script(43,'OC_0592')[19:] == h(
        '012400 082800 5a2c00 00 70756572746100 0a39ff00 0a1fff00 '
        '0f5002000800 1ab5000100 180500 1ab5000200 00'),'OC 592')
    require(script(60,'OC_0713')[19:] == h(
        '012700 023100 0a3b00 5a4a00 00 70756572746100 '
        '0a1901c902015002ff00 0a1a01c902015002ff00 '
        '0fc902010800 2450022bffffffff00 0fc902000500 1ab500010000'),'OC 713')
    require(script(10,'SC_0025')[0x10:0x36] == h(
        '9d0040010600ff2100 40010200ff 87004001 a801400d00 9d0140010b00ff0400 87014001 1c02'),'SC 25')
    require(script(10,'SC_0026')[0x15:0x2d] == h(
        '87004000 a801400d00 9d0140010b00ff0400 87014000 1c03'),'SC 26')
    require(script(43,'LS_0200') == h(
        '1a00400100 9101000a 1c31 80 91010003 08004003000100 80 460040 4400400500e3ff a0'),'LS 200')

    def check(room,name,spans):
        data = script(room,name)
        for pc,raw in spans:
            code = h(raw)
            require(data[pc:pc+len(code)]==code,(name,hex(pc)))

    check(10,'SC_0001',[(0x760,'1a13000600')])
    check(43,'SC_0057',[
        (0,'9a00402000 1a20000e00 0a11010500ff 40ff'),
        (0x4d,'0ac8ff 80 680000c8 280000f6ff c0 a813801800'),
        (0x9c,'07500201 1c02 2e1e0000'),
        (0xe8e,'187e01'),
        (0xffe,'1103f7 8080 07500200 2d0300 1c03 183a0e'),
        (0x100f,'723c 1a9c810100 5801 18750d 2d033c 01038c007b00 1103f8 2d013c 010143007b00'),
        (0x1030,'1101f9 1e0186007b00 1e03c8007b00 ae0103 1103f4 8080'),
        (0x1228,'1e03d2007b00 ae0103 1103f4 8080'),
        (0x1331,'2e1e0000'),
        (0x1353,'1e0390017b00 ae0103 ae02 2e3c0000 1303016b0517ff 1e03c2007b00 ae0103'),
        (0x142c,'723c'),(0x14a3,'723c'),
        (0x1dc9,'722b 13010101ff 2d012b 0e015002 1101fa 80 07500200 1c03 1a13800100 2e1e0000'),
        (0x1e4b,'9a20000040 0a11010200ff 2c01 2c03 a0')
    ])
    check(10,'SC_0014',[(0,'48004002007800 f5054014001500'),(0x43,'a805402d00 c8f920066005402400'),
                        (0xe4,'38014078001f00 04014080001800'),(0x105,'9ac1000140')])

    # Velocidad de arranque y escala de los dos tramos de SC 57.
    from pasos import Original
    vm = Original()
    for start, target, xs in [(67,134,[74,82,90,98,106,114,122,130,134]),
                              (140,200,[147,155,163,171,179,187,195,200])]:
        path = list(vm.trace(start,123,target,123))[1:]
        require([(x,y) for x,y,_,_ in path] == [(x,123) for x in xs], (start, path))
    print('Entrada de Guybrush y el maestro en nueve y ocho ciclos de marcha')

    # Las llamadas indirectas se analizan aparte. No se infieren destinos del byte 0x3c.
    loads = set()
    indirect = set()
    for (room,name),(disk,_,block) in records.items():
        if name.startswith('OI_') or len(block)==6:
            continue
        path = root/f'src/salas/DISK_{disk:04}/LE/LF_{room:04}'
        if not name.startswith('SC_'):
            path /= 'RO'
        text = (path/(name+'.sc')).read_text('latin1')
        for number,args in re.findall(r'(?:start|chain)Script\((106|118|125),\[([^\]]*)\]',text):
            indirect.add((room,number,args))
        for pc,dest in re.findall(r'^([0-9A-F]+): loadRoom(?:WithEgo\([^,]+,|\()([^,)]+)',text,re.M):
            if dest=='60' or not dest.isdecimal():
                loads.add((name,pc,dest))
    require(loads=={('SC_0057',pc,'60') for pc in ('100F','142C','14A3')} |
            {('SC_0106','000E','Local[0]'),('SC_0118','062A','Local[1]'),('SC_0125','00DE','Local[3]')},loads)
    require(indirect=={(39,'106',''),(78,'125',''),(31,'118','443,34'),
                       (48,'118','865,85'),(61,'118','866,85')},indirect)
    print('LF 43 y 60 verificadas. Puertas 592 y 713, cinco golpes y tres entradas directas en SC 57.')


if __name__ == '__main__':
    main()
