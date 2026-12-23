"""Contrasta las celdas que se superponen en la clase y los gestos del circo."""
import subprocess
import sys
from bloques import root, transform
from capas_marcha import atlas, costume
from marcha import prepare, require
from unicorn.x86_const import UC_X86_REG_SP
from struct import pack


def sequence(n,f,p,q,frames):
    room = 51 if n in (27,40) else 44 if n==68 else 60
    vm = prepare(200, 125, f, room, 0)
    paint = costume(vm, n, f)
    c = vm.cpu
    c.mem_write(vm.DS+0x2e92, b'\x01')
    # LS 204 sustituye la inicialización de Bill por las acciones 6 y 8.
    if n==27 and f==0:
        c.mem_write(vm.DS+0x6910, b'\xff'*128)
    for action in ([6,8] if n==27 and f==0 else [])+[p,q]:
        if not action: continue
        c.reg_write(UC_X86_REG_SP, 0xf000)
        c.mem_write(0x3f004, pack('<H', 4*action+f))
        vm.run(0xd80a, 0xd928)
    for _ in range(frames):
        c.mem_write(vm.DS+0x7713, b'\1')
        _, layers = paint()
        yield layers


def cases():
    yield 27,1,4,0,21
    yield 27,0,9,0,21
    yield 40,2,6,0,11
    yield 40,2,7,0,5
    yield 68,1,6,0,20
    yield 68,1,7,0,4
    # Posibles parejas de órdenes de SC 98 para los seis asaltos de la clase.
    moves = ((6,14,7,15),(6,14,7,14),(6,14,7,16),
             (6,16,10,15),(6,16,10,14),(6,16,10,16),
             (11,16,11,15),(11,14,8,15),(11,14,8,16),
             (6,17,7,17),(6,17,8,17),(11,17,7,17),(11,17,8,17))
    for suit,face in ((44,0),(107,1)):
        for feet,blade in sorted({p[i:i+2] for p in moves for i in [0,2]}):
            yield suit,face,feet,blade,6


def check(program):
    rows = list(cases())
    for disk,suits in [(4,(44,107)),(5,(27,40,68))]:
        data = (root/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
        for n in suits:
            require(atlas(n)[0] in data, ('traje',n))
    data = ''.join(f'0 {suit} {pose} {blade} 0 0 {face} {cycles}\n'
                   for suit,face,pose,blade,cycles in rows)
    out = subprocess.run([program], input=data, text=True, capture_output=True, check=True)
    total, errors = {}, []
    for row,line in zip(rows,out.stdout.splitlines(),strict=True):
        stream = iter(map(int,line.split()))
        for i,expected in enumerate(sequence(*row)):
            # Los tres pasos de Isla muestran el mismo fotograma de la copia.
            for step in range(3):
                actual = []
                for layer in stream:
                    if layer == -1:
                        break
                    actual.append((layer,next(stream)))
                else:
                    raise AssertionError((row,i,step))
                if tuple(actual)!=expected:
                    errors.append((row,i,step,actual,expected))
            suit = row[0]
            cycles,cells = total.get(suit,(0,0))
            total[suit] = cycles+1,cells+len(expected)
        require(next(stream,None) is None, ('pasos adicionales',row))
    print(len(rows), 'series, ciclos y celdas por traje', total)
    require(not errors, (len(errors), errors[:3]))


if __name__ == '__main__':
    check(sys.argv[1])
