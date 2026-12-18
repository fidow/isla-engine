"""Ejecuta los bucles y las ramas de LS 200 en la copia de referencia."""
from struct import pack
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP
from reloj_mirador import message_clock, DS
from bloques import require

cpu, records, run, word, _ = message_clock()
script = records[83, 'LS_0200'][2][7:]
cpu.mem_write(0x40000, script)


def step(pc):
    cpu.mem_write(DS + 0x6f5a, pack('<HH', pc, 0x4000))
    run(0x64fe, 0x652a)
    return word(0x6f5a)


def select(value):
    cpu.mem_write(DS + 0x7730 + 193*2, pack('<H', value))


def state():
    return tuple(int.from_bytes(cpu.mem_read(DS+a, 4), 'little') for a in (0x544c, 0x5564))


run(0xe4a, 0xe62)
require(state() == (0xa943de35, 0x37a9ed27), 'semillas')
expected = iter([(0x43de35f7, 0x3da4f63e), (0xde35f788, 0x9ec7d1bb),
                 (0x35f788c4, 0xfa3768d2), (0xf788c4bc, 0xed1a4396)])
for start, destinations in [(0x76a, (0x7ed, 0x7a2, 0x7ed, 0x7a2)),
                            (0x9fb, (0xa5c, 0xa5c, 0xa5c, 0xa33))]:
    select(0)
    for _ in range(2):
        require(script[start:start+5] == bytes.fromhex('16 6400 01 80'), 'sorteo y cesión')
        require(step(start) == start+4 and state() == next(expected), 'sorteo')
        require(step(start+4) == start+5 and step(start+5) == start, 'bucle de espera')
    for index, target in enumerate(destinations):
        select(120+index)
        before = state()
        pc = step(start+5)
        for _ in range(6):
            if pc in destinations:
                break
            pc = step(pc)
        require(pc == target and state() == before, (start, index, pc))
        if start == 0x9fb:
            require(step(0x83d) == 0x83f and not word(0x4cbe), 'fin del salto de Stan')
            # Se omite la impresión y la espera. Ejecutar el salto de la réplica.
            if index == 3:
                require(step(0xa56) == 0xa82 and not word(0x4cbe), 'réplica sin salto')
            else:
                require(step(pc) == 0xa61 and word(0x4cbe) == 0xa5e, 'registro del salto')
                require(step(word(0x4cbe)) == 0xc23, 'destino del salto')
            require(step(0xc23) == 0xc25 and not word(0x4cbe), 'fin de la escena')
print('DOS confirmó los dos bucles, ocho respuestas y tres registros de salto')

# SC 14, turno 0. 6578 guarda una posición relativa a la base del guion.
# Reiniciar la ranura tras cada breakHere, igual que al reanudarla.
def resume(pc):
    cpu.mem_write(DS+0x6000, b'\0')
    return step(pc)


def check_delivery():
    code = records[10, 'SC_0014'][2][6:]
    require(code[0xf7:0xfe] == bytes.fromhex('d8 0f ff05 0140 00'), 'voz de Local[1]')
    cpu.mem_write(0x40000, code)
    cpu.mem_write(DS+0x7704, pack('<HH', 0, 0x4000))
    for value in range(120, 124):
        cpu.mem_write(DS+0x6242, pack('<H', value))
        for duration in (1, 3, 10, 60):
            select(0)
            cpu.mem_write(DS+0x7736, pack('<H', 1))
            for _ in range(duration):
                require(resume(0xfe) == word(0x6002) == 0xfe, 'voz todavía activa')
                require(not word(0x7730+193*2), 'entrega durante la voz')
            cpu.mem_write(DS+0x7736, pack('<H', 0))
            require(resume(0xfe) == 0x100, 'fin del mensaje')
            for pc in (0x100, 0x101):
                require(resume(pc) == word(0x6002) == pc+1, 'cesión de SC 14')
                require(cpu.mem_read(DS+0x6000, 1) == b'\xff', 'turno cedido')
                require(not word(0x7730+193*2), 'entrega durante la pausa')
            require(resume(0x102) == 0x105 and not word(0x7730+193*2), 'fin de voz 255')
            require(resume(0x105) == 0x10a and word(0x7730+193*2) == value, 'respuesta')
    print('SC 14 confirmó 16 entregas con dos cesiones después de la voz')


check_delivery()


def concurrent():
    cpu, records, run, word, _ = message_clock()
    def write(addr, value):
        cpu.mem_write(DS+addr, pack('<H', value))

    def load(c, addr, size, data):
        slot = c.mem_read(DS+0x6000, 1)[0]
        write(0x7704, 0)
        write(0x7706, 0x4000+slot*0x100)
        c.reg_write(UC_X86_REG_IP, 0x65a6)

    cpu.hook_add(UC_HOOK_CODE, load, begin=0x65b8, end=0x65b8)
    def install(i, number, code, pc):
        cpu.mem_write(DS+0x6052+i, b'\x02')
        cpu.mem_write(DS+0x60b6+i, b'\x02')
        write(0x60ca+2*i, number)
        cpu.mem_write(0x40000+i*4096, code)
        write(0x6002+4*i, pc)
        write(0x6004+4*i, 0)

    for menu, voice in [(1, 2), (2, 1)]:
        for start in (0x76a, 0x9fb):
            cpu.mem_write(DS+0x6052, bytes(20))
            write(0x7730+193*2, 0)
            write(0x7736, 0)
            write(0x6242+34*voice, 123)
            # Acotar los fragmentos con breakHere después de escribir y leer Var[193].
            install(voice, 14, records[10, 'SC_0014'][2][6:6+0x10a]+b'\x80'*8, 0xfe)
            install(menu, 200, script[:start+10]+b'\x80'*8, start)
            for cycle in range(4):
                run(0x649c, 0x64d7)
                require(word(0x7730+193*2) == (123 if cycle >= 2 else 0), 'escritura')
                if word(0x6002+4*menu) == start+11:
                    break
                require(word(0x6002+4*menu) == start+5, 'espera del menú')
            require(cycle == (3 if menu < voice else 2) and word(0x6002+4*menu) == start+11,
                    ('lectura', menu, voice, cycle))
    print('LS 200 lee en el ciclo 2 o 3 según el orden de las ranuras')


concurrent()
