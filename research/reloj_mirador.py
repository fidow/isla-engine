"""Mide el contador DOS de las 25 páginas habladas de sala 38, LS 203.

Se ejecutan el ajuste de línea, la lectura del texto y el reloj. Se omite
únicamente el trazado de cada glifo. La cámara está centrada en 160.
"""
import argparse
import subprocess
from pathlib import Path
from struct import pack, unpack_from
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_BP, UC_X86_REG_CS, UC_X86_REG_DI,
                              UC_X86_REG_DS, UC_X86_REG_IP, UC_X86_REG_SI,
                              UC_X86_REG_SP, UC_X86_REG_SS)
from analizar import ROOT, unpack
from bloques import index_disks, require

DS = 0x197b0


def pages(code):
    # Las llamadas printEgo y print(2) terminan con 00 y esperan un mensaje.
    for pc in (0x46, 0x8c, 0xbe, 0xd9, 0xf8, 0x11e, 0x174, 0x1e0, 0x22c, 0x255, 0x296, 0x2a9):
        prefix = b'\xd8\x0f' if code[pc] == 0xd8 else b'\x14\x02\x0f'
        require(code.startswith(prefix, pc), ('voz', hex(pc)))
        start = pc + len(prefix)
        end = code.index(0, start)
        require(code[end+1:end+3] == b'\xae\x02', ('espera', hex(pc)))
        for text in code[start:end].split(b'\xff\x03'):
            require(text and not set(text).intersection({0xfe, 0xff, 13}), ('texto', hex(pc)))
            x = 107 if prefix[0] == 0x14 else 154 if pc < 0x255 else 244
            yield x, start, text, b'\0' if start + len(text) == end else b'\xff\x03'
            start += len(text) + 2


def message_clock(draw=False, face=1):
    image, meta = unpack((ROOT / 'MONKEY/MONKEY.EXE').read_bytes())
    records = index_disks(ROOT / 'MONKEY')
    require(meta['entry'] == 0x14b78 and unpack_from('<H', image, 0x14b86)[0]*16 == DS, 'DS')
    cpu = Uc(UC_ARCH_X86, UC_MODE_16)
    cpu.mem_map(0, 0x50000)
    cpu.mem_write(0, image)
    cpu.reg_write(UC_X86_REG_DS, DS >> 4)
    cpu.reg_write(UC_X86_REG_SS, DS >> 4)

    def run(start, end):
        cpu.reg_write(UC_X86_REG_CS, 0)
        cpu.reg_write(UC_X86_REG_BP, 0xf100)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.emu_start(start, end, count=500000 if draw else 50000)
        require(cpu.reg_read(UC_X86_REG_IP) == end, (hex(start), hex(cpu.reg_read(UC_X86_REG_IP))))

    def word(address):
        return int.from_bytes(cpu.mem_read(DS + address, 2), 'little')

    run(0x8bf, 0x8cb)
    require((word(0x4f3a), word(0x777a)) == (60, 4), 'valores iniciales')
    script = records[10, 'SC_0001'][2][6:]
    cpu.mem_write(0x40000, script)
    cpu.mem_write(DS + 0x6f5a, pack('<HH', 0x655, 0x4000))
    for pc in (0x65a, 0x665):
        run(0x64fe, 0x652a)
        require(word(0x6f5a) == pc, ('SC 1', pc))
    require(word(0x7730 + 2*114) == 6 and word(0x777a) == 3, 'VAR_CHARINC')
    require(script[0x760:0x765] == bytes.fromhex('1a13000600'), 'VAR_TIMER_NEXT')

    # Las sondas de los verbos y las del diálogo usan distintos juegos de
    # caracteres. fuentes_muelle.py ejecuta la selección desde SC 1 y SC 22.
    font = (ROOT / f'MONKEY/90{face}.LFL').read_bytes()
    cpu.mem_write(DS + 0x6f92 + 4*face, pack('<HH', 0, 0x4800))
    cpu.mem_write(0x48006, font[21:])
    cpu.mem_write(DS + 0x563f, bytes([face]))
    if face == 2:
        cpu.mem_write(DS + 0x2f01, font[6:21])
    # Valores por defecto y print(255) de SC 7, guion de salida de SC 1.
    cpu.reg_write(UC_X86_REG_SI, 0)
    run(0x9fd, 0xa29)
    cpu.mem_write(0x40000, records[10, 'SC_0007'][2][6:])
    cpu.mem_write(DS + 0x6f5a, pack('<HH', 0xa, 0x4000))
    run(0x64fe, 0x652a)
    require(word(0x6f5a) == 0x16, 'SC 7')
    require((word(0x5550), word(0x5cc8), word(0x21e0)) == (319, 1, 1),
            ('formato', word(0x5550), word(0x5cc8), word(0x21e0)))
    cpu.mem_write(DS + 0x4ed4, b'\1')
    cpu.mem_write(DS + 0x44d4, pack('<H', word(0x5550)))
    glyphs = bytearray()

    def skip_drawing(cpu, address, size, user):
        glyphs.append(cpu.reg_read(UC_X86_REG_SI))
        cpu.reg_write(UC_X86_REG_IP, 0x65a6)

    require(image[0x65a6] == 0xcb, 'retf')
    if not draw:
        cpu.hook_add(UC_HOOK_CODE, skip_drawing, begin=0xacaa, end=0xacaa)
    return cpu, records, run, word, glyphs


