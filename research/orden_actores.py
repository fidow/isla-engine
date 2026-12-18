"""Compara el orden de dibujo de B83E con el motor, incluidos los empates."""
from itertools import product
from struct import pack, unpack
from subprocess import check_output
import sys
from unicorn.x86_const import UC_X86_REG_SP
from pasos import Original, require


def samples():
    # Todas las combinaciones de presencia, incluidas las ranuras sin traje.
    for mask in range(4096):
        yield {i: (i*37+mask)%144 for i in range(1,13) if mask & (1<<(i-1))}
    # Protagonista, cinco transeúntes y tendero a tres alturas contiguas.
    for heights in product((131,132,133),repeat=7):
        yield dict(zip((1,4,5,6,7,8,11),heights))
    for height in range(-32,176):
        yield {1:height,4:132,11:134}


def compare(exe):
    vm = Original()
    cpu = vm.cpu
    cpu.mem_write(vm.DS+0x4f78,b'\x21')
    expected,rows = [],[]
    for actors in samples():
        cpu.mem_write(vm.DS+0x5be8,bytes(33 if i in actors else 35 for i in range(1,13)))
        cpu.mem_write(vm.DS+0x3d90,pack('<12h',*(actors.get(i,0) for i in range(1,13))))
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        vm.run(0xb83e,0xb8b4 if actors else 0xb978,limit=10000)
        n = len(actors)
        ids = unpack(f'<{n}H',cpu.mem_read(vm.DS+0x5018,2*n)) if n else ()
        require(sorted(ids)==sorted(actors),actors)
        expected.append(ids)
        rows.append(' '.join([str(n)]+[f'{i} {y}' for i,y in reversed(actors.items())]))
    out = check_output([exe,'--trace'],input='\n'.join(rows)+'\n',text=True)
    for row,ids,line in zip(rows,expected,out.splitlines(),strict=True):
        require(tuple(map(int,line.split()))==ids,(row,ids,line))
    print(len(rows),'escenas y',sum(map(len,expected)),'posiciones coincidentes con DOS')


if __name__=='__main__':
    compare(sys.argv[1])
