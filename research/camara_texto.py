"""Contrasta el inicio y la retirada del texto durante el seguimiento de cámara."""
import subprocess
import sys
from struct import pack

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_CS, UC_X86_REG_IP, UC_X86_REG_SP

from reloj_mirador import DS, message_clock, require


def samples():
    cpu, _, run, read, _ = message_clock()

    def w(address, value):
        cpu.mem_write(DS + address, pack('<H', value & 65535))

    def byte(address, value):
        cpu.mem_write(DS + address, bytes([value]))

    # Parar en la primera instrucción que prepara la posición de las letras.
    cpu.hook_add(UC_HOOK_CODE, lambda uc, *_: uc.emu_stop(), begin=0xa309, end=0xa309)
    run(0x981, 0x98d)
    byte(0x4e5f, 2)
    byte(0x4ecf, 1)
    w(0x7764, 0)
    w(0x7766, 0)
    w(0x7752, 160)
    w(0x7762, 255)
    w(0x4ec2, -1)  # Sin rectángulo real que restaurar.
    for width in (344, 496, 1008):
        w(0x4f74, width // 8)
        w(0x7754, width - 160)
        for start in range(0, width - 319, 8):
            for x in sorted({0, start+79, start+80, start+247, start+248, width-1}):
                left = start
                w(0x21dc, start+160)
                w(0x3950, start+160)
                w(0x394a, start//8)
                w(0x3d1c, x)
                byte(0x728c, 0)
                for cycle in range(90):
                    w(0x30d2, read(0x21dc))
                    run(0x1570, 0x16fe)
                    left = read(0x394a)*8
                    # A2CC devuelve el control por A5C6 si la página debe esperar.
                    byte(0x4ddd, 255)
                    cpu.reg_write(UC_X86_REG_CS, 0)
                    cpu.reg_write(UC_X86_REG_SP, 0xf000)
                    cpu.emu_start(0xa2cc, 0xa5c6, count=100)
                    pc = cpu.reg_read(UC_X86_REG_IP)
                    require(pc in (0xa309, 0xa5c6), hex(pc))
                    # 4442 decide si borra una página existente. El mismo
                    # cambio de franja debe respetar un mensaje aún sin tinta.
                    for ink in (0, 1):
                        byte(0x6f58, ink)
                        byte(0x4ddd, 255)
                        w(0x5978, 84 if ink else 0)
                        run(0x4442, 0x4458)
                        cancelled = read(0x4ddd) % 256 == 0
                        require(read(0x5978) == (84 if ink and not cancelled else 0), 'reloj')
                        require(not cancelled or ink, 'página pendiente')
                    yield (width, start, x, cycle), (left, int(pc == 0xa309), int(cancelled))
                    if pc == 0xa309:
                        break
                else:
                    raise ValueError((width, start, x, left))


if __name__ == '__main__':
    cases = list(samples())
    data = ''.join('%d %d %d %d\n' % inputs for inputs, _ in cases)
    rows = subprocess.check_output([sys.argv[1], '--texto'], input=data, text=True).splitlines()
    for (inputs, expected), row in zip(cases, rows, strict=True):
        require(tuple(map(int, row.split())) == expected, (inputs, expected, row))
    print(len(rows), 'ciclos de cámara y texto verificados')