def verify():
    cpu, records, run, word, glyphs = message_clock(face=2)
    results = []
    expected = []
    for x, pc, text, stop in pages(records[38, 'LS_0203'][2][7:]):
        glyphs.clear()
        cpu.mem_write(DS + 0x5108, pack('<H', x))
        run(0xa353, 0xa36e)
        require(word(0x5108) == min(x, 240), 'centro')
        cpu.mem_write(DS + 0x3e92, pack('<H', word(0x5108)))
        cpu.mem_write(DS + 0x3246, b'\1')
        cpu.mem_write(DS + 0x6156, b'\0')
        cpu.mem_write(DS + 0x2fd2, text + stop + b'\0')
        run(0xa422, 0xa4f2)
        wrapped = bytes(cpu.mem_read(DS + 0x2fd2, len(text)))
        require(wrapped.replace(b'\r', b' ') == text, ('ajuste', pc))
        require(glyphs == wrapped.replace(b'\r', b''), ('glifos', pc))
        timer = word(0x5978)
        require(timer == 60 + 3*len(glyphs), ('contador', pc, timer))
        # Resta saturada de seis unidades. También verificar el siguiente
        # ciclo para distinguir el valor cero de un desbordamiento.
        cycles = (timer + 5)//6
        for step in range(1, cycles + 2):
            cpu.reg_write(UC_X86_REG_DI, 6)
            run(0x423, 0x42f)
            require(word(0x5978) == max(timer - 6*step, 0), ('reloj', pc, step))
        expected.append((len(results)+1, cycles*3, *map(len, wrapped.split(b'\r'))))
        results.append((len(text), len(glyphs), timer, cycles))
        print(f'{pc:04X} {len(text):2} bytes {len(glyphs):2} glifos {timer:3} unidades {cycles:2} ciclos')
    require(len(results) == 25, 'páginas')
    print('25 páginas verificadas. Con saltos automáticos:', sum(n != g for n, g, _, _ in results))
    print('Ciclos hasta cero:', sum(c for _, _, _, c in results))
    return expected


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--motor', type=Path, help='Ejecutable de prueba del mirador')
    args = parser.parse_args()
    expected = verify()
    if args.motor:
        output = subprocess.check_output([str(args.motor.resolve()), '--tiempos'], text=True)
        measured = [tuple(map(int, row.split())) for row in output.splitlines() if 'pages' not in row]
        require(measured == expected, ('pasos a 30 Hz', measured, expected))
        print('Coinciden los 25 contadores y los saltos de línea con el motor C++.')
