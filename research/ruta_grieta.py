"""Clic en la grieta de LF 2, desde (149,136) con rumbo al frente.

La copia local ejecuta la selección del objeto, el despachador, la proyección
y la marcha del actor. Se preparan las condiciones de la sala y se omiten los
demás actores, las cargas de recursos y las instrucciones de dibujo.
"""
import argparse
from pathlib import Path
from struct import pack
import subprocess

from unicorn.x86_const import UC_X86_REG_SP
from bloques import children, require, root
from marcha_pueblo import disks, machine
from seleccion_dos import SeleccionDOS


def clicks():
    scene = SeleccionDOS(2)
    bx = next(data for _, name, data in children(scene.room, 6) if name == b'BX')
    require(bx == (root / 'src/salas/DISK_0007/LE/LF_0002/RO/BX').read_bytes(), 'BX de LF 2')
    en = disks()[2, 'EN'][2][6:]
    for i, obj in enumerate((24, 25, 29, 30, 31, 32)):
        # A pie se habilita 32 y se cierran las salidas por agua.
        hidden = obj in (29, 30, 31)
        at = 0x107 + 7 * i
        require(en[at:at+7] == pack('<BHBBH', 0x5d, obj, 1, 152 if hidden else 24, 0xff00), obj)
        scene.clase(obj, 24, hidden)
    for y in range(88, 112):
        for x in range(128, 176):
            require(scene.hit(x, y) == 32, ('findObject', x, y))
            yield x, y


def walker():
    blocks = disks()
    vm, dispatch = machine(2, 149, 136, 8, 2)
    cpu, ds = vm.cpu, vm.DS

    def put(address, value):
        cpu.mem_write(ds + address, pack('<H', value))

    def word(address):
        return int.from_bytes(cpu.mem_read(ds + address, 2), 'little')

    directory = next(data for _, tag, data in children((root / 'MONKEY/000.LFL').read_bytes(), 0)
                     if tag == b'0O')
    cpu.mem_write(ds + 0x228a + 3*32, directory[8+4*32:11+4*32])
    put(0x7740, 13)
    vm.run(0x981, 0x98d)
    put(0x7738, 2)
    region = blocks[2, 'EN'][2][6:]
    handler = blocks[2, 'LS_0203'][2][7:]
    command = blocks[10, 'SC_0033'][2][6:]
    speed = blocks[10, 'SC_0114'][2][6:]
    obj = blocks[2, 'OC_0032'][2]
    require(handler[0x4c:0x55] == bytes.fromhex('42 21 81 0040 81 0140 ff'), 'LS 203 a SC 33')
    require(command[0x30:0x33] == bytes.fromhex('0a 72 ff'), 'SC 33 a SC 114')
    require(command[0x47:0x4c] == bytes.fromhex('b7 0240 0a ff'), 'acción 10')
    require(obj[19:22] == bytes.fromhex('0a 1e00'), 'entrada de OC 32')

    # Se enlazan los tramos después de seleccionar el objeto. EN cierra
    # las zonas de agua. SC 114 fija WalkSpeed. SC 33 resuelve la clase 138,
    # walkActorTo y WaitForActor. OC 32 copia las coordenadas del actor.
    code = (region[0xf3:0x107] + pack('<BHH', 0x1a, 0x4002, 32) + speed[5:12]
            + command[0x33:0x47] + obj[0x1e:0x28] + b'\x80')
    cpu.mem_write(ds + 0x6053, b'\x02')
    cpu.mem_write(ds + 0x60b7, b'\x02')
    put(0x60cc, 33)
    put(0x6006, 0)
    put(0x6008, 0)
    cpu.mem_write(0x40000, code)
    registers = cpu.context_save()
    initial = bytes(cpu.mem_read(ds, 0x50000 - ds))

    def walk(x, y):
        cpu.context_restore(registers)
        cpu.mem_write(ds, initial)
        put(0x7730 + 2*20, x)
        put(0x7730 + 2*21, y)
        frames = []
        for _ in range(100):
            dispatch()
            if word(0x6006) == len(code):
                require(frames and frames[-1][:2] == (word(0x7730 + 2*140), word(0x7730 + 2*141)),
                        ('coordenadas de regreso', x, y))
                # SC 33 ejecuta OC 32 en el ciclo siguiente al último paso.
                # Conservar también la orientación de la llegada en el mapa.
                frames.append((*frames[-1][:2], -1))
                return frames
            require((word(0x4fc2), word(0x4ffe)) == (4, 4), 'velocidad')
            cpu.reg_write(UC_X86_REG_SP, 0xf000)
            vm.run(0xb81c, 0xb83d, limit=50000)
            frames.append((word(0x3d1c), word(0x3d90), cpu.mem_read(ds + 0x4e25, 1)[0]))
        raise AssertionError(('sin llegada', x, y))

    return walk


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('isla', type=Path)
    exe = parser.parse_args().isla.resolve()
    cases = list(clicks())
    data = ''.join(f'{x} {y}\n' for x, y in cases)
    rows = subprocess.check_output([str(exe), '--camino-grieta'], input=data, text=True).splitlines()
    walk = walker()
    samples = 0
    stops = set()
    for click, line in zip(cases, rows, strict=True):
        expected = walk(*click)
        fields = list(map(int, line.split()))
        actual = list(zip(fields[::3], fields[1::3], fields[2::3], strict=True))
        require(expected == actual, ('recorrido', click, expected, actual))
        samples += len(expected)
        stops.add(expected[-1][:2])
    print(f'LF 2, OC 32. Coinciden {len(cases)} clics, {samples} ciclos y {len(stops)} destinos.')


if __name__ == '__main__':
    main()
