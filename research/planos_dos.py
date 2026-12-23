"""Descomprime los planos de cada RO con 046CF y 140E8 de la copia aportada."""
from collections import Counter
import json
from struct import pack, unpack_from
from unicorn.x86_const import UC_X86_REG_BP, UC_X86_REG_SI, UC_X86_REG_SP
from bloques import children, require, root as ROOT
from seleccion_dos import SeleccionDOS
from planos_vga import compare

ROOM, VIDEO = 0x40000, 0x80000


def decode(vm, start, width, height, count):
    # Un grupo de ocho píxeles por llamada. Presentar cada tira en X=0
    # para no depender de la cámara en los fondos de más de 320 columnas.
    cpu = vm.cpu
    plane_size = 40 * height
    cpu.mem_write(vm.ds + 0x227e, bytes([height]))
    cpu.mem_write(vm.ds + 0x4cb8, pack('<H', count + 1))
    cpu.mem_write(vm.ds + 0x394c, bytes(2))
    cpu.mem_write(vm.ds + 0x34b0, bytes(2))
    cpu.mem_write(vm.ds + 0x6f8e, pack('<HH', 0, VIDEO >> 4))
    for n in range(count):
        cpu.mem_write(vm.ds + 0x6f2a + n*2, pack('<H', n * plane_size))
    result = [bytearray(width*height//8) for _ in range(count)]
    for column in range(width//8):
        cpu.mem_write(VIDEO+6, b'\x5a' * (count * plane_size))
        cpu.reg_write(UC_X86_REG_BP, 0xf000)
        cpu.reg_write(UC_X86_REG_SP, 0xeff0)
        cpu.reg_write(UC_X86_REG_SI, column)
        cpu.mem_write(0x3f006, pack('<HH', start & 15, start >> 4))
        vm._run(0x46cf, 0x4785, 20000)
        for n, data in enumerate(result):
            data[column::width//8] = cpu.mem_read(VIDEO+6+n*plane_size, plane_size)[::40]
    return result


def verify():
    totals = Counter()
    inventory = {row['image']: row for row in json.loads(
        (ROOT / 'research/planos-vga.json').read_bytes())['imagenes']}
    partials = {}
    for file in sorted((ROOT/'game/rooms').glob('[0-9][0-9][0-9][0-9].json')):
        key = file.stem
        vm = SeleccionDOS(int(key))
        ro = vm.room
        require(len(ro) < VIDEO-ROOM, key)
        room = json.loads(file.read_bytes())
        for pos, tag, body in children(ro, 6):
            if tag == b'BM' and room['height']:
                obj = None
                path = f'backgrounds/{key}.png'
            elif tag == b'OI' and len(body)>8:
                obj = unpack_from('<H', body, 6)[0]
                path = f'objects/{key}-{obj:04}.png'
            else:
                continue
            item = inventory.pop(path)
            count = len(item['masks'])
            w, h = item['size']
            start = ROOM + pos + 6
            if obj:
                slot = vm.ids.index(obj) + 1
                offset = int.from_bytes(vm.cpu.mem_read(vm.ds + 0x423c + 4*slot, 4), 'little')
                require(offset == pos + 8, (key, obj))
                start = ROOM + offset
                totals['direcciones'] += 1
            if not count:
                continue
            for i, data in enumerate(decode(vm, start, w, h, count)):
                png = ROOT/'assets'
                if obj:
                    png = png / f'object-masks/{key}-{obj:04}-{i+1}.png'
                else:
                    png = png / 'masks' / room['masks'][i]
                compare(png, '1', (w,h), data)
                if item['masks'][i] is None:
                    partials[obj] = data[-1]
                    require(data[-1]==data[-1-w//8]==ro[pos+len(body)], obj)
                totals['objetos' if obj else 'fondos'] += 1
                totals['bits'] += w*h
                totals['columnas'] += w//8
    require(not inventory, list(inventory))
    require(partials == {356:170, 357:160, 358:145, 377:8, 842:200}, partials)
    require(totals=={'fondos':63, 'objetos':598, 'direcciones':606,
                     'bits':5051840, 'columnas':6283}, totals)
    print(dict(totals), partials)


if __name__ == '__main__':
    verify()
