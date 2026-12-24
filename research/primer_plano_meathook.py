"""Primer plano de Guybrush en la sala 50, SC 49 y LS 200."""
import subprocess
import sys
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP, UC_X86_REG_AX
from bloques import require
from ranuras_casa import measure
from reloj_mirador import DS, message_clock


def trace(parent, child):
    cpu, records, run, word, _ = message_clock()

    def write(addr, value):
        cpu.mem_write(DS+addr, pack('<H', value))

    def load(machine, address, size, data):
        slot = machine.mem_read(DS+0x6000, 1)[0]
        write(0x7704, 0)
        write(0x7706, 0x4000 + 0x200*slot)
        machine.reg_write(UC_X86_REG_IP, 0x65a6)

    def sound(machine, address, size, data):
        sounds.append((cycle, machine.reg_read(UC_X86_REG_AX)))
        machine.reg_write(UC_X86_REG_IP, 0x8147)

    def dispatch(machine, address, size, data):
        pc = word(0x6f5a)-1
        if pc == 0x9a:
            exits.append(cycle)
            machine.reg_write(UC_X86_REG_IP, 0x64d7)
        elif pc == 0xf:
            frames.append((cycle, word(0x6240+34*child)))
        elif pc == 0x26:
            frames.append((cycle, int.from_bytes(machine.mem_read(0x40000+8192*child+pc+1, 2), 'little')))

    frames, sounds, exits = [], [], []
    for addr in (0x78c8, 0x8570):
        cpu.hook_add(UC_HOOK_CODE, dispatch, begin=addr, end=addr)
    cpu.hook_add(UC_HOOK_CODE, sound, begin=0x813f, end=0x813f)
    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    cpu.mem_write(DS+0x6052, bytes(20))
    for slot, number, start in ((parent, 49, 0x92), (child, 200, 0)):
        code = records[37, 'SC_0049'][2][6:] if number == 49 else records[50, 'LS_0200'][2][7:]
        cpu.mem_write(0x40000+8192*slot, code)
        cpu.mem_write(DS+0x6052+slot, b'\x02')
        cpu.mem_write(DS+0x60b6+slot, b'\x02')
        write(0x60ca+2*slot, number)
        write(0x6002+4*slot, start)
        write(0x6004+4*slot, 0)
        cpu.mem_write(DS+0x6066+4*slot, bytes(4))
    write(0x7730+105*2, 0)
    write(0x7756, 6)
    for cycle in range(60):
        if cycle:
            write(0x2ed0, 24)
            run(0x3e8, 0x423)
        run(0x649c, 0x64d7)
        if exits:
            break
    return frames, sounds, exits


def escape():
    cpu, records, run, word, _ = message_clock()
    script = records[37, 'SC_0049'][2][6:]
    cpu.mem_write(0x40000, script)
    cpu.mem_write(DS+0x7704, pack('<HH', 0, 0x4000))
    cpu.mem_write(DS+0x7760, pack('<H', 27))
    cpu.mem_write(DS+0x32d2, bytes([1]))
    cpu.mem_write(DS+0x6000, bytes([2]))

    def step(pc):
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        return word(0x6f5a)

    run(0x84cc, 0x84f3)
    require(step(0x27) == 0x2c and step(0x2c) == 0x31, 'primera apertura')
    require(step(0x31) == 0x36 and word(0x4cc2) == 0x33, 'destino de Escape')
    cpu.reg_write(UC_X86_REG_AX, 27)
    run(0x11aa, 0x1202)
    require(step(word(0x600a)) == 0x9a and step(0x9a) == 0x9c, 'fin del salto')
    require(step(0x27) == 0xab and not word(0x4cc2), 'segunda apertura')


def verify(exe):
    escape()
    normal, alternate = measure()
    for (parent, child), end in ((normal, 47), (alternate, 48)):
        frames, sounds, exits = trace(parent, child)
        require(frames == [(5, 607), (7, 608), (9, 609), (11, 610), (13, 611), (26, 612)], frames)
        require(exits == [end] and sounds == [(t, 7) for t in range(end)], (exits, sounds))
        if (parent, child) == normal:
            rows = subprocess.check_output([exe, '--primer-plano'], text=True).splitlines()
            require(len(rows) == 3*end, len(rows))
            for tick, row in enumerate(rows):
                image = max((n for t, n in frames if 3*t <= tick), default=0)
                hit = any(3*t == tick for t, _ in sounds)
                require(tuple(map(int, row.split())) == (tick, image, hit), (tick, row))
    print('OK 141 pasos, seis imágenes, 47 peticiones de sonido y Escape en SC 49')


if __name__ == '__main__':
    verify(sys.argv[1])
