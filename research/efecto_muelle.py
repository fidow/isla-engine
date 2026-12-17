"""Cotejo estático del efecto 80 del muelle en el ejecutable y en DISK02."""
from struct import unpack_from

from analizar import ROOT, unpack
from bloques import index_disks, require


def verify():
    folder = ROOT / 'MONKEY'
    image, meta = unpack((folder / 'MONKEY.EXE').read_bytes())
    records = index_disks(folder)
    h = bytes.fromhex

    def at(pc, pattern):
        data = h(pattern)
        require(image[pc:pc+len(data)] == data, ('MONKEY.EXE', hex(pc)))

    def call(pc, target):
        # Las llamadas cercanas suman el desplazamiento al IP de 16 bits.
        require(image[pc] == 0xe8 and
                (pc+3+unpack_from('<h', image, pc+1)[0]) & 0xffff == target,
                ('call', hex(pc), hex(target)))

    def script(name):
        disk, _, block = records[83, name]
        require(disk == 2, name)
        return block[6:]

    # La tabla de 256 punteros lejanos usa BX = opcode * 4.
    at(0x14b85, 'bf7b19')
    at(0x6526, 'ff9fa20b')
    ds = unpack_from('<H', image, 0x14b86)[0]*16
    entry = ds + 0xba2 + 4*0x5c
    require(entry+2 in meta['relocations'] and unpack_from('<HH', image, entry) == (0x8dd6,0),
            'despacho 5C')
    # 5C 03 lee un subcomando y luego una palabra inmediata (bit 80 apagado).
    at(0x8dd6, '56 90 0e e8fcd6 a29b72 251f00 eb28')
    call(0x8dd9, 0x64d8)
    at(0x8e0c, '2d0300 74d3 5e cb')
    at(0x8de4, 'b080 50 90 0e e8aae1 8bf0 0bf6 740a')
    call(0x8de9, 0x6f96)
    at(0x6f96, '55 8bec a09b72 844606 740f')
    call(0x6fb1, 0x64e4)
    at(0x64d8, 'c41e5a6f ff065a6f 268a07 cb c41e5a6f ff065a6f 268a07 8b1e5a6f ff065a6f 268a27 cb')
    # Palabra no nula: AL configura la entrada y AH la salida.
    at(0x8df2, 'a2164e 8ac4 a29b1f 5e cb')
    at(0x8dfc, 'a0734f 2ae4 50 90 0e')
    call(0x8e04, 0xe5ec)

    # Localización de EX y EN en el bloque RO. Los punteros saltan su cabecera.
    require(image[ds+0x527:ds+0x52d] == b'EX\0EN\0', 'etiquetas de sala')
    for pc, tag, dest in [(0x2f63,'2705','a37a4f 89167c4f'), (0x2f9e,'2a05','a37e4f 8916804f')]:
        at(pc, 'b8'+tag+' 50 0e')
        call(pc+5, 0x2ab4)
        at(pc+0x26, '050600 83d200 '+dest)
    at(0x3766, '57 56 8b3e6c77')
    at(0x377e, 'a17c4f 0b067a4f 7444')
    at(0x37a0, 'a17a4f 8b167c4f')
    call(0x37c5, 0x69c8)
    at(0x3700, 'a1804f 0b067e4f 7444')
    at(0x3722, 'a17e4f 8b16804f')
    call(0x3747, 0x69c8)

    # Cambio de sala: salida, captura de la próxima entrada, EX, EN y señal de dibujo.
    at(0x2cb2, 'a09b1f 2ae4 50 90 0e')
    call(0x2cba, 0xe62a)
    at(0x2cc0, 'a0164e a2734f')
    call(0x2d37, 0x3766)
    call(0x2dd2, 0x36e8)
    at(0x2dd5, 'c606af4f01')
    at(0x523, '803eaf4f00 7418 a0734f 2ae4 50 90 0e')
    call(0x532, 0xe5ec)
    at(0x535, '83c402 c606af4f00')
    # En la entrada, 0 y 81 omiten el barrido. En la salida, 81 tiene ruta propia.
    at(0xe5ec, '55 8bec 56 8b7606 0bf6 7428 81fe8100 7422')
    at(0xe608, '81fe8000 7506 0e')
    call(0xe60f, 0xeafe)
    at(0xe61f, 'c606584e01')
    at(0xe6f3, '807e0680 7509 0e')
    call(0xe6fa, 0xeafe)
    at(0xe702, '807e0681 7536')

    en, ex, fall = script('EN'), script('EX'), script('SC_0062')
    # El caso SC 1 se salta la asignación. SC 120 se comprueba después.
    require(en[0x1a:0x3d] == h('68000001 2800009800 5c038081 68000078 2800008b00 '
                              '48140101000600 0a3eff 187e00'), 'EN 83 y llamada a SC 62')
    require(ex == h('5c038181 00'), 'EX 83')
    # Ya ha situado al actor en 42, pero aún no ha cambiado la cámara de sala.
    require(fall[0x22c:] == h('ad01002a 81010096008200 9301000b0000ff 91010003 '
                             '910100fa 2d0900 c0 5c038181 d20100 a0'), 'SC 62 antes del agua')

    # Dos registros avanzan 8 y 13 veces. El índice es la palabra alta del
    # producto de la suma de 16 bits por (49+1), no el resto de dividir por 50.
    at(0xe9a, '83fe08 7d0d')
    at(0xeda, '83fe0d 7d0d')
    at(0xeec, '8b4606 40 99 52 50 a16455 03064c54 2bd2 52 50 9a687a550f 8bc2')
    at(0xf55*16+0x7a68, '55 8bec 8b4608 8b4e0c 0bc8 8b4e0a 7509 8b4606 f7e1 5d ca0800')
    # 40 fases en 3456. Una sola tabla de 50 filas en 2F12 y 50 intercambios.
    at(0xeafe, '55 8bec 83ec06 56 c746fc0000 b83100 50 90 0e')
    call(0xeb10, 0xe64)
    at(0xeb13, '83c402 8b5efc d1e3 89875634 ff46fc 837efc28 72e2')
    at(0xeb28, 'c746fc0000 8b46fc 8bd8 d1e3 8987122f ff46fc 837efc32 72ec')
    at(0xeb41, 'c746fc0000 b83100 50 90 0e')
    call(0xeb4c, 0xe64)
    at(0xeb4f, '83c402 8946fe 8b5efc d1e3 8b87122f 8946fa 8b76fe d1e6 '
               '8b84122f 8987122f 8b46fa 8984122f ff46fc 837efc32 72c8')
    # Por columna se consulta la fila y se avanza módulo 50 incluso fuera del alto.
    at(0xeb8c, '8b0e9c3b 890ebe34')
    at(0xebb3, 'c746fc0000 eb4f ff06c673 833ec67328 7341 8b1ec673 d1e3 8bb75634 '
               'd1e6 8a84122f 253f00 d1e0 d1e0 a3b64c 050400 a3564e '
               'ff875634 83bf563432 7506 c78756340000 a1be34 3906b64c 73bb 90 0e')
    call(0xec01, 0xeec6)
    at(0xec04, 'ebb4 ff46fc 837efc32 7309 c706c6730000 eba7 90 803ee82e00')
    at(0xef17, 'b82800 f726b64c 0306c673 0306ac4f b103 d3e0')
    print('5C 03 verificado. EN y EX de 83, captura previa a EX y restauración en SC 62.')
    print('Efecto 80: 40 fases, 50 intercambios en una tabla y 50 pasadas de bloques de 8 por 4.')


if __name__ == '__main__':
    verify()
