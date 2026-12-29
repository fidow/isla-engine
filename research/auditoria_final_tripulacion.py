"""Comparación de LS 205–209 en LF 70 con la vuelta del motor.

Guiones y tablas de la copia local. Se omiten el gestor de memoria, el dibujo
de cada glifo, los cambios de escena y el fundido. Se ejecutan la maquetación,
el reloj de texto, las órdenes de marcha, B81C y B83E. Se inyecta el verbo
elegido en la ranura de entrada. Las partidas de ruta_vga_final usan el ratón
y el teclado reales y comprueban además la llegada al muelle.
"""
from struct import pack
import subprocess
import sys

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_DX, UC_X86_REG_DI, UC_X86_REG_IP

from auditoria_final_camara import Scene, DS, ROOT, require
from contraste_final_navegante import actor, costume


class ReturnGroup(Scene):
    def __init__(self, script, absent):
        super().__init__(actors=True, objects=True)
        self.absent = absent
        self.line = None
        self.pool = 0
        self.cpu.mem_write(DS+0x769c, bytes([0, 109, 110, *range(120, 129)]))
        self.cpu.hook_add(UC_HOOK_CODE, self.reserve, begin=0x5778, end=0x5778)
        for a in (0x56dc, 0xb6ac, 0xb75e, 0xacaa):
            self.cpu.hook_add(UC_HOOK_CODE, self.omit, begin=a, end=a)
        self.write(0x742a, 2)
        self.write(0x779c, -80)
        raw = (ROOT/'MONKEY/902.LFL').read_bytes()
        self.cpu.mem_write(0x79006, raw[21:])
        self.cpu.mem_write(DS+0x2f01, raw[6:21])
        self.write(0x6f92+8, 0)
        self.write(0x6f94+8, 0x7900)
        self.cpu.hook_add(UC_HOOK_CODE, self.speech, begin=0xa47c, end=0xa47c)
        for i in (4, 5, 7, 8):
            self.byte(0x4e24+i, 2)
        self.add(70, 201, 3)
        self.add(70, script, 1)
        if script == 205:
            # Sólo se suprime Name de Herman. El resto de ActorOps se ejecuta.
            self.cpu.mem_write(0x42009, b"\xff")
        self.cpu.mem_write(0x42000+8180, b'\x80')
        for n in (207, 208, 209):
            self.bank(70, n)
        for n in (14, 32):
            self.bank(10, n)
        self.preload(70)
        self.start_view(70, 320)
        actor(self, 0, 5 if script==205 else 3, 1)
        self.write(0x3d1c, 87 if script==205 else 124)
        self.write(0x3d90, 98)
        self.write(0x2fce, 0x8000)
        self.write(0x4f8a, self.word(0x8000))
        self.run(0x3256, 0x3560)
        for suit, addr in [(2,0x6000), (13,0x6400), (25,0x6700), (54,0x6a00), (75,0x7000)]:
            self.cpu.mem_write(16*addr, costume(suit))
            self.write(0x5200+4*suit, 0)
            self.write(0x5202+4*suit, addr)
        self.write(0x4fc2, 8)
        self.write(0x4ffe, 2)
        self.write(0x7730+2*278, int(absent))
        self.byte(0x456a+745, 15)
        self.byte(0x456a+923, 15)
        self.cpu.mem_write(DS+0x544c, pack('<I', 0xa943de35))
        self.cpu.mem_write(DS+0x5564, pack('<I', 0x37a9ed27))

    def omit(self, cpu, *_):
        cpu.reg_write(UC_X86_REG_IP, 0x65a6)

    def reserve(self, cpu, *_):
        require(self.pool < 224, 'reserva de rótulos')
        cpu.reg_write(UC_X86_REG_AX, 0)
        cpu.reg_write(UC_X86_REG_DX, 0x9200+0x10*self.pool)
        self.pool += 1
        self.omit(cpu)

    def speech(self, *_):
        # 9EB4 ha partido las líneas y A309 ha fijado la posición.
        index = self.read(0x6156)
        raw = bytes(self.cpu.mem_read(DS+0x2fd2+index, 240)).split(b'\0')[0].split(b'\xff\3')[0]
        words = raw.decode('cp850').replace('\x0f', '™')
        self.line = (self.word(0x7762), self.word(0x5108), self.word(0x536c), words)
        require(self.read(0x563f)==2, 'fuente de diálogo')

    def trigger(self, command):
        slot = 5
        require(not self.read(0x6052+slot), 'ranura de respuesta ocupada')
        run = 209 if self.word(0x7770)==209 else 14
        self.byte(0x6052+slot, 2)
        self.byte(0x60b6+slot, 2)
        self.write(0x60ca+2*slot, run)
        self.write(0x6002+4*slot, 0)
        self.write(0x6004+4*slot, 0)
        self.write(0x6240+34*slot, 1)
        self.write(0x6242+34*slot, command)

    def read(self, address):
        return self.cpu.mem_read(DS+address, 1)[0]

    def visit(self, n, pc, base):
        # Los pies de Guybrush y la presencia de Bob se fijan al terminar
        # LS 204. No se repiten ni su conversación ni la retirada.
        if n==201 and pc==0x2a:
            if self.absent:
                self.byte(0x5be7+6, 0)
            else:
                self.byte(0x4e24+6, 0)
            return 0x41
        if n==205:
            return {0xa:0x1d, 0xb1:0xb3, 0x179:0x17a,
                    0x2d:0x2f, 0xaa:0xab, 0x7b1:8180}.get(pc)
        if n==206:
            return {0x3b4:0x3b9, 0x45b:8180}.get(pc)

    def step(self):
        if self.time:
            self.cpu.reg_write(UC_X86_REG_DI, 6)
            self.run(0x423, 0x42f)
        self.run(0x434, 0x442)
        super().step()

    def move(self):
        self.run(0xb81c, 0xb83d)
        self.write(0xf000, 0x7000)
        self.write(0xf002, 0)
        self.run(0xa2cc, 0x7000)

    def sample(self):
        self.run(0xb83e, 0xb8b4)
        size = sum(self.read(0x5be7+i)==70 for i in range(1,13))
        row = [int.from_bytes(self.cpu.mem_read(DS+a,4), 'little') for a in (0x544c, 0x5564)]
        for j in range(size):
            i = self.word(0x5018+2*j)
            row.extend((i, self.word(0x3d1a+2*i), self.word(0x3d8e+2*i), self.read(0x4e24+i)))
        row.append(0)
        if self.read(0x4ddd):
            speaker, x, y, text = self.line
            row.extend((speaker, x, y, *map(ord, text)))
        return tuple(row)

    def run_case(self, orders):
        rows = []
        for t in range(1600):
            if t in orders:
                self.trigger(orders[t])
            self.step()
            if (t,205,0x7b1) in self.trace or (t,206,0x45b) in self.trace:
                return rows
            self.move()
            rows.append(self.sample())
        raise AssertionError((orders, self.trace[-8:]))


