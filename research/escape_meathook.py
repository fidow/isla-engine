"""Contrasta Escape antes, durante y después de la anulación de LS 205."""
from struct import pack
from unicorn.x86_const import UC_X86_REG_AX
from bloques import require
from reloj_mirador import DS, message_clock


def verify():
    cpu, records, run, word, _ = message_clock()
    code = records[37, 'LS_0205'][2][7:]

    def step(pc):
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        return word(0x6f5a)

    def escape(active):
        cpu.reg_write(UC_X86_REG_AX, 27)
        run(0x11aa, 0x1202 if active else 0x1236)
        require(word(0x773a) == int(active), 'VAR_OVERRIDE')

    cpu.mem_write(0x40000, records[10, 'SC_0001'][2][6:])
    require(step(0x41) == 0x46 and word(0x7760) == 27, 'tecla de SC 1')
    cpu.mem_write(0x40000, code)
    # Una escena activa y LS 205 en la ranura 2, sin cargar la sala.
    cpu.mem_write(DS+0x32d2, bytes([1]))
    cpu.mem_write(DS+0x6000, bytes([2]))
    cpu.mem_write(DS+0x7704, pack('<HH', 0, 0x4000))
    run(0x84cc, 0x84f3)
    require(code[0x74:0x78] == bytes.fromhex('ae 02 58 01'), 'espera y salto')
    require(code[0x4f4:0x4f8] == bytes.fromhex('80 80 58 00'), 'dos ciclos y fin')
    escape(False)
    require(step(0x76) == 0x7b and word(0x4cc2) == 0x78, 'inicio')
    snapshot = cpu.mem_read(DS, 0x9000)
    for skip in (False, True):
        cpu.mem_write(DS, bytes(snapshot))
        if skip:
            escape(True)
            require(word(0x600a) == 0x78 and step(0x78) == 0x4f6, 'destino')
            require(cpu.mem_read(DS+0x6054, 1) == bytes([2]), 'reanudar LS 205')
        require(step(0x4f6) == 0x4f8, 'fin')
        escape(False)
        for pc, bit in ((0x4f8, 88), (0x4fd, 517), (0x502, 132)):
            address = DS+0x4d44+bit//8
            mask = 1 << (bit % 8)
            require(not cpu.mem_read(address, 1)[0] & mask, ('antes', bit))
            require(step(pc) == pc+5 and cpu.mem_read(address, 1)[0] & mask, ('después', bit))
    require(code[0x507:] == bytes.fromhex('c0 24 5402 30 ffff ffff a0'), 'salida por 596')
    print('OK Escape en LS 205, bits 88, 517 y 132 con y sin salto, salida a la sala 48')


if __name__ == '__main__':
    verify()
