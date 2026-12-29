"""R139. El duende y su texto simultáneos, con el fondo de la sala 57.

Comparar índices de la zona de juego por ciclo. La copia local ejecuta
el planificador, los temporizadores, la impresión y el dibujo del actor 5.
Se omiten el actor 1, el cursor, el panel, el sonido y el volcado a vídeo.
"""
import subprocess
import sys
from collections import defaultdict
from struct import pack

from PIL import Image
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_DI, UC_X86_REG_IP, UC_X86_REG_SP

from bloques import children, root, require
from capas_marcha import atlas
from fuentes_comercio import DS, Fonts, source

# Inicio de la impresión y primer opcode después de WaitForMessage.
# LS 203 se sigue hasta el segundo sorteo. OC 637 no tiene espera.
SEEDS = (17,3,23,26)
CASES = {
    **{f'shout{i}': ('LS_0203', 0, 0x11) for i in range(4)},
    'first': ('SC_0055', 0x1c, 0x85),
    'again': ('SC_0055', 0x51, 0x85),
    'tease': ('SC_0055', 0x344, 0x37a),
    'trick': ('SC_0055', 0x38e, 0x3c9),
    'hungry': ('SC_0055', 0x3f1, 0x407),
    'laugh': ('SC_0055', 0x421, 0x42c),
    'pirate': ('SC_0055', 0x432, 0x4a6),
    'yes': ('SC_0055', 0x63b, 0x67f),
    'fool': ('SC_0055', 0x693, 0x726),
    'dog': ('SC_0055', 0x6d1, 0x726),
    'hesitation': ('SC_0055', 0x733, 0x77b),
    'good': ('SC_0055', 0x788, 0x7a2),
    'offer': ('SC_0055', 0x7a8, 0x7c0),
    'fine': ('SC_0055', 0xabe, 0xad9),
    'want': ('SC_0055', 0xadc, 0xb2a),
    'silly': ('SC_0055', 0xd2d, 0xd92),
    'chances': ('SC_0055', 0xd41, 0xd92),
    'fish': ('LS_0204', 0x16, 0x50),
    'small': ('LS_0204', 0xaf, 0xea),
    'attractive': ('LS_0204', 0xfe, 0x15d),
    'wrong': ('LS_0204', 0x16a, 0x1aa),
    'distraction': ('LS_0204', 0x1b7, 0x1fd),
    'salty': ('LS_0204', 0x207, 0x226),
    'food': ('LS_0204', 0x230, 0x279),
    'squirrel': ('OC_0637', 0x35, 0x61),
}
# Solo las órdenes dirigidas a Guybrush, fuera de esta comparación.
SKIP = {
    'first': {0x2a: 0x2f}, 'fish': {0x30: 0x34, 0x36: 0x3a},
    'small': {0xe4: 0xe8}, 'attractive': {0x157: 0x15b}, 'wrong': {0x1a4: 0x1a8}
}


