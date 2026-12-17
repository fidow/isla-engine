"""Compara los dos lados de la puerta y la entrada musical con los discos locales."""
from bloques import children, index_disks, require, root


def main():
    folder = root / 'MONKEY'
    records = index_disks(folder)

    def script(room, name, pieces, whole=True):
        # Los offsets OC incluyen la cabecera. Los demás comienzan tras ella.
        disk, _, block = records[room, name]
        start = 0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
        data = block[start:]
        path = root / 'src/salas' / f'DISK_{disk:04}/LE/LF_{room:04}'
        if not name.startswith('SC_'):
            path /= 'RO'
        listing = (path / f'{name}.sc').read_text('utf8').splitlines()
        require(block.startswith(bytes.fromhex(listing[0].removeprefix('header '))), name)
        end = 0
        for pc, raw, line in pieces:
            if whole:
                require(pc == end, (room, name, pc))
            code = bytes.fromhex(raw)
            end = pc + len(code)
            require(data[pc:end] == code, (room, name, hex(pc)))
            if line:
                require(f'{pc:04X}: {line}' in listing, (name, line))
        require(not whole or end == len(data), (room, name, 'fin'))

    directory, = [b for _, tag, b in children((folder / '000.LFL').read_bytes(), 0) if tag == b'0O']
    for obj, raw in [(381, '0000000f'), (452, '0040000f')]:
        require(directory[8+4*obj:12+4*obj] == bytes.fromhex(raw), obj)
    script(10, 'SC_0001', [
        (0x41C, '48300004006200', 'unless (VAR_SOUNDCARD == 4) goto 0485;'),
        (0x46E, '1a5e00a500', 'Var[94] = 165;'),
        (0x482, '185f00', 'goto 04E4;'),
        (0x4D0, '1a5e007300', 'Var[94] = 115;'),
        (0x760, '1a13000600', 'VAR_TIMER_NEXT = 6;'),
    ], False)
    script(10, 'SC_0007', [(0, '9a65000400', 'Var[101] = VAR_ROOM;')], False)
    script(29, 'EN', [
        (0, '48310004000600330203000800 078e0100078f0100078d0101', ''),
        (0x19, '2ac8ff2ac9ff2acdff00', 'startScript(200,[],F);'),
    ])
    script(29, 'LS_0200', [
        (0, '8012a00080', 'breakHere();'),
        (5, '48650023001100', 'unless (Var[101] == 35) goto 001D;'),
        (0x0C, '9e01007a006a00ae810100', 'walkActorTo(VAR_EGO,122,106);'),
        (0x17, '0a1a017d01ff', 'startScript(26,[381]);'),
        (0x1D, '2e3c0000', 'delay(60);'),
        (0x21, '9c5e00', 'startSound(Var[94]);'),
        (0x24, '80fb000001004400000400f3ff', 'breakHere();'),
        (0x31, '078d01002d041d0104470169001250012aceff0ad2ff', 'setState(397,0);'),
        (0x47, '80fb000001007800000400f3ff', 'breakHere();'),
        (0x54, '078e0100078f010012a0002aceff', 'setState(398,0);'),
        (0x62, '18bfffa0', 'goto 0024;'),
    ])
    script(29, 'EX', [(0, 'bc5e0000', 'stopSound(Var[94]);')])
    script(35, 'EN', [
        (0x150, '4865001d001000', 'unless (Var[101] == 29) goto 0167;'),
        (0x157, '2e3c0000', 'delay(60);'),
        (0x15B, '0a1a01c401017d01ff18000000', 'startScript(26,[452,381]);'),
    ], False)
    script(29, 'OC_0381', [
        (0, '9b0000004f437d01000b0604006d0065003823012a000254000874000a78005a87000070756572746100', ''),
        (0x2A, '8f070000230040010200ff', 'unless (getState(VAR_ME) == 0) goto 0053;'),
        (0x35, '910100f7809101000a8080', 'animateCostume(VAR_EGO,247);'),
        (0x40, '0a19017d0101c401ff8091010003910100f4c000', 'startScript(25,[381,452]);'),
        (0x54, '8f070001190040010200ff9101000a808091010003', 'unless (getState(VAR_ME) == 1) goto 0073;'),
        (0x69, '0a1a017d0101c401ffc000', 'startScript(26,[381,452]);'),
        (0x74, '0a1fff00', 'startScript(31,[]);'),
        (0x78, '0f7d0101080024c40123ffffffff00', 'unless (getState(381) == 1) goto 0086;'),
        (0x87, '0f7d010008001ab50001001805001ab500020000', 'unless (getState(381) == 0) goto 0095;'),
    ])
    script(35, 'OC_0452', [
        (0, '910000004f43c401001b080400ee0058002123012a00023400083e000a42005a7d000070756572746100', ''),
        (0x2A, '6a1901c401017d01ff00', 'startScript(25,[452,381],F,R);'),
        (0x34, '6a1a01c401017d01ff00', 'startScript(26,[452,381],F,R);'),
        (0x3E, '0a1fff00', 'startScript(31,[]);'),
        (0x42, 'a8c58127009401000fad54656e676f20717565206c6c656761722061206c612069676c657369612100180e00',
         'unless (Bit[453]) goto 006E;'),
        (0x6E, '0fc401010800247d011dffffffff00', 'unless (getState(452) == 1) goto 007C;'),
        (0x7D, '0fc4010008001ab50001001805001ab500020000', 'unless (getState(452) == 0) goto 008B;'),
    ])
    script(10, 'SC_0025', [
        (0, '28004005009a004007008f0040005500', 'unless (!Local[0]) goto 000A;'),
        (0x10, '9d0040010600ff210040010200ff87004001a801400d00', 'unless (classOfIs(Local[0],[6])) goto 003A;'),
        (0x27, '9d0140010b00ff0400870140011c02c0182b00', 'unless (classOfIs(Local[1],[11])) goto 0034;'),
        (0x3A, 'd80f566179612e202045737461207075657274612070617265636520657374617220636572726164612e00a0', ''),
    ])
    script(10, 'SC_0026', [
        (0, '28004005009a004007008f0040011e0040010200ff87004000a801400d00', 'unless (!Local[0]) goto 000A;'),
        (0x1E, '9d0140010b00ff0400870140001c03c0a0', 'unless (classOfIs(Local[1],[11])) goto 002B;'),
    ])
    script(10, 'SC_0031', [
        (0, '28004005009a004007008f0040010900590200400000180600590100400000a0', 'unless (!Local[0]) goto 000A;'),
    ])
    print('Puerta 381/452, EN, LS 200, EX, SC 25/26/31 y música de SC 1 verificados.')


if __name__ == '__main__':
    main()
