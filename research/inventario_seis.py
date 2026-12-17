"""Comprueba la ventana de inventario de seis filas en los discos de la copia local."""
import json
from bloques import index_disks, require, root


def main():
    records = index_disks(root/'MONKEY')
    scripts = {}
    for n in (1,4,9,17,22,23):
        disk, _, block = records[10, f'SC_{n:04}']
        path = root/f'src/salas/DISK_{disk:04}/LE/LF_0010/SC_{n:04}.sc'
        listing = path.read_text('utf8').splitlines()
        require(block[:6] == bytes.fromhex(listing[0].removeprefix('header ')), n)
        scripts[n] = block[6:], listing

    def check(n, pc, raw, line=''):
        body, listing = scripts[n]
        data = bytes.fromhex(raw) if isinstance(raw,str) else raw
        require(body.startswith(data,pc), (n, hex(pc)))
        if line:
            require(f'{pc:04X}: {line}' in listing, (n, line))

    check(1,0x3F7,'2677000700b0b0b0b0b0b0','setVarRange(Var[119],7,[0,176,176,176,176,176,176]);')
    check(1,0x402,'267e00070098a0a8b0b8c0','setVarRange(Var[126],7,[0,152,160,168,176,184,192]);')
    check(1,0x628,'1a22000900','VAR_INVENTORY_SCRIPT = 9;')
    check(22,0,'2c0d01','InitCharset(1);')
    for i in range(6):
        slot, var, key = 101+i,134+i,49+i
        check(22,0x23A+26*i,
              bytes([0x7A,slot,9,0xC5,119,32,i+1,0,126,32,i+1,0,3,5,4,13,2,255,6,var,0,0,7,18,key,255]),
              f'VerbOps({slot},[New(),SetXY(Var[119 + {i+1}],Var[126 + {i+1}]),Color(5),'
              f'HiColor(13),Text(getName(Var[{var}])),Off(),Key({key})]);')
        check(9,0x48+10*i,bytes([0x7A,slot,2,255,6,var,0,0,7,255]),
              f'VerbOps({slot},[Text(getName(Var[{var}])),Off()]);')
    check(22,0x2D6,'7a6b090595009900030104091008020102fe010506fe01070800071271ff')
    check(22,0x2F4,'7a6c09059500b00003010409100802090afe010506fe01030400071261ff')
    check(22,0x312,'7a640905a000900003031307ff')
    font = json.loads((root/'assets/fonts/1.json').read_text('utf8'))
    require(font['height'] == 8, 'altura')
    for code in range(1,11):
        glyph = font['glyphs'][chr(code)]
        require([glyph[k] for k in ('w','h','x','y')] == [8,8,0,0],code)

    # SC 9 completo, incluidas las seis etiquetas verificadas arriba.
    check(9,0,'787600000005001a76000000b105400100040540060008001a76000000181000',
          'unless (Var[118] < 0) goto 000C;')
    check(9,0x20,'a800400b00ac760081054001060003ff','unless (Local[0]) goto 0030;')
    check(9,0x30,'380540060005003a05400600c47600054005009a76000540')
    check(9,0x84,'1a02400100ac014081760081024002ff')
    check(9,0x94,'fd0340010001409a852002600340','Local[3] = findInventory(VAR_EGO,Local[1]);')
    check(9,0xA2,'a803401400ac64000165008102400201010003fffa640006ff4602404402400600c4ff')
    check(9,0xC5,'b10540010044054006003000a8760007007a6b06ff1804007a6b07ff')
    check(9,0xE1,'ac640081054081760003ff786400070007007a6c07ff1804007a6c06ff180800')
    check(9,0x101,'7a6b07ff7a6c07ffa0','VerbOps(107,[Off()]);')
    require(len(scripts[9][0]) == 0x10A, 'fin SC 9')
    check(17,0x4E,'ab02016401ab02656c050a09ff0a17ff')
    check(4,0,'282382190048024002000f00286e000a00a8b50005009a6b00b500181600'
              'a86c001100a8b5000c00486b000a0005009a6b00b500')
    check(4,0x30D,'4801406b0008003a760001004209ff4801406c0008005a760001004209ff')
    check(4,0x32B,'38014065003c000401406a003500086b000a002c00ac044081014001650003ff')
    check(4,0x34B,'a86e000a009a6d00862004601807009a6c00862004601a064001001819001802006200')
    check(4,0x411,'a806408e00a86c004000a86e001100a86d000600181e00180300187600182700'
                  '486b000a000e009000006c000800000f000200620019fe082100020002006202f96b006c006d00')
    check(23,0,'44340000004d01442d0098002a00442c00a8001900ac0240812d000198000301080005ff')
    check(23,0x24,'9a004086200260','Local[0] = Var[134 + Local[2]];')
    check(23,0xCC,'a86e0017008800406c0008009a6d0000401805001a6d000000182800'
                  '486b000a001c0090000000404800000f0008009a6c0000401805001a6c0000001805009a6c000040')
    # Los OC se direccionan desde el inicio del bloque y LS incluye un byte de número.
    for room, name, pc, data in (
        (41,'LS_0213',0xCB,'294b010d'),
        (41,'LS_0214',0x07,'694b010100'),
        (53,'LS_0210',0x4A7,'507c03507a03507b03507903'),
        (59,'SC_0056',0x250C,'50ab0207ab0200100000200388000001000700502003'),
        (83,'LS_0200',0xC25,'505b03075b0300505c03075c0300505d03'),
        (20,'EN',0xA5,'5015012915010e5024012924010e'),
        (20,'SC_0093',0xBE,'6915010100'),
        (20,'SC_0163',0x1A,'6924010100'),
        (20,'SC_0164',0x48,'50a300'),
        (20,'OC_0278',0x35,'5011011a00401201d00040870040004600404400401301'),
        (25,'OC_0309',0x55,'d00040870040004600404400402b01'),
        (25,'SC_0101',0x4FD,'5037010737010050380107380100'),
        (25,'SC_0103',0x572,'540f03626f74656c6c61206da0676963'),
        (80,'LS_0201',0x0B,'d0004087004000'),
    ):
        block=records[room,name][-1]
        base={'OC':0,'LS':7}.get(name[:2],6)
        require(block.startswith(bytes.fromhex(data),base+pc),(room,name,hex(pc)))
    removed = (105,95,670,449,331,81,904,91,92,108,175,183,182,951)
    discard = b''.join(bytes([0x29,i&255,i>>8,0]) for i in removed)
    require(records[19,'SC_0104'][-1].startswith(discard,6+0x114),'SC 104, desembarco')
    pot=records[14,'OC_0176'][-1]
    require(pot.startswith(bytes.fromhex('48004058001b001aab810100'),0x13b),'OC 176, tinta')
    require(pot.startswith(bytes.fromhex('48004099012d001ab0810100'),0x1dd),'OC 176, mentas')
    lines=json.loads((root/'game/dialogues/playa.json').read_bytes())['hermanMints']
    require(len(lines)==2,'SC 93, dos frases')
    gift=bytes.fromhex('48004099016f0040010200ff9101000a80809101000329990100')
    gift+=bytes.fromhex('ae02').join(bytes.fromhex('14070f')+t.encode('cp850')+bytes(1) for t in lines)
    require(records[20,'SC_0093'][-1].startswith(gift+bytes([0xc0]),6+0x183),'SC 93, mentas')
    print('Desembarco, receta, entrega de mentas y frases de Herman verificadas.')
    print('LF 20, 25 y 80, reservas de inventario y recogidas de la isla verificadas.')
    print('LF 10, SC 1/4/9/17/22/23, seis filas, teclas 1–6, Q/A y glifos verificados.')


if __name__ == '__main__':
    main()
