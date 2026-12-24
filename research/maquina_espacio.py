"""Último print de OC 671. Control de dibujo, fin de guion y entrada de ratón."""
from struct import pack

from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_SP

from analizar import ROOT
from bloques import require
from reloj_mirador import DS, message_clock


def probe(face):
    cpu, records, run, word, _ = message_clock(draw=True)

    def put(addr, v):
        cpu.mem_write(DS+addr, pack('<H', v))

    def byte(addr):
        return cpu.mem_read(DS+addr, 1)[0]

    def dispatch(code, pc):
        cpu.mem_write(0x40000, code)
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)

    # Como en texto_actores.py, activar la superficie y omitir el aviso
    # de región sucia. Conservar ACAA, las escrituras VGA y AFBC al borrar.
    cpu.mem_map(0x50000, 0x30000)
    cpu.mem_write(0xacb2, b'\xeb\x27')
    cpu.mem_write(0xe4c6, b'\xcb')
    put(0x3b9c, 144)
    put(0x6f70, 0x5000)
    put(0x6f90, 0x6000)
    put(0x6f80, 0x7000)
    put(0x4ec2, 65535)
    cpu.mem_write(DS+0x3ba0, b'\1')
    cpu.mem_write(DS+0x4f78, bytes([59, 59]))
    for addr in (0x3950, 0x21dc, 0x30d2):
        put(addr, 268)
    put(0x742a, face)
    put(0x6f94+4*face, 0x4800)
    cpu.mem_write(0x48006, (ROOT/f'MONKEY/90{face}.LFL').read_bytes()[21:])
    run(0xa4e, 0xa54)
    background = bytes([254]) * (320*144)
    clear = bytes(40*144)
    cpu.mem_write(0x50006, background)
    cpu.mem_write(0x60006, clear)
    cpu.mem_write(0x70006, background)
    cpu.mem_write(DS+0x6000, b'\1')
    cpu.mem_write(DS+0x6053, b'\2')
    cpu.mem_write(DS+0x60b7, b'\1')
    put(0x60cc, 671)

    # Ejecutar la apertura y el cierre con las rutinas asignadas por SC 1.
    # SC 18 y SC 19 reciben el parámetro real de OC 671 y se cargan en
    # la tabla de guiones residentes para evitar accesos a disco.
    cpu.mem_write(DS+0x4e00, bytes([200]))
    put(0x44fa, 0xd000)
    put(0x2ecc, 0xd400)
    cpu.mem_write(DS+0xd000, bytes(800))
    for n, seg in ((18, 0x4400), (19, 0x4500)):
        put(0xd002+4*n, seg)
        cpu.mem_write(16*seg, records[10, f'SC_{n:04}'][2])
    for pc in (0x60a, 0x60f, 0x799):
        dispatch(records[10, 'SC_0001'][2][6:], pc)
    cpu.mem_write(DS+0x4fde, b'\1')
    cpu.mem_write(DS+0x622e, b'\1')
    require((word(0x7776), word(0x7778), word(0x7770)) == (18, 19, 4), 'controladores')
    obj = records[59, 'OC_0671'][2]
    cpu.mem_write(0x40000, obj)
    cpu.mem_write(DS+0x6f5a, pack('<HH', 0x42, 0x4000))
    put(0x2fce, 0xd800)
    put(0xd800+4*59, 0)
    put(0xd802+4*59, 0x4000)
    run(0x65b8, 0x6730)
    run(0x64fe, 0x8516)
    # Tras la llamada anidada, volver a detenerse en 652A por instrucción.
    cpu.ctl_flush_tb()
    require(word(0x6f5a) == 0x47 and word(0x6f5c) == 0x4000, 'retorno a OC 671')
    require(byte(0x4fde) == 0 and byte(0x622e) == 0, 'entrada bloqueada por SC 18')

    # Control positivo. El mismo actor 255 imprime una frase con tinta.
    dispatch(records[28, 'LS_0222'][2][7:], 0x1b)
    visible = len(background) - cpu.mem_read(0x50006, len(background)).count(254)
    require(visible > 0 and cpu.mem_read(0x60006, len(clear)) != clear, 'control VGA')
    require(obj[0xae:0xb4] == bytes.fromhex('14 ff 0f 20 00 00'), 'print de un espacio y fin')
    # Reanudar en endCutscene, sin reproducir las seis páginas.
    cpu.mem_write(0x40000, obj)
    cpu.mem_write(DS+0x6f5a, pack('<HH', 0xad, 0x4000))
    run(0x64fe, 0x856d)
    cpu.ctl_flush_tb()
    require(word(0x6f5a) == 0xae and word(0x6f5c) == 0x4000, 'retorno a 00AE')
    require(byte(0x4fde) == 1 and byte(0x622e) == 1, 'entrada restaurada por SC 19')
    run(0x64fe, 0x652a)
    require(word(0x6f5a) == 0xb3 and word(0x5978) == 63, 'contador del espacio')
    run(0x64fe, 0x652a)
    require(not byte(0x6053) and byte(0x6000) == 255, 'OC 671 terminó en el mismo ciclo')

    # Con el control habilitado tras endCutscene, entregar un clic en la
    # escena al gestor original. Detenerse justo al iniciar el guion de verbo.
    put(0x3eaa, 65)
    put(0x3d74, 160)
    put(0x21da, 0x8000)
    run(0xa8c0, 0x6bae)
    script = word(cpu.reg_read(UC_X86_REG_SP)+4)
    require((script, word(0x3d4c), word(0x3d4e), word(0x3d50)) == (4, 2, 0, 1), 'SC 4')
    for cycle in range(13):
        if cycle:
            cpu.reg_write(UC_X86_REG_DI, 6)
            run(0x423, 0x42f)
            run(0x434, 0x442)
        require(word(0x5978) == max(0, 63-6*cycle), 'reloj de mensaje')
        require(word(0x7736) == (255 if cycle == 0 else int(cycle <= 11)), 'Var[3]')
        run(0xa2cc, 0xa5c6)
        require(byte(0x4ddd) == int(cycle < 11), 'estado tras dibujar')
        require(cpu.mem_read(0x50006, len(background)) == background, ('pantalla', face, cycle))
        require(cpu.mem_read(0x60006, len(clear)) == clear, ('máscara', face, cycle))
    return visible


if __name__ == '__main__':
    counts = [probe(n) for n in range(1, 5)]
    print('OC 671. Píxeles de control', counts, 'tras 00AE ninguno. Reloj 63, fin a 33 pasos y clic inmediato.')
