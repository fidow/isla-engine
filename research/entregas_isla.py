"""Ejecuta decisiones de los discos 5, 7 y 8 con los estados descritos en fidelidad/isla.md."""
import json
from struct import pack
import subprocess
import sys
from bloques import children
from reloj_isla import Clock
from reloj_mirador import ROOT, DS, message_clock, require


def main():
    cpu, records, run, word, _ = message_clock()
    lines = json.loads((ROOT/'game/dialogues/playa.json').read_bytes())
    directory = next(b for _, kind, b in children((ROOT/'MONKEY/000.LFL').read_bytes(), 0) if kind == b'0O')
    checks = pages = 0

    def load(room, name):
        raw = records[room, name][2][{'SC':6, 'EN':6, 'LS':7, 'OC':0}[name[:2]]:]
        cpu.mem_write(0x40000, raw)
        return raw

    def item(n):
        cpu.mem_write(DS+0x6240, pack('<H', n))  # Local[0] de la ranura 0.

    def bit(n, value):
        offset = 0x4d44+n//8
        mask = 1 << (n % 8)
        cpu.mem_write(DS+offset, bytes([(word(offset) & 255 & ~mask) | value*mask]))

    def jump(pc, expected):
        nonlocal checks
        cpu.mem_write(DS+0x6f5a, pack('<HH', pc, 0x4000))
        run(0x64fe, 0x652a)
        require(word(0x6f5a) == expected, ('destino', hex(pc), hex(word(0x6f5a)), hex(expected)))
        checks += 1

    def text(script, pc, actor, key, catalog=lines):
        nonlocal pages
        prefix = bytes([0x14, actor, 0x0f]) if actor else b'\xd8\x0f'
        require(script.startswith(prefix, pc), ('actor', key))
        raw = script[pc+len(prefix):script.index(0, pc+len(prefix))]
        values = [part.decode('cp850') for part in raw.split(b'\xff\x03')]
        require(values == catalog[key], (key, values, catalog[key]))
        pages += len(values)

    # La clase 134 del catalejo se lee de 0O. OC 843 la quita al abrirlo.
    scope = directory[8+4*843:11+4*843]
    require(int.from_bytes(scope, 'little') == 0x8060, scope)
    cpu.mem_write(DS+0x2c6b, scope)
    herman = load(20, 'SC_0093')
    tests = [(321, 0x23, 0x2a), (843, 0x107, 0x10e), (409, 0x183, 0x18a),
             (497, 0x1f9, 0x200), (292, 0x228, 0x22f), (253, 0x273, 0x27a)]
    for obj in [n for n, _, _ in tests]+[859]:
        item(obj)
        for (n, pc, yes), no in zip(tests, [k[1] for k in tests[1:]]+[0x2c0]):
            jump(pc, yes if n == obj else no)
            if n == obj:
                break
    jump(0x10e, 0x117)
    load(80, 'OC_0843')
    jump(0x36, 0x3f)
    jump(0x66, 0x70)
    jump(0x36, 0x73)
    load(20, 'SC_0093')
    item(843)
    jump(0x107, 0x10e)
    jump(0x10e, 0x15a)
    for pc, key in [(0x119, 'Scope'), (0x15a, 'Other'), (0x200, 'Money'), (0x22f, 'Notes'),
                    (0x27a, 'Oars'), (0x2c0, 'Other')]:
        text(herman, pc, 7, 'hermanGift'+key)
    for pc, obj in ((0x33, 321), (0x199, 409)):
        require(herman[pc:pc+4] == pack('<BHB', 0x29, obj, 0), ('cesión', obj))

    gift = load(25, 'LS_0203')
    item(277)
    bit(97, 1)
    jump(0x11, 0x16)
    jump(0x29, 0x36)
    jump(0x36, 0x3d)
    for state in range(16):
        cpu.mem_write(DS+0x456a+156, bytes([(state << 4) | 15]))
        jump(0x3d, 0x43 if state == 1 else 0x7a)
    require(gift[0x43:0x47] == pack('<BHB', 0x29, 277, 0), 'propiedad de 277')
    text(gift, 0x47, 5, 'villageTakeKey')
    text(gift, 0x7a, 5, 'villageKeepKey')
    # La rama existe si se inyecta el 391. Antes de llegar a la isla ya se cocinó.
    bit(97, 0)
    item(391)
    for pc, target in [(0x11, 0x19a), (0x19a, 0x1a7), (0x1a7, 0x1e6), (0x1e6, 0x1ed)]:
        jump(pc, target)
    require(gift[0x1ed:0x243].count(b'\xff\x03') == 1, 'dos páginas de 391')
    pot = load(14, 'OC_0176')
    jump(0x23a, 0x241)
    jump(0x241, 0x246)
    require(pot[0x27a:0x27e] == pack('<BHB', 0x29, 391, 14), 'cesión de 391')
    for n in range(427, 435):
        bit(n, 1)
    for consumed in (0, 1):
        bit(433, consumed)
        jump(0x44d, 0x470)
        require(word(0x7730+259*2) == 7+consumed, 'suma de ingredientes')
        jump(0x470, 0x477 if consumed else 0x47a)

    hosts = load(25, 'OC_0972')
    require(hosts[19:29] == bytes.fromhex('5027005a2e00ff2f0000'), 'tabla de 972')
    text(hosts, 0x2f, 0, 'villageWaiting')
    lock = load(25, 'SC_0102')
    for visits in range(6):
        cpu.mem_write(DS+0x7730+178*2, pack('<H', visits))
        jump(0x131, 0x138 if visits < 4 else 0x1c1)
        if visits < 4:
            jump(0x160, 0x16b)
            require(word(0x7730+100*2) == 304+visits, 'cerrojo')
    text(lock, 0x184, 5, 'villageLocked')

    head = load(25, 'OC_0311')
    require(head[19:44] == bytes.fromhex('014600027f0006880007880008b70009c6000dd3015a400000'), 'tabla de 311')
    for equipped in (0, 1):
        bit(426, equipped)
        jump(0x46, 0x51 if equipped else 0x4b)
        jump(0x7f, 0x84 if equipped else 0x87)
    text(head, 0x51, 0, 'navigatorOpen')
    text(head, 0x88, 0, 'navigatorPush')
    # SC 4, clic en una casilla de inventario. Ir a termina sin activar OC 311.
    load(10, 'SC_0004')
    cpu.mem_write(DS+0x7730+107*2, pack('<HHHH', 10, 0, 0, 0))
    jump(0x339, 0x36c)
    # Dar [311] sin destinatario mantiene la preposición y espera otro clic.
    cpu.mem_write(DS+0x7730+107*2, pack('<HHHH', 3, 311, 0, 0))
    for pc, target in [(0x339, 0x340), (0x3d5, 0x3dc), (0x3dc, 0x3e1), (0x3e1, 0x3e6),
                       (0x41b, 0x420), (0x420, 0x42b), (0x42b, 0x4a4)]:
        jump(pc, target)
    require(word(0x7730+2*110) == 132, 'Dar a')
    # Sin entrada específica en OC 311 se prueba la respuesta común de SC 3.
    fallback = load(10, 'SC_0003')
    for verb in (11, 4, 5):
        item(verb)
        jump(0xcd, 0xd4 if verb == 11 else 0xed)
        if verb != 11:
            jump(0xed, 0x10e)
    replies = json.loads((ROOT/'game/dialogues/respuestas.json').read_bytes())
    text(fallback, 0xd4, 0, 'take', replies)
    text(fallback, 0x10e, 0, 'other', replies)

    crack = load(18, 'EN')
    require(crack[0x10:0x19] == bytes.fromhex('930100014f040802ff'), 'traje 79')
    deck = load(77, 'SC_0069')
    require(deck[:6] == bytes.fromhex('9301000133ff'), 'traje 51')
    draw = load(25, 'SC_0107')
    for suit in (1, 79, 51):
        cpu.mem_write(DS+0x7730, pack('<H', suit))  # Resultado de getActorCostume.
        jump(5, 0x2a if suit == 1 else 0xc)
    bit(357, 1)
    bit(555, 0)
    for pc, target in [(0x83, 0x88), (0x88, 0x8d), (0x83, 0xfe),
                       (0xa4, 0xa9), (0xa9, 0xae), (0xa4, 0xfe)]:
        jump(pc, target)
    text(draw, 0xc, 0, 'navigatorUnavailable')
    text(draw, 0xae, 0, 'navigatorCollar')
    fort = load(80, 'EN')
    bit(541, 0)
    jump(0x98, 0x9d)
    jump(0x9d, 0xa2)
    require(fort[0xa2] == 0x80, 'cesión antes del aviso')
    jump(0x98, 0xba)
    text(fort, 0xa3, 0, 'fortPath')

    clock = Clock()
    pauses = [clock.measure(*case) for case in [(20, 93, 0x16, 2), (20, 93, 0x1c, 2),
              (20, 93, 0x193, 2), (25, 203, 0xb, 2), (25, 203, 0x27, 2),
              (25, 102, 0x116, 2), (25, 102, 0x12c, 5), (25, 102, 0x17d, 7), (25, 102, 0x1a8, 20)]]
    require(pauses == [6, 6, 6, 6, 6, 6, 15, 21, 60], pauses)
    print('DOS', checks, 'instrucciones y', len(pauses), 'esperas en pasos de 30 Hz', pauses)
    print('Discos y diálogos de Isla Engine', pages, 'páginas verificadas con emisor')
    if len(sys.argv) > 1:
        subprocess.run([sys.argv[1], '--entregas-isla'], check=True)
        print('Motor correcto en entregas, captura, cabeza, collar, fuerte y restauración')


if __name__ == '__main__':
    main()
