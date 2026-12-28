"""Teclas +/− y Ctrl+V. Dibujo, reloj e intercambio de la franja VGA en la copia local."""
from hashlib import sha256
import json
import subprocess
from struct import pack
import sys

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_CS, UC_X86_REG_DX, UC_X86_REG_IP, UC_X86_REG_SP

from bloques import require
from reloj_mirador import ROOT, DS, message_clock

LABEL = b'Text Speed   Slow  xxxxxxxxxx  Fast\0'
BAND = slice(320*80, 320*92)
REFERENCE = ROOT / 'research/fidelidad/avisos.json'


def verify():
    cpu, records, run, word, _ = message_clock(draw=True, face=1)
    cpu.mem_map(0x50000, 0x60000)

    def w(at, value):
        cpu.mem_write(DS+at, pack('<H', value))

    def b(at, value):
        cpu.mem_write(DS+at, bytes([value]))

    require(cpu.mem_read(DS+0x2ce, len(LABEL)) == LABEL, 'etiqueta original')
    require(0x2ce + LABEL.index(b'x'*10) == 0x2e1, 'inicio de la barra')
    require(cpu.mem_read(0x111b, 16) == bytes.fromhex('b8ce02 50 b80900 50 b85a00 50 0e e87501'),
            'llamada del aviso')
    # 0C8C crea la pantalla 3. Darle un búfer libre y omitir el controlador
    # físico del ratón, sin sustituir el trazado ni los intercambios de 13BED.
    def allocate(uc, *_):
        w(0x6f7a, 0)
        w(0x6f7c, 0x5000)
        uc.reg_write(UC_X86_REG_AX, 6)
        uc.reg_write(UC_X86_REG_DX, 0x5000)

    cpu.hook_add(UC_HOOK_CODE, allocate, begin=0x5724, end=0x5724)
    cpu.mem_write(0x5724, b'\xcb')
    w(0x6f66, 0)
    w(0x6f68, 0x7000)
    cpu.mem_write(0x70000, b'\xcb')
    b(0x768b, 0x13)
    b(0x2ee8, 0)
    w(0x3b9c, 144)
    w(0x7762, 1)
    w(0x1ff6, 1)
    run(0xa4e, 0xa54)
    run(0xc8c, 0xca3)
    require((word(0x3cb2), word(0x3cb6), word(0x3cb8)) == (80, 12, 3840), 'pantalla 3')
    initial = bytes(i%254+1 for i in range(320*200))
    cpu.mem_write(0xa0000, initial)
    b(0x44e3, 0)
    w(0x3952, 0)

    frames, closed = [], []
    poll, keys, button = 0, {}, None

    def poll_devices(uc, *_):
        # Un incremento del reloj del controlador por consulta simulada.
        nonlocal poll
        poll += 1
        w(0x2ed0, word(0x2ed0)+1)
        if button and poll == 31:
            b(button, 1)
        uc.reg_write(UC_X86_REG_AX, keys.get(poll, 0))

    def record(uc, *_):
        frame = bytes(uc.mem_read(0xa0000, 64000))
        require(frame[:BAND.start] == initial[:BAND.start] and frame[BAND.stop:] == initial[BAND.stop:],
                'dibujo fuera de la franja')
        band = frame[BAND]
        require(band[:320] == band[-320:] == bytes([9])*320 and set(band) == {0, 9}, 'bordes y tinta')
        require(uc.mem_read(0x50006, 3840) == initial[BAND], 'copia de la pantalla anterior')
        frames.append((poll, band))

    def restored(uc, *_):
        require(uc.mem_read(0xa0000, 64000) == initial, 'restauración del fotograma')
        closed.append(poll)

    cpu.hook_add(UC_HOOK_CODE, poll_devices, begin=0x10378, end=0x10378)
    cpu.mem_write(0x10378, b'\xcb')
    cpu.hook_add(UC_HOOK_CODE, record, begin=0x13e8, end=0x13e8)
    cpu.hook_add(UC_HOOK_CODE, restored, begin=0x1442, end=0x1442)

    def reset(actions=None, click=None, level=6, key='+', timer=219):
        nonlocal poll, keys, button
        frames.clear()
        closed.clear()
        poll, keys, button = 0, actions or {}, click
        b(0x3235, 1)
        for flag in (0x5b15, 0x5cbe):
            b(flag, 0)
        w(0x21da, 0)
        w(0x3d70, ord(key))
        w(0x777a, 9-level)
        w(0x5978, timer)
        w(0x2ed0, 12)
        cpu.mem_write(DS+0x2ce, LABEL)

    def adjust(**kw):
        reset(**kw)
        cpu.reg_write(UC_X86_REG_CS, 0)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.emu_start(0xfc7, 0x1236, count=3000000)
        require(cpu.reg_read(UC_X86_REG_IP) == 0x1236, 'retorno al teclado')

    cases = 0
    speeds = [None]*10
    for level in range(10):
        for key, step in (('+', 1), ('-', -1)):
            expected = min(9, max(0, level + step))
            bar = b'\x0b'*expected + b'\x0c' + b'\x0b'*(9-expected)
            for timer in (0, 219):
                adjust(level=level, key=key, timer=timer)
                case = (level, key, timer)
                require(word(0x777a) == 9-expected, ('VAR_CHARINC', case))
                require(word(0x5978) == timer, ('contador actual', case))
                require(cpu.mem_read(DS+0x2ce, len(LABEL)) == LABEL.replace(b'x'*10, bar), ('barra', case))
                require(len(frames) == 1 and frames[0][0] == 0 and closed == [361], ('plazo', case))
                band = frames[0][1]
                for y in range(8):
                    row = band[320*(2+y)+169:320*(2+y)+219]
                    marker = bytes(5*expected)+b'\x09'*5+bytes(5*(9-expected))
                    require(row == (b'\x09'*50 if y in (3, 4) else marker), ('marca', case, y))
                require(band.count(9) == 988 and speeds[expected] in (None, band), case)
                speeds[expected] = band
                cases += 1
    print(cases, 'casos de velocidad, 988 píxeles de tinta 9, 361 incrementos, DS:5978 intacto')

    adjust(actions={17:ord('+'), 39:ord('-'), 90:ord('A')})
    require(frames == [(0,speeds[7]), (17,speeds[8]), (39,speeds[7])], 'teclas sucesivas')
    require(closed == [17,39,90] and word(0x21da) == ord('A'), 'reenvío de A')
    adjust(actions={57:ord('-')})
    require(closed == [57,418] and frames[-1] == (57,speeds[6]), 'renovación del plazo')
    for address in (0x5b15, 0x5cbe):
        adjust(click=address)
        require(closed == [361] and word(address)&255 == 1, 'clic durante el aviso de velocidad')
    print('Nueva tecla en 57, fin en 418. A se reenvía. Los dos botones dejan el aviso hasta 361.')

    # SC 20 lee con FF 07 el identificador de cadena 28, preparado por SC 1.
    # Se precarga el contenido exacto sin repetir la asignación de memoria.
    setup = records[10, 'SC_0001'][2][6:]
    require(setup[0x81:0x84] == bytes([0x27,1,28]), 'cadena 28')
    string = setup[0x84:].split(b'\0',1)[0]
    cpu.mem_write(0x60006, string+b'\0')
    w(0x717e+28*4, 0)
    w(0x7180+28*4, 0x6000)
    cpu.mem_write(0x40000, records[10,'SC_0020'][2][6:])
    version = None
    for code, click, result in ((22,None,0), (22,0x5b15,0x8000), (22,0x5cbe,0x4000), (65,None,0)):
        reset(actions={730:ord('A')}, click=click)
        w(0x6f5a, 0)
        w(0x6f5c, 0x4000)
        w(0x7704, 0)
        w(0x7706, 0x4000)
        b(0x6000, 1)
        w(0x6262, code)
        w(0x7730+210, code)
        for _ in range(6):
            run(0x64fe, 0x652a)
            if word(0x6f5a) == 0x23:
                break
        require(word(0x6f5a) == 0x23 and word(0x7730+210) == 0, 'retorno de SC 20')
        if code != 22:
            require(not frames and not closed, 'versión sin Ctrl+V')
            continue
        require(closed == [31 if click else 730] and word(0x21da) == result, 'cierre de versión')
        require(len(frames) == 1 and frames[0][1].count(9) == 1214, 'texto de versión')
        require(version in (None, frames[0][1]), 'franja de versión')
        version = frames[0][1]
    print('SC 20, 1.214 píxeles. Visible hasta A en 730 o clic izquierdo/derecho en 31.')
    return {'velocidad': [sha256(row).hexdigest() for row in speeds], 'version': sha256(version).hexdigest()}


if __name__ == '__main__':
    result = verify()
    if sys.argv[1:] == ['--escribir']:
        REFERENCE.write_text(json.dumps(result, indent=2)+'\n', encoding='utf8')
    require(result == json.loads(REFERENCE.read_bytes()), 'huellas VGA de los avisos')
    if len(sys.argv) == 2 and sys.argv[1] != '--escribir':
        rows = subprocess.check_output([sys.argv[1], '--avisos'], text=True).splitlines()
        expected = [*result['velocidad'], result['version']]
        for index, (row, digest) in enumerate(zip(rows, expected, strict=True)):
            require(sha256(bytes(map(int, row))).hexdigest() == digest, ('motor', index))
        print(len(rows), 'franjas coincidentes en el motor,', sum(map(len,rows)), 'píxeles')