def check(exe):
    cases = [
        (205, False, {195:122}),
        (205, False, {160:120, 195:122}),
        (205, False, {165:120, 195:123, 305:121, 500:122}),
        (205, False, {195:120, 300:121, 495:123, 580:122}),
        *((205, True, {100:120, 175:verb, 305:122}) for verb in range(120, 124)),
        (206, False, {88:120}),
        (206, True, {88:120}),
        (206, False, {88:122, 305:120}),
        (206, False, {88:121, 305:122, 510:120}),
        (206, False, {600:120}),
    ]
    total = 0
    for script, absent, orders in cases:
        model = ReturnGroup(script, absent)
        original = model.run_case(orders)
        commands = f'{script} {int(absent)} {len(original)+20} {len(orders)}\n'
        commands += ''.join(f'{t} {v}\n' for t, v in orders.items())
        raw = subprocess.check_output([exe], input=commands, text=True).splitlines()
        end = raw.pop()
        current = [tuple(map(int, row.split())) for row in raw]
        case = (script, absent, orders)
        for j, (a, b) in enumerate(zip(original, current)):
            require(a==b, (case, j, 'VGA', a, 'Isla', b))
        require(len(current)==len(original) and end==f'- {len(original)}', (case, len(original), end))
        print('LS', script, 'sin Bob' if absent else 'con Bob', orders, len(original), 'ciclos')
        total += len(original)
    print(len(cases), 'recorridos y', total, 'muestras de posiciones, rumbo, orden y diálogo')


if __name__ == '__main__':
    check(sys.argv[1])
