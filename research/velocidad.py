"""Ensayo DOS de + y - antes de dibujar el indicador de velocidad de texto."""
from struct import pack, unpack_from

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_IP,
                              UC_X86_REG_SP, UC_X86_REG_SS)

from analizar import ROOT, unpack
from bloques import require

DS = 0x197b0
LABEL = b'Text Speed   Slow  xxxxxxxxxx  Fast\0'


def verify():
    image, meta = unpack((ROOT / 'MONKEY/MONKEY.EXE').read_bytes())
    require(meta['entry'] == 0x14b78 and unpack_from('<H', image, 0x14b86)[0]*16 == DS, 'DS')
    require(image[DS+0x2ce:DS+0x2ce+len(LABEL)] == LABEL, 'etiqueta original')
    require(0x2ce + LABEL.index(b'x'*10) == 0x2e1, 'inicio de la barra')
    # Tras colocar el marcador se pasa la cadena completa a 12A0 con 9 y 90.
    # No se ejecutan el dibujo ni la espera del aviso.
    require(image[0x111b:0x112b] == bytes.fromhex('b8ce02 50 b80900 50 b85a00 50 0e e87501'),
            'llamada del aviso')
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 0x50000)
    cpu.mem_write(0, image)
    cpu.reg_write(UC_X86_REG_DS, DS >> 4)
    cpu.reg_write(UC_X86_REG_SS, DS >> 4)
    cpu.reg_write(UC_X86_REG_SP, 0xe000)
    cpu.mem_write(DS + 0x3952, b'\0')

    def word(address):
        return int.from_bytes(cpu.mem_read(DS + address, 2), 'little')

    cases = 0
    for level in range(10):
        # VAR_CHARINC es el coste por glifo. La escala visible va al revés.
        for key, step in (('+', 1), ('-', -1)):
            expected = min(9, max(0, level + step))
            bar = b'\x0b'*expected + b'\x0c' + b'\x0b'*(9-expected)
            for timer in (0, 219):
                cpu.mem_write(DS + 0x3d70, pack('<H', ord(key)))
                cpu.mem_write(DS + 0x777a, pack('<H', 9-level))
                cpu.mem_write(DS + 0x5978, pack('<H', timer))
                cpu.mem_write(DS + 0x2ce, LABEL)
                cpu.reg_write(UC_X86_REG_CS, 0)
                cpu.emu_start(0xfc7, 0x111b, count=200)
                case = (level, key, timer)
                require(cpu.reg_read(UC_X86_REG_IP) == 0x111b, ('fin', case))
                require(word(0x777a) == 9-expected, ('VAR_CHARINC', case))
                require(word(0x5978) == timer, ('contador actual', case))
                require(cpu.mem_read(DS + 0x2ce, len(LABEL)) == LABEL.replace(b'x'*10, bar),
                        ('barra y etiqueta', case))
                cases += 1
    print(cases, 'casos verificados. Nivel visible 0..9, VAR_CHARINC 9..0.')
    print('DS:5978 intacto. DS:02CE', LABEL[:-1].decode('ascii'))
    print('DS:02E1..02EA contiene 0B y un marcador 0C en 02EA - VAR_CHARINC.')


if __name__ == '__main__':
    verify()
