"""Compara el destino de CAE2 en el mirador y los mapas con zonas BX."""
from struct import pack, unpack_from
import json
import subprocess
import sys
from pasos import Original, ROOT, require, UC_X86_REG_SP


def samples(room, data):
    if room == '0038':
        return [(x,y) for y in range(144) for x in range(320)]
    points = set()
    for area in data['areas']:
        for x,y in area['corners']:
            points.update(((x,y),(x-1,y+1),(x+3,y-7)))
    points.update((x,y) for x in range(0,data['width'],47) for y in range(0,144,31))
    return sorted(points)


def reference():
    vm = Original()
    cpu = vm.cpu
    cpu.mem_write(vm.DS+0x2fce, pack('<H',0x5100))
    cpu.mem_write(vm.DS+0x5100, pack('<HH',0,0x4200))
    for path in sorted((ROOT/'src/salas').glob('*/LE/*/RO/BX')):
        room = path.parent.parent.name[3:]
        data = json.loads((ROOT/f'game/rooms/{room}.json').read_bytes())
        raw = path.read_bytes()[6:]
        areas = data['areas']
        require(raw[0] == len(areas), room)
        if not areas:
            continue
        cpu.mem_write(0x42000, raw)
        points = samples(room,data)
        rows = [f'{len(areas)} {len(points)}']
        for k,area in enumerate(areas):
            coords = tuple(v for p in area['corners'] for v in p)
            require(coords == unpack_from('<8h', raw, 1+20*k), (room,k))
            require(area['flags'] == raw[18+20*k], (room,k,'flags'))
            rows.append(' '.join(map(str,(area['flags'],*coords))))
        expected = []
        for x,y in points:
            cpu.mem_write(0x3f000,pack('<HHhh',0x7000,0,x,y))
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            vm.run(0xcae2,0x7000,limit=250000)
            area = cpu.mem_read(vm.DS+0x6f32,1)[0]
            target = (-1,x,y) if area==255 else (area,vm.read(0x2ee8),vm.read(0x2efc))
            rows.append(f'{x} {y}')
            expected.append(target)
        yield room, rows, points, expected


def check(exe):
    cases = list(reference())
    rooms = len(cases)
    request = ''.join('\n'.join(rows)+'\n' for _,rows,_,_ in cases)
    output = subprocess.check_output([exe,'--destinos'],input=request,text=True)
    answers = ((room,p,q) for room,_,points,expected in cases
               for p,q in zip(points,expected,strict=True))
    errors = []
    total = 0
    for (room,point,target), line in zip(answers,output.splitlines(),strict=True):
        actual = tuple(map(int,line.split()))
        if target != actual:
            errors.append((room,point,target,actual))
        total += 1
    print(rooms,'salas,',total,'destinos,',len(errors),'diferencias')
    require(not errors, errors[:8])


if __name__ == '__main__':
    check(sys.argv[1])
