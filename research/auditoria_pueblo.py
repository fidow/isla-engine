"""Contraste simultáneo de los guiones y actores de la sala 42.

Uso desde la raíz con los recursos de la copia local disponibles
    python -B -X utf8 research/auditoria_pueblo.py build/sonda.exe

Se carga EN 42 y se usa el despachador original, con pasos de 6 unidades.
Las entradas se sitúan en la fase de SC 2. La prioridad de las ranuras,
las animaciones, el reloj de aire y el de los mensajes proceden del binario.
La prueba no mide los retardos de lectura ni la salida a vídeo.
"""
from pathlib import Path
from struct import pack
import subprocess
import sys

from unicorn import UC_HOOK_CODE
from bloques import children, require
from cancelacion_respuestas import Orders
from capas_marcha import atlas
from fuentes_comercio import DS
from seleccion_dos import SeleccionDOS


class Agua(Orders):
    """Recursos residentes como en la entrada jugable de LF 42."""

    def __init__(self):
        super().__init__()
        cpu = self.cpu
        self.resident(2, 0x4100, self.blocks[10, 'SC_0002'][2])
        for i, n in enumerate((46, 50, 51, 52, 53, 54)):
            self.resident(n, 0x4900 + i*0x20, self.blocks[33, f'SC_{n:04}'][2])
        cpu.mem_write(DS+0x6000, bytes(0x200))
        self.write(0x6000, 255)
        self.write(0x5470, 255)
        self.put(0x4f78, 42*257)
        for key, value in ((1, 1), (4, 42), (6, 2), (9, 11), (19, 6), (49, 16)):
            self.var(key, value)
        # SC 62 coloca a Guybrush en (150,130). La caja 1 lo ajusta a Y=128.
        self.write(0x5be8, 42)
        self.put(0x3d1c, 150)
        self.put(0x3d90, 128)
        self.put(0x38c4, 255)
        self.put(0x4fc2, 4)
        self.put(0x4ffe, 2)
        self.write(0x4e25, 2)
        self.write(0x4f55, 1)
        self.write(0x3109, 1)
        ro = SeleccionDOS(42).room
        cpu.mem_write(0xd0000, ro)
        self.put(0x2fce, 0xe000)
        cpu.mem_write(DS+0xe000+42*4, pack('<HH', 0, 0xd000))
        self.put(0x724a, 0xe400)
        for off, tag, raw in children(ro, 6):
            if tag == b'BX':
                self.put(0x4f8a, off+6)
            elif tag == b'LS':
                self.put(0xe400 + 4*(raw[6]-200), off)
            elif tag == b'EN':
                self.put(0x4f7e, off+6)
        self.run(0x3256, 0x3560)
        cpu.mem_map(0xe0000, 0x20000)
        self.put(0x5278, 0xe600)
        cursor = 0xe000
        for suit in (1, 18, 38, 39, 61, 62, 64):
            raw = atlas(suit)[0]
            require(cursor*16 + len(raw) <= 0x100000, ('traje', suit))
            cpu.mem_write(cursor*16, raw)
            cpu.mem_write(DS+0xe600+suit*4, pack('<HH', 0, cursor))
            cursor += (len(raw)+15)//16
        cpu.mem_write(DS+0x6910, bytes([255])*128*12)
        self.clear()
        self.tick = 0
        self.events = []
        cpu.hook_add(UC_HOOK_CODE, self.dispatch, begin=0x6526, end=0x6526)
        # Semillas de arranque. No se simulan las acciones anteriores ni
        # el fundido. La segunda sonda mide ambos en la partida continua.
        self.run(0xe4a, 0xe62)
        # En la partida real 2–5 están ocupadas al entrar en la sala.
        # Las rutinas ajenas a esta comparación no consumen azar aquí.
        cpu.mem_write(DS+0x6054, bytes([130])*4)
        self.run(0x3700, 0x374d)
        cpu.mem_write(DS+0x6054, bytes(4))
        self.run(0xb81c, 0xb83d)
        require([self.word(0x60ca+2*i) for i in range(6, 13)] ==
                [202, 207, 206, 206, 201, 205, 209], 'ranuras de entrada')

    def dispatch(self, cpu, *args):
        slot = self.byte(0x6000)
        n = self.word(0x60ca+2*slot)
        if n not in (2, 203, 205, 208, 210):
            return
        pc = self.word(0x6f5a)-1
        if n == 2:
            pc -= 6
        else:
            pc += self.word(0x6f5c)*16 - 0xd0000 - self.word(0xe400 + 4*(n-200)) - 7
        self.events.append((self.tick, slot, n, pc))

    def cycle(self, click=None):
        self.tick += 1
        self.put(0x2ed0, 24)
        self.run(0x3e8, 0x42f)    # Contadores de guiones y de frase.
        self.run(0x434, 0x45a)    # Estado visible a las ranuras.
        self.run(0x649c, 0x64d7)  # Ranuras 1 a 19.
        self.run(0xab3c, 0xabf1)  # Órdenes anteriores.
        if click:
            self.call(2, *click)
        self.run(0xb81c, 0xb83d)  # Marcha después de las órdenes.
        self.run(0x48fc, 0x4922)
        self.write(0x4f72, 0)    # Descartar la cola gráfica de este ciclo.
        if self.byte(0x4ddd):
            self.cpu.mem_write(DS+0xf000, pack('<2H', 0x4444, 0))
            self.run(0xa2cc, 0x4444)  # Incluye los saltos de página.

    def actor(self, n):
        def signed(addr):
            return (self.word(addr+2*n) + 32768) % 65536 - 32768
        return [signed(0x3d1a), signed(0x3d8e), self.byte(0x4e24+n), self.byte(0x7672+n)]

    def snapshot(self):
        return self.tick, self.cpu.context_save(), bytes(self.cpu.mem_read(0, 1048576))

    def restore(self, snapshot):
        self.tick, ctx, raw = snapshot
        self.cpu.mem_write(0, raw)
        self.cpu.context_restore(ctx)
        self.events.clear()
        self.clear()

    def compare(self, row):
        seeds = [int.from_bytes(self.cpu.mem_read(DS+i, 4), 'little') for i in (0x544c, 0x5564)]
        expected = [self.tick, *seeds, *self.actor(3), *self.actor(4), *self.actor(5)[:3]]
        require(row[:14] == expected, ('fauna', self.tick, expected, row[:14]))
        for n, offset in ((6, 14), (7, 21)):
            require(row[offset:offset+3] == self.actor(n)[:3], ('paseante', self.tick, n))
            if self.byte(0x5be7+n) == 42:
                require(row[offset+3]*5 + 2 == self.var(360+n), ('vestuario', self.tick, n))
        require(row[29:31] == self.actor(1)[:2], ('Guybrush', self.tick, row[29:31]))
        ink = self.word(0x5978)
        owner = self.var(25) if ink else 0
        if owner == 1 and self.tick < 4801:
            require(row[33] == ((ink+5)//6)*3, ('voz', self.tick, ink, row[33]))
        require((row[28] >= 0) == (owner == 255), ('texto compartido', self.tick, owner, row[28]))


def contrastar(programa):
    def isla(*args):
        data = subprocess.check_output([programa, *map(str, args)])
        return [list(map(int, row.split())) for row in data.splitlines()]

    a = Agua()
    rows = isla()
    require(len(rows) == 6006, 'longitud')
    saves = {}
    actual = []
    previous = 0
    for tick, row in enumerate(rows):
        if tick:
            a.cycle()
        if tick in (0, 896, 931, 5998):
            saves[tick] = a.snapshot()
        a.compare(row)
        clock = a.word(0x5978)
        if tick < 1400 and clock > previous:
            actual.append(tick)
        previous = clock
    require(actual == [926, 957, 994, 1006, 1026, 1045, 1066, 1086, 1118, 1149,
                       1171, 1195, 1243, 1271, 1288], ('entradas', actual))
    print('LF 42. 6.006 estados, tres actores marinos, dos paseantes y ambas palabras de azar.')
    print('Quince páginas, visita de 901 a 1.305 y límite de aire en 6.005.')

    # Orden en el ciclo 932. Vista del ídolo durante la frase de Nick.
    a.restore(saves[931])
    rows = isla(931, 9, 127, 120)
    while a.tick < 1005:
        a.cycle((9, 586) if a.tick == 931 else None)
        a.compare(rows[a.tick])
        if a.tick in (935, 936, 967, 968):
            check = {935: (255, 123), 936: (1, 186), 967: (255, 0), 968: (255, 216)}
            require((a.var(25), a.word(0x5978)) == check[a.tick], ('superposición', a.tick))
    print('Mirar en 932. Guybrush reemplaza a Nick en 936. La segunda frase se retoma en 968.')

    # La orden que llega en 6.005 gana en la ranura 1. Si se da después,
    # la 11 detiene la marcha antes de que pueda completarse el paso final.
    for at in (897, 898, 902, 903, 904, 905, 920, 921, 922, 923, 931,
               5999, 6000, 6001, 6002, 6003, 6004):
        a.restore(saves[896 if at < 1000 else 5998])
        rows = isla(at-1)
        while a.tick < min(at+4, 6005):
            a.cycle((11, 586) if a.tick+1 == at else None)
        row = rows[-1]
        a.compare(row)
        lifted = (a.tick, 1, 2, 0x2de) in a.events and any(
            t == a.tick and n == 203 and pc == 2 for t, _, n, pc in a.events)
        if at < 1000:
            # Una visita ya iniciada ocupa la ranura 1.
            lifted = any(t == a.tick and n == 203 and pc == 2 for t, _, n, pc in a.events)
        expired = (a.tick, 11, 205, 0x74) in a.events
        require(row[31:33] == [lifted, expired] == [at <= 6001, at > 6001],
                ('prioridad', at, a.tick, lifted, expired))
    print('Once interrupciones de la visita y seis intentos en el límite del aire.')

    for obj, x, y, cycle in ((585, 295, 83, 10), (586, 127, 120, 5), (944, 14, 134, 20),
                             (945, 40, 122, 20), (946, 287, 123, 10), (947, 222, 125, 10),
                             (948, 206, 135, 10), (949, 218, 112, 10), (950, 262, 104, 10)):
        for original, own in ((9, 9), (10, 4), (11, 5)):
            a.restore(saves[0])
            rows = isla(0, own, x, y)
            while a.tick < cycle:
                a.cycle((original, obj) if a.tick == 0 else None)
                row = rows[a.tick]
                a.compare(row)
                require(bool(row[33]) == bool(a.word(0x5978)), ('respuesta', obj, own, a.tick))
    print('Veintisiete órdenes en nueve objetos con movimiento y primer ciclo de la respuesta.')


if __name__ == '__main__':
    contrastar(Path(sys.argv[1]).resolve())
