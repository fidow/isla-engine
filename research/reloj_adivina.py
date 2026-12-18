"""Reloj compartido de la adivina y las opciones de respuesta de la sala 29."""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from bloques import require
from reloj_mirador import DS, message_clock


def trace(menu):
    cpu, records, run, word, _ = message_clock()

    def write(addr, value):
        cpu.mem_write(DS+addr, pack('<H', value))

    def load(machine, address, size, data):
        slot = machine.mem_read(DS+0x6000, 1)[0]
        write(0x7704, 0)
        write(0x7706, 0x4000 + 0x200*slot)
        machine.reg_write(UC_X86_REG_IP, 0x65a6)

    run(0xe4a, 0xe62)
    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.mem_write(DS+0x6052, bytes(20))
    for slot, number, start in ((1, 202, 0), (2, 210, menu)):
        code = records[29, f'LS_{number:04}'][2][7:]
        cpu.mem_write(0x40000+8192*slot, code)
        cpu.mem_write(DS+0x6052+slot, b'\x02')
        cpu.mem_write(DS+0x60b6+slot, b'\x02')
        write(0x60ca+2*slot, number)
        write(0x6002+4*slot, start)
        write(0x6004+4*slot, 0)
        cpu.mem_write(DS+0x6066+4*slot, bytes(4))
    write(0x7730+193*2, 0)
    write(0x7756, 6)
    for cycle in range(104):
        if cycle:
            write(0x2ed0, 24)
            run(0x3e8, 0x423)
        run(0x649c, 0x64d7)
        state = tuple(int.from_bytes(cpu.mem_read(DS+a, 4), 'little') for a in (0x544c, 0x5564))
        yield cycle, word(0x6006), word(0x600a), word(0x606a), state


def verify():
    expected = {0: (3728078728, 2663895483), 50: (3204830099, 1693390681),
                51: (3549659676, 1701415375), 102: (308203850, 1257739557)}
    reference = None
    for menu in (0x02ea, 0x0452, 0x077b, 0x0d4d):
        states = []
        for cycle, idle, waiting, timer, state in trace(menu):
            require(waiting == menu+5, (cycle, menu, waiting))
            require(idle == (0x26 if cycle//51 % 2 else 0x13), (cycle, idle))
            require(timer == 300-6*(cycle % 51), (cycle, timer))
            if cycle in expected:
                require(state == expected[cycle], (cycle, state))
            states.append(state)
        if reference is not None:
            require(states == reference, menu)
        reference = states
    print('LS 202 y 210, cuatro menús de 104 ciclos, cambios de postura en 51 y 102')


if __name__ == '__main__':
    verify()
