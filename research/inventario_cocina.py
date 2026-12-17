"""Comprueba el inventario de la cocina del barco en los discos de la edición VGA."""
import struct
from bloques import children, index_disks, require, root


def main():
    folder = root / 'MONKEY'
    records = index_disks(folder)
    directory, = [b for _, tag, b in children((folder / '000.LFL').read_bytes(), 0) if tag == b'0O']

    def check(room, name, offset, raw):
        body = records[room, name][2]
        start = 0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
        expected = bytes.fromhex(raw) if isinstance(raw, str) else raw
        require(body.startswith(expected, start+offset), (room, name, hex(offset)))

    def oc(obj, offset, raw, room=14):
        check(room, f'OC_{obj:04}', offset, raw)

    objects = {
        409:(30,'caramelos de menta',0), 449:(35,'mapa',0x20),
        721:(44,'Camiseta 100% Algodón',0), 729:(64,'camiseta',0),
        670:(58,'pétalo amarillo',2), 683:(59,'tarjeta de visita',1),
        176:(14,'cacerola',0x4002), 179:(14,'fuego al rojo vivo',0x8000),
    }
    for obj, (room, label, mask) in objects.items():
        require(directory[8+4*obj:12+4*obj] == mask.to_bytes(3,'little')+b'\x0f', obj)
        body = records[room, f'OC_{obj:04}'][2]
        require(body[body[18]:].split(b'\0')[0].decode('cp850') == label, obj)

    # Obtención de ambas camisetas, pétalo, tarjeta y posibilidad de perder esta última.
    check(61,'SC_0113',0x10E,'50d10207d10200')
    check(64,'LS_0200',0x219,'50d90207d90200')
    oc(659,0x97,'480400d70025001000009e024800000f000a00509e02079e0200',58)
    check(59,'SC_0056',0x24FE,'78150105000e0046150129ab020f50ab0207ab0200')
    oc(329,0x77,'29ab020029ab020f1a15010000',28)
    removed = (402,410,630,586,331,373,374,375,376,377)
    cleanup = b''.join(struct.pack('<BHB',0x29,obj,0) for obj in removed)
    check(97,'SC_0119',0x129,cleanup+b'\x72\x13\xa0')
    require(not set(removed).intersection(objects), 'embarque')

    # Preposiciones y despacho del primer objeto seleccionado.
    check(10,'SC_0004',0x3BE,'486b0008001000a86c000b000a08816c00ff9a6e006900')
    check(10,'SC_0004',0x41B,'a86e001100a86d000600181e00180300')
    check(10,'SC_0008',0,'1a690000001a014081009d0040810140ff05009a690001404601404401408400e8ffa0')
    check(10,'SC_0002',0x395,'9a07000140f701400040810240810040ff')
    for i, obj in enumerate((409,449,721,729)):
        prefix = struct.pack('<BH',0x5D,obj)
        check(14,'EN',0x1D+7*i,prefix+bytes.fromhex('018200ff'))
        check(14,'EX',0x10*i,prefix+bytes.fromhex('010100010200010300010400ff'))
    check(14,'EX',0x40,'00')
    oc(409,0x7C,'a800400900790800400700',30)
    for obj, pc in [(449,0x26),(721,0x55),(729,0x82)]:
        oc(obj,pc,'9d0700018200ff0900790800400700',objects[obj][0])
    oc(683,0x35,'79080040070000',59)
    oc(670,0x54,'4800404b01090019084b019e021825004800407a01090019087a019e02181500'
                '480040db010b0037db0150019e02ff1803000a03ff00',58)

    # La suma de la receta no contiene los bits 382 ni 550.
    oc(176,0xAD,'38030108003000')
    oc(176,0xE4,'2813824600')
    oc(176,0x12F,'a8004046035db000019200ff')
    oc(176,0x1DD,'48004099012d001ab0810100')
    oc(176,0x20C,'1c1f183c02')
    oc(176,0x405,'480040c1013600')
    oc(176,0x43A,'1a26820100180b00a90040001a7e8101001c1f')
    oc(176,0x44D,'ac030181ab8181ac810281ad810281ae810281b2810281af810281b0810281b18102ff')
    oc(176,0x470,'480301080003000a69ff00')
    for obj in (721,729,670,683):
        require(struct.pack('<BHH',0x48,0x4000,obj) not in records[14,'OC_0176'][2],
                ('rama especial en caldero',obj))

    for obj, pc, take in [(721,0x7D,0x84),(729,0x8E,0x95),(670,0xD2,0xD9),
                          (449,0xE3,0x120),(683,0x1B4,0x1D2)]:
        oc(179,pc,struct.pack('<BHH',0x48,0x4000,obj))
        oc(179,take,struct.pack('<BHBBh',0x29,obj,0,0x18,0x1E3-take-7))
    oc(179,0xEA,'a826823100')
    oc(179,0x1E3,'100000b70388000001001700100000b7034800000e00080069b703010018030050b703')
    require(bytes.fromhex('4800409901') not in records[14,'OC_0179'][2], '409 en fuego')
    print('LF14 EN/EX, seis objetos, caldero, fuego y retirada al embarcar verificados.')


if __name__ == '__main__':
    main()
