"""Contrasta las fronteras entre zonas de los mapas BX con C598."""
from struct import pack, unpack_from
import json
import subprocess
import sys
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_SP
from pasos import Original, ROOT, require


def links():
    for path in sorted((ROOT/'src/salas').glob('*/LE/*/RO/BX')):
        room = path.parent.parent.name[3:]
        data = json.loads((ROOT/f'game/rooms/{room}.json').read_bytes())
        raw = path.read_bytes()[6:]
        areas = data['areas']
        require(raw[0] == len(areas), room)
        for i, ranges in enumerate(data['routes']):
            for j in sorted({r[2] for r in ranges}):
                if j == i or j >= len(areas) or j < 0:
                    continue
                corners = [areas[k]['corners'] for k in (i,j)]
                for k, points in zip((i,j), corners):
                    require(tuple(n for p in points for n in p) == unpack_from('<8h', raw, 1+20*k), (room,k))
                yield room, raw, i, j, corners


def check(exe):
    vm = Original()
    cpu = vm.cpu
    def write(addr, value):
        cpu.mem_write(vm.DS+addr, pack('<H', value & 65535))
    write(0x2fce, 0x5100)
    write(0x5100, 0)
    write(0x5102, 0x4200)
    rows, expected = [], []
    rooms = set()
    for room, raw, i, j, (a,b) in links():
        rooms.add(room)
        cpu.mem_write(0x42000, raw)
        def center(points):return [sum(axis)//4 for axis in zip(*points)]
        for p,q,last in [(a[0],b[2],0),(a[2],b[0],0),(a[1],b[3],1),(a[3],b[1],1),
                         (a[0],b[0],1),(a[2],b[2],1),(center(a),center(b),1),(center(a),center(b),0)]:
            for addr,value in zip((0x3d1c,0x3d90,0x30d6,0x30f0), (*p,*q)):
                write(addr,value)
            cpu.mem_write(0x3f000, pack('<5H', 0x7000,0,i,j,j if last else i))
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            vm.run(0xc598, 0x7000, limit=20000)
            direct = cpu.reg_read(UC_X86_REG_AX)
            target = q if direct else [vm.read(0x766c-2),vm.read(0x7698-2)]
            expected.append(((room,i,j), (direct,*target)))
            rows.append(' '.join(map(str, (*p,*q,last,*(v for pt in a+b for v in pt)))))
    output = subprocess.check_output([exe,'--fronteras'],input='\n'.join(rows)+'\n',text=True)
    errors = []
    for row, (key, result), line in zip(rows,expected,output.splitlines(),strict=True):
        actual = tuple(map(int,line.split()))
        if actual != result:
            errors.append((key,row,result,actual))
    print(len(rooms),'salas,',len(rows)//8,'enlaces,',len(rows),'casos,',len(errors),'diferencias')
    require(not errors, errors[:4])


def walks(exe):
    from marcha import walk, order
    from profundidad import table
    scale = table(Original(), (255,124,241,106))
    def setup(actor):
        nonlocal vm
        vm = actor
        vm.cpu.mem_write(0x43006, scale)
        vm.cpu.mem_write(vm.DS+0x6fb2, pack('<HH', 0, 0x4300))
        vm.cpu.mem_write(vm.DS+0x38c4, pack('<H', 32768))

    vm = None
    data, expected = [], []
    starts = [(160,106,0),(250,99,1),(225,108,2),(309,74,4)]
    targets = [(x,y) for x,y,_ in starts] + [
        (257,92),(244,106),(232,115),(261,90),(198,106),
        (161,106),(243,106),(232,111),(258,91)]
    targets.extend((x,y) for x in range(0,320,31) for y in range(0,144,35))
    for x,y,zone in starts:
        for tx,ty in targets:
            if (tx,ty)==(x,y):
                continue
            data.append(f'{-x} {y}')
            for i,(u,v) in enumerate(((tx,ty),(x,y))):
                data.append(f'{u} {v}')
                frames = walk(x,u,2,y,v,setup=setup,room=38,zone=zone) if not i else order(vm,u,v)
                expected.append(((x,y,tx,ty,i),[(f[0],f[1]) for f in frames]))
    output = subprocess.check_output([exe,'--paseo'],input='\n'.join(data)+'\n',text=True)
    errors = []
    for (key, result), line in zip(expected,output.splitlines(),strict=True):
        points = list(map(int,line.split()))
        actual = list(zip(points[::2],points[1::2]))
        if actual != result:
            errors.append((key,result[-2:],actual[-2:],len(result),len(actual)))
    print(len(expected),'marchas,',sum(len(r) for _,r in expected),'ciclos,',len(errors),'diferencias')
    require(not errors, errors[:10])


if __name__ == '__main__':
    check(sys.argv[1])
    walks(sys.argv[1])
