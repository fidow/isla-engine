"""Carga y seguimiento de cámara del final desde los bloques RO de los discos.

Ejecuta loadRoom, el lector de cabecera y el planificador de la copia.
Se precarga RO en lugar de abrir el archivo desde DOS y se omiten el
repintado, la descarga de la sala previa y las instalaciones de recursos.
"""
from functools import lru_cache
from struct import unpack_from
import subprocess
import sys

from bloques import read_block, children, transform
from tiempos_final import Clock, DS, ROOT, require
from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_IP


@lru_cache(None)
def original_room(disk, number):
    data = (ROOT/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
    for pos, tag, body in children(data, 6):
        if tag == b'LF' and unpack_from('<H', body, 6)[0] == number:
            code, ro = read_block(body, 8)
            require(code == b'RO', number)
            return ro
    raise AssertionError((disk, number))


class Scene(Clock):
    """El intérprete lee HD y resuelve BX, EX y EN a partir de RO en 5000:0000."""
    def __init__(self, *, actors=False, exits=False, objects=False):
        super().__init__()
        self.cpu.mem_map(0x50000, 0x50000)
        self.cpu.mem_write(0x40000+8191, b'\x80')
        self.entrance = 0
        self.trace = []
        self.visits = []
        self.write(0x2fce, 0x8000)
        self.write(0x2276, 0x8200)
        self.write(0x7768, 5)  # SC 1, 0614–0619
        self.write(0x776a, 6)
        self.write(0x7792, 13)
        self.run(0x981, 0x98d)
        self.byte(0x728c, 0)
        self.byte(0x4e5f, 3)
        # 2CA8 sigue inicializando la vista. Se omiten el fundido, la
        # salida, la E/S, las paletas, las imágenes y el redibujo de actores.
        for start, end in ((0x2cad,0x2cc6), (0x2d36,0x2d7c), (0x2e42,0x2e4a),
                           (0x2e90,0x2e9c), (0x2fd1,0x3165), (0x2e4e,0x2e74),
                           (0x2dcd,0x2dd1)):
            if objects and start == 0x2e4e:
                start = 0x2e52  # 3256 prepara los objetos del bloque RO
            if actors and start == 0x2dcd:
                start, end = 0xbb22, 0xbb27  # traje precargado, conservar ajuste del suelo
                self.write(0x4d40, 0x8500)
            if exits and start == 0x2d36:
                start = 0x2d3f if objects else 0x2d3a  # con OC, retirar también los guiones locales
            def shortcut(cpu, at, *_, end=end):
                self.visits.append(at)
                cpu.reg_write(UC_X86_REG_IP, end)
            self.cpu.hook_add(UC_HOOK_CODE, shortcut, begin=start, end=start)

    def start_view(self, room, width, left=0):
        self.write(0x7738, room)
        self.byte(0x4f78, room)
        self.byte(0x4f79, room)
        self.write(0x7752, 160)
        self.write(0x7754, width-160)
        self.write(0x4f74, width//8)
        for addr in (0x7734,0x21dc,0x3950,0x30d2):
            self.write(addr, 160+left)
        self.write(0x394a, left//8)

    def preload(self, room):
        self.dest = room
        ro = original_room(self.records[room,'EN'][0], room)
        self.cpu.mem_write(0x50000, ro)
        self.write(0x8000+room*4, 0)
        self.write(0x8002+room*4, 0x5000)
        parts = {tag:pos+6 for pos, tag, body in children(ro,6)}
        self.entrance = parts[b'EN']
        self.segments[998] = 0x5000
        self.write(0x8000, parts[b'BX'])
        self.write(0x8002, 0x5000)

    def bank(self, room, script):
        """Guiones extra fuera de RO y del segmento de la fuente."""
        addr = 0x8000+0x200*sum(v >= 0x8000 for v in self.segments.values())
        local = script >= 200
        code = self.records[room, f"{'LS' if local else 'SC'}_{script:04}"][2][7 if local else 6:]
        require(len(code)<8192 and addr<0xa000, script)
        self.segments[script] = addr
        self.cpu.mem_write(16*addr, code)

    def common(self):
        for script in (5,6,11,12):
            self.bank(10,script)

    def on_instruction(self, number, pc, base):
        offset = self.entrance if number == 998 else 0
        pc = (pc-offset) & 0xffff
        self.trace.append((self.time,number,pc))
        # SC 6 y 12. No se compone la barra de verbos en esta sonda.
        if number == 6 and pc == 0xb:
            self.jump(0xd)
        elif number == 12 and pc == 0x35:
            self.jump(0x4b)
        else:
            target = self.visit(number, pc, base)
            if target is not None:
                self.jump((offset+target)&0xffff)

    def camera(self):
        self.run(0x1570, 0x16fe)
        return self.word(0x21dc), self.word(0x3950), 8*self.word(0x394a)


# Pies del protagonista y de LeChuck en los cuatro emplazamientos de SC 125.
VENUES = {59:((297,106),(230,105)), 43:((186,133),(124,133)),
          32:((190,134),(136,134)), 83:((185,121),(140,121))}


class Landing(Scene):
    def __init__(self, previous, dest):
        super().__init__()
        self.add(78,125,1,0xde)
        self.bank(78,132)
        self.bank(78,133)
        self.common()
        self.bank(59,205)
        self.start_view(85,320)
        self.preload(dest)
        self.write(0x6262+4, previous)
        self.write(0x6262+6, dest)
        self.byte(0x5be8, 0)
        self.byte(0x5be7+9, previous)
        x, y = VENUES[previous][1]
        self.write(0x3d1a+18, x)
        self.write(0x3d8e+18, y)
        # Regreso de la isla en SC 128 y fin del encuentro del callejón.
        for bit in (453,51):
            self.byte(0x4d44+bit//8, 1 << (bit%8))

    def visit(self, n, pc, _):
        if n == 125:
            return {0x1cb:0x1dd, 0x1e2:8191}.get(pc)
        if n == 132:
            return {0:0xb, 0x27:0x2e, 0x39:0x3d, 0x41:0x45, 0x50:0x54}.get(pc)
        if n == 133:
            return {0:0xa, 0x14:0x1a, 0x2e:0x36}.get(pc)
        if n == 998:
            # Reservas de recursos, efecto de entrada y redibujo del mostrador.
            return {43:{0x27:0x39},59:{0x36:0x3a},83:{0x23:0x27}}.get(self.dest,{}).get(pc)
        if n == 205 and pc == 0:
            return 0xa7  # Los destellos del astillero solo leen la cámara.

    def measure(self):
        points = []
        for _ in range(100):
            self.step()
            points.append(self.camera())
            if self.events[-1][2] == 8191:
                break
        require(self.events[-1][2] == 8191, self.trace[-8:])
        require({(125,0xde),(998,0),(125,0x1dd),(125,0x1e0),(125,0x1e2)}
                <= {(n,pc) for _,n,pc in self.trace}, self.dest)
        require(self.word(0x4f7e)+65536*self.word(0x4f80) == self.entrance, self.dest)
        require(len(set(points)) == 1, (self.dest,points))
        center, target, left = points[0]
        require(center == target == 160+left, points[0])
        coords = tuple((self.word(0x3d1a+2*i), self.word(0x3d8e+2*i)) for i in (1,9))
        require(coords == VENUES[self.dest], (self.dest,coords))
        return left, len(points)


def check(exe=None):
    total = 0
    borders = []
    for dest in VENUES:
        observed = set()
        for previous in VENUES:
            scene = Landing(previous,dest)
            left, frames = scene.measure()
            require(frames == (60 if previous==dest else 81), (previous,dest,frames))
            observed.add(left)
            total += frames
        require(len(observed)==1, observed)
        borders.append(left)
        print(dest, 'ancho', 8*scene.word(0x4f74), 'borde', left, 'pies', VENUES[dest])
    print('16 cambios de sala con', total, 'muestras de cámara')
    if exe:
        result = subprocess.check_output([exe,'--cuarta-parte'], text=True).splitlines()
        game = list(map(int,result[-4:]))
        require(game == borders, ('orden 59, 43, 32, 83', game, borders))
        print('Coinciden las cuatro cámaras de Isla con la carga de SC 125')


if __name__ == '__main__':
    check(sys.argv[1] if len(sys.argv)>1 else None)
