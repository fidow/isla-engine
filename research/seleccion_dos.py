"""Carga un bloque RO y ejecuta findObject sobre los datos de la copia local.

El directorio inicial 0O se aplica antes de las órdenes de EN. Para comparar
otra instantánea se deben indicar los cambios de clase y estado de sus guiones.
Las coordenadas se expresan en píxeles de la sala, sin descontar la cámara.
"""
from functools import lru_cache
from struct import pack, unpack_from

from unicorn import Uc, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_AX, UC_X86_REG_CS, UC_X86_REG_DS,
                               UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_SS)

from analizar import ROOT, unpack
from bloques import children, read_block, require, transform


@lru_cache(maxsize=1)
def _resources():
    folder = ROOT / 'MONKEY'
    image, _ = unpack((folder / 'MONKEY.EXE').read_bytes())
    require(image[0x3256:0x325e] == bytes.fromhex('55 8bec 83ec08 57 56'), 'cargador de OC')
    require(image[0x9a17:0x9a1a] == bytes.fromhex('e8 66 af'), 'findObject')
    require(unpack_from('<H', image, 0x14b86)[0] == 0x197b, 'segmento de datos')
    directory = next(b for _, k, b in children((folder / '000.LFL').read_bytes(), 0) if k == b'0O')
    rooms = {}
    for disk in range(1, 9):
        volume = (folder / f'DISK{disk:02}.LEC').read_bytes().translate(transform)
        for _, tag, data in children(volume, 6):
            if tag != b'LF':
                continue
            number = unpack_from('<H', data, 6)[0]
            key, room = read_block(data, 8)
            require(key == b'RO' and number not in rooms, number)
            rooms[number] = room
    return image, directory, rooms


def room_sizes():
    for number, data in sorted(_resources()[2].items()):
        require(data[10:12] == b'HD', ('cabecera de sala', number))
        yield number, *unpack_from('<HH', data, 12)


class SeleccionDOS:
    ds = 0x197b0

    def __init__(self, number):
        image, directory, rooms = _resources()
        self.room = rooms[number]
        self.cpu = cpu = Uc(UC_ARCH_X86, UC_MODE_16)
        cpu.mem_map(0, 0x100000)
        cpu.mem_write(0, image)
        cpu.reg_write(UC_X86_REG_DS, self.ds >> 4)
        cpu.reg_write(UC_X86_REG_SS, 0x3000)
        cpu.reg_write(UC_X86_REG_SP, 0xf000)
        cpu.mem_write(0x40000, self.room)
        cpu.mem_write(self.ds + 0x4f78, bytes([number, number]))
        # Entrada del directorio de salas ya residente. La rutina lee los
        # bloques en el orden de disco y rellena las tablas de la sala.
        cpu.mem_write(self.ds + 0x2fce, pack('<H', 0xe000))
        cpu.mem_write(self.ds + 0xe000 + 4*number, pack('<HH', 0, 0x4000))
        self._run(0x3256, 0x3560, 250000)
        count = cpu.mem_read(self.ds + 0x3eac, 1)[0]
        self.ids = unpack_from(f'<{count}H', cpu.mem_read(self.ds + 0x4126, 2*count))
        require(self.ids == tuple(unpack_from('<H', b, 6)[0] for _, t, b in
                                  children(self.room, 6) if t == b'OC'), ('orden de OC', number))
        for index, obj in enumerate(self.ids, 1):
            offset = 8+4*obj
            cpu.mem_write(self.ds + 0x228a + 3*obj, directory[offset:offset+3])
            cpu.mem_write(self.ds + 0x446c + index, directory[offset+3:offset+4])
            cpu.mem_write(self.ds + 0x456a + obj, directory[offset+3:offset+4])

    def _run(self, start, end, limit):
        self.cpu.reg_write(UC_X86_REG_CS, 0)
        self.cpu.emu_start(start, end, count=limit)
        require(self.cpu.reg_read(UC_X86_REG_CS) == 0 and
                self.cpu.reg_read(UC_X86_REG_IP) == end, ('retorno', hex(start)))

    def clase(self, obj, number, active):
        require(obj in self.ids and 1 <= number <= 24, ('clase', obj, number))
        offset, bit = divmod(number-1, 8)
        address = self.ds + 0x228a + 3*obj + offset
        previous = self.cpu.mem_read(address, 1)[0]
        value = previous | (1 << bit) if active else previous & ~(1 << bit)
        self.cpu.mem_write(address, bytes([value]))

    def estado(self, obj, value):
        require(0 <= value <= 15, ('estado', obj, value))
        address = self.ds + 0x446d + self.ids.index(obj)
        owner = self.cpu.mem_read(address, 1)[0] & 15
        self.cpu.mem_write(address, bytes([value*16 + owner]))
        self.cpu.mem_write(self.ds + 0x456a + obj, bytes([value*16 + owner]))

    def hit(self, x, y):
        # Llamada lejana a la rutina de 9A17, retorno a un centinela.
        self.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        self.cpu.mem_write(0x3f000, pack('<HHHH', 0x4444, 0, x, y))
        self._run(0x4980, 0x4444, 6000)
        return self.cpu.reg_read(UC_X86_REG_AX)
