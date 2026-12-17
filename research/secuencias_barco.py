"""Coteja los modos 1 y 2 de las secuencias de la receta y del avistamiento."""
import json
import struct
from bloques import index_disks, require, root


def main():
    records = index_disks(root/'MONKEY')
    lines = json.loads((root/'game/dialogues/sopa.json').read_text('utf8'))
    h = bytes.fromhex

    def body(room,name):
        disk,_,block = records[room,name]
        require(disk==(1 if room==10 else 5),(room,name))
        return block[0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6:]

    def text(key):
        return h('ff03').join(page.replace('™',chr(15)).encode('cp850') for page in lines[key])+bytes(1)

    start = body(10,'SC_0001')
    require(start[0x60a:0x614]==h('1a23001200 1a24001300'),'instalación de SC 18 y SC 19')
    require(start[0x760:0x765]==h('1a13000600'),'intervalo de guion')
    clear = h('19fe 0a0bff 0a0cff')
    require(body(10,'SC_0018') == h('5a5f010100 2c06 2c08 08004002002a00') + clear + h(
        '1ab400ffff a8b6001800 fab6000302ff 48650101000600 fab6000304ff 1ab6000000 '
        '48004001000500 ab01018002 48004003000500 ab01018002 607f a0'),'SC 18')
    require(body(10,'SC_0019') == h(
        '3a5f010100 2c05 2c07 48004001000800 ab02018002 180c00 48004003000500 '
        'ab02018002 6000 08004002001200') + clear + h('08004003000300 d20100 a0'),'SC 19')

    pot = body(14,'OC_0176')
    require(pot[0x26:0x2e] == h('a827000600 0a69ff') and
            pot[0x470:] == h('48030108000300 0a69ff 00'),'OC 176')
    require(body(14,'EN')[0x1a:0x1d]==h('2ac8ff'),'LS 200 con F')
    recipe = body(14,'SC_0105')
    require(recipe[:0x45] == h(
        '40010100ff 0c021c a833000400 0c825e00 13030a0154ff 5d0300019600019400ff '
        '2d030e 0103c6005900 1103fa 110306 3c42 3c1f 1c1c 1e01c5008800 d80f')
        + text('wowSoup'),'SC 105 inicio')
    palette = [(2,0),(10,2),(15,10),(2,0)]
    frames = bytearray()
    for i,scale in enumerate((0,32,64,96,128,160,192,255)):
        if i<4:
            for index,value in zip((254,0),palette[i]):
                frames += struct.pack('<BBBHBHB',10,147,1,index,1,value,255)
        elif i==4:
            frames += h('0a9301ff00ff')
        frames += h('130313') + bytes((scale,255,128))
    require(recipe[0x45:0xc3]==frames,'SC 105 escalas y cesiones')
    require(recipe[0xc3:0x11d] == h(
        '5801 186201 ae0101 1101f7 80 7c00001c 280000f6ff 2e1e0000 a833000300 '
        '9c5e00 2e780000 1101f6 d80f') + text('dizzy') + h(
        '2e780000 5c030101 7200 5c038181 7257 2e3c0000'),'SC 105 salto, sonido y viaje')
    require(recipe[0x1fb:0x203]==h('ae02 7200 2e1e0000') and recipe[0x221:]==h(
        '2ef00000 14ff0f2000 fc00005e00 2800000300 9c5e00 2c0d02 720e 2d0300 '
        '1af3000300 1a02010100 1301016eff 1101fa 110101 1a2000c900 0acaff c0 a0'),'SC 105 regreso')
    require(body(14,'LS_0201') == h(
        '48004002004900 40010200ff 62ca 14ff0f2000 91010003') + h('80')*12 + h(
        '9301000101ff 1101fa 2e140000 d80f') + text('unwell') + h('ae02 1a20000400 c0 a0'),'LS 201')

    sleep = body(14,'LS_0202')
    require(sleep[:0x1d] == h('2e1e0000 ac640001050001010003ff ac640006960000640001010002ff'),
            'LS 202 sorteo 1..5')
    starts = [0x1d,0x38,0x53,0x70,0x8a,0xa6]
    for i,(pc,end) in enumerate(zip(starts,starts[1:]),1):
        branch = struct.pack('<BHHh',0x48,100,i,end-pc-7)
        branch += h('14ff00a2006900010f0f') + text(f'sleep{i}')
        branch += struct.pack('<Bh',0x18,0xa6-end)
        require(sleep[pc:end] == branch,('LS 202 mensaje',i))
    require(sleep[0xa6:] == h(
        'ae02 ac6400061600000f01100004013c000102000402ff 2b6400 1841ff a0'),'LS 202 espera y vuelta')
    deck = body(19,'EN')
    require(deck[0x21:0x2c]==h('a802011400 3301a0008002') and
            deck[0x13a:]==h('48020101000800 0aceff 1a02010200 00'),'EN 19 avistamiento')
    require(body(19,'LS_0206')==h('40010100ff 80 1e0146017900 126001 ae0101 d80f')
            + text('land') + h('ae02 c0 a0'),'LS 206')
    print('SC 18, 19 y 105 verificados. Cinco mensajes de sueño, dos sorteos, despertar y avistamiento.')


if __name__ == '__main__':
    main()