def run(key):
    m = Fonts()
    c = m.cpu
    script, start, stop = CASES[key]
    folder = next((root/'src/salas').glob('*/LE/LF_0057/RO'))
    with Image.open(folder/'BM.png') as im:
        require(im.mode == 'P' and im.size == (320,144), 'fondo de LF 57')
        background = im.tobytes()

    def byte(at, value):
        c.mem_write(DS+at, bytes([value]))

    c.mem_write(0x90006, background)
    c.mem_write(0xb0006, background)
    c.mem_write(0xa0006, bytes(40*144))
    c.mem_write(0x88000, atlas(20)[0])
    c.mem_write(0x8148, bytes([0xcb]))
    m.put(0x5278, 0xd600)
    m.put(0xd600+20*4, 0)
    m.put(0xd602+20*4, 0x8800)
    byte(0x5be7+5, 0)
    m.put(0x6f2a, 5760)
    m.put(0x6f2c, 11520)
    m.put(0x7742, 11)
    m.op(57, 'EN', 0x1f)
    m.op(57, 'LS_0200', 0, 0x1f)
    byte(0x4f78, 57)
    m.put(0x7738, 57)
    m.op(57, 'LS_0200', 0x1f, 0x28)
    actor = (m.byte(0x3d34+5), m.byte(0x4e24+5), m.word(0x3d1a+10), m.word(0x3d8e+10))
    require(actor == (20,2,135,120), ('duende', actor))
    byte(0x2e92, 5)
    m.put(0x6230, actor[2])
    m.put(0x64e8, actor[3])
    byte(0x2284, 255)
    byte(0x2e90, 255)
    m.run(0xbcae, 0xbd0a)
    m.draw = True
    c.mem_write(0x40000, source(m.blocks,57,script))
    directory = next(b for _,k,b in children((root/'MONKEY/000.LFL').read_bytes(),0) if k == b'0O')
    c.mem_write(DS+0x228a+3*636, directory[8+4*636:11+4*636])
    byte(0x6000, 255)
    byte(0x6053, 2)
    byte(0x60b7, 2)
    m.put(0x60cc, 1)
    m.put(0x6006, start)
    m.put(0x6008, 0)
    m.put(0x7756, 6)
    byte(0x5470, 255)
    c.mem_write(DS+0x6240+34, bytes(34))
    c.mem_write(DS+0x6066+4, bytes(4))
    done = False
    delays = []
    if key.startswith('shout'):
        choice = int(key[-1])
        seed = SEEDS[choice]
        c.mem_write(DS+0x544c, pack('<I', 0xa943de35+seed*78563))
        c.mem_write(DS+0x5564, pack('<I', 0x37a9ed27+seed*46799))

    def load(cpu, *args):
        m.put(0x7704, 0)
        m.put(0x7706, 0x4000)
        cpu.reg_write(UC_X86_REG_IP, 0x65a6)

    def trace(cpu, *args):
        nonlocal done
        pc = m.word(0x6f5a)-1
        if pc == stop:
            if key.startswith('shout'):
                delays.append(m.word(0x6262))
                if len(delays) == 1:
                    return
                require(delays == [60*(4+choice),60*(7-choice)], (key,delays))
            done = True
            cpu.emu_stop()
        skip = SKIP.get(key,{})
        if pc in skip:
            m.put(0x6f5a, skip[pc])
            cpu.reg_write(UC_X86_REG_IP, 0x652a)

    c.hook_add(UC_HOOK_CODE,load,begin=0x65b8,end=0x65b8)
    c.hook_add(UC_HOOK_CODE,trace,begin=0x6526,end=0x6526)
    for cycle in range(150):
        if cycle:
            m.put(0x2ed0, 24)
            c.reg_write(UC_X86_REG_DI, 6)
            m.run(0x3e8, 0x42f)
        # 043A precede al despacho de los guiones y al borrado del texto.
        m.put(0x7736, m.byte(0x4ddd))
        if not done:
            c.reg_write(UC_X86_REG_SP, 0xf000)
            c.emu_start(0x649c,0x64d7,count=1000000)
            require(done or c.reg_read(UC_X86_REG_IP)==0x64d7, (key,cycle,'despacho'))
        c.mem_write(DS+0xf000, pack('<HH',0x4444,0))
        m.run(0xa2cc, 0x4444)
        byte(0x2e92, 5)
        if m.byte(0x7712+5):
            # El aviso queda por encima de la franja restaurada.
            require(not any(c.mem_read(0xa0006+70*40,74*40)), (key,cycle,'máscara de texto'))
            c.mem_write(0x90006+70*320, background[70*320:])
            m.run(0xdaa6, 0xdaef)
        frame = bytes(c.mem_read(0x90006, len(background)))
        delta = {i:x for i,(x,y) in enumerate(zip(frame,background)) if x!=y}
        yield cycle*3, ((m.word(0x5978)+5)//6)*3, delta
        if done and not m.word(0x5978):
            return
    raise AssertionError((key,'sección inconclusa'))


def compare(program):
    rows = defaultdict(list)
    output = iter(subprocess.check_output([program],text=True).splitlines())
    with Image.open(next((root/'src/salas').glob('*/LE/LF_0057/RO/BM.png'))) as im:
        require(next(output) == 'base ' + ' '.join(map(str, im.tobytes())), 'fondo del motor')
    for row in output:
        key,*vals = row.split()
        data = iter(map(int,vals))
        rows[key].append((next(data),next(data),dict(zip(data,data,strict=True))))
    require(set(rows) == set(CASES), 'tramos del puente')
    total = 0
    for key,actual in rows.items():
        seen = []
        for (t,d,f),(pt,pd,pf) in zip(run(key),actual,strict=True):
            if (t,d,f) != (pt,pd,pf):
                raise AssertionError((key,t,d,pt,pd,len(f),len(pf),sorted(f.items()^pf.items())[:4]))
            if d and (not seen or t>=seen[-1][1]):
                seen.append((t,t+d))
            total += 1
        require(seen, (key,'sin impresión'))
        print(key, len(actual), 'ciclos. Intervalos visibles', seen)
    print(len(rows), 'tramos,',total,'ciclos y',total*320*144,'índices idénticos.')


if __name__ == '__main__':
    compare(sys.argv[1])
