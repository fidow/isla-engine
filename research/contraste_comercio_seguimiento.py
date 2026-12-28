"""SC 64 con LS 203 y 205 en el barranco. Composición de la salida de espaldas.

Pasar el ejecutable de contraste_comercio_seguimiento.cpp. La variante 209
se prepara cuando el tendero acaba de llegar al cartel. Los dos órdenes de
ranuras se ensayan por separado para no suponer que un guion siempre precede
a otro en una partida guardada.
"""
import json
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_SP

from bloques import index_disks, require, root
from comercio import LEGS, guide, delay
from contraste_comercio_puente import actor_frames
from ritmo_melee import Scheduler


def deadlines(disk, rows):
    code = disk[30, 'SC_0064'][2][6:]
    for leg in LEGS:
        # Mantener al jugador en otra sala. Omitir solo la colocación del guía
        # y detenerse en la primera instrucción que lo retira al vencer el plazo.
        s = Scheduler()
        ticks = 3*s.run(code, 3, 0x35d, skip={0x282:0x2d2}, local={0:leg[0]}, limit=630)
        actual = tuple(map(int,next(rows).split()))
        require(actual == (leg[0],ticks), ('plazo',actual,ticks))
    print('SC 64. Plazos de las doce etapas coincidentes.')


def retirement(disk, rows):
    code = disk[30, 'SC_0064'][2][6:]
    require(code[0x339:0x33f] == bytes([0x11,11,2,0x11,11,6]), 'poses 2 y 6')
    duration = delay(30, 'SC_0064', 0x33f, 0x343)
    require(duration == 12, 'intervalo de retirada')
    total = 0
    for leg in LEGS:
        if leg[0] not in (218,215,217):
            continue
        _, path = guide(leg)
        x, y, facing = path[-1][:3]
        require(facing == 3, ('de espaldas',leg[0]))
        frames = actor_frames(58, 28, x, y, facing, [(2,0),(6,duration//3)])
        for cycle, (_, reference) in enumerate(frames):
            for tick in range(3):
                values = iter(map(int, next(rows).split()))
                step = cycle*3 + tick
                head = next(values), next(values), next(values)
                require(head == (leg[0],3*len(path)+step,step+1), ('retirada',head))
                actual = dict(zip(values, values, strict=True))
                require(reference and actual == reference,
                        ('píxeles',head,len(actual),len(reference),sorted(actual.items() ^ reference.items())[:4]))
            total += len(reference)
    print('SC 64. Tres retiradas de 12 pasos.',total,'píxeles en los doce ciclos.')


class Sign(Scheduler):
    def __init__(self, disk):
        super().__init__()
        self.child = disk[58, 'LS_0205'][2][7:]

    def load(self, cpu, *args):
        slot = self.number(0x6000, 1)
        if self.number(0x60ca+2*slot) == 205:
            cpu.mem_write(0x40000+slot*0x2000, self.child)
        super().load(cpu, *args)

    def byte(self, at, value):
        self.cpu.mem_write(self.vm.DS + at, bytes([value]))

    def actor(self):
        return (self.number(0x3d1a+22),self.number(0x3d8e+22),self.number(0x4e24+11,1))

    def prepare(self, leg):
        # Cargar solo la salida 668. guide obtiene sus coordenadas con el
        # cargador de objetos y el desplazamiento del bosque ya contrastado.
        (area, x, y, tx, ty, facing), _ = guide(leg, True)
        direction = guide(leg)[1][-1][2]
        scene = json.loads((root/'game/rooms/0058.json').read_bytes())
        woods = json.loads((root/'game/rooms/bosque.json').read_bytes())['209']
        bx = next((root/'src/salas').glob('*/LE/LF_0058/RO/BX')).read_bytes()[6:]
        self.cpu.mem_write(0x48000, bx)
        for i in range(len(scene['areas'])):
            self.cpu.mem_write(0x48000+1+20*i+17, bytes([0 if i in woods['areas'] else 128]))
        for address, value in ((0x2fce,0x5100),(0x5100,0),(0x5102,0x4800),
                              (0x4fc0+22,8),(0x4ffc+22,2),(0x3d1a+22,x),(0x3d8e+22,y),
                              (0x38c2+22,255),(0x4126,668),(0x3fc8,tx),(0x4054,ty),(0x7738,209)):
            self.word(address, value)
        for address, value in ((0x4f78,58),(0x4f79,0),(0x5be7+11,58),(0x4e24+11,direction),
                              (0x3eac,1),(0x40df,facing),(0x456a+668,15),(0x456a+502,31)):
            self.byte(address, value)
        for base in (0x4f54,0x3108,0x3122):
            self.byte(base+11, area)
        for value, base in enumerate((0x1d86,0x6158,0x7250,0x44d6,0x728e), 1):
            self.byte(base+11, value)

    def cross(self, disk, music, reverse):
        self.prepare(next(leg for leg in LEGS if leg[0] == 209))
        # SC 64 ya ordenó el uso del cartel. LS 203 ya abrió la zona 2.
        starts = [(disk[30,'SC_0064'][2][6:],0x31c,{}),(disk[58,'LS_0203'][2][7:],0x17,{})]
        if reverse:
            starts.reverse()
        self.cpu.mem_write(0x8148, b'\xcb')
        self.word(0x7730+2*86, 109)
        self.word(0x7730+2*93, 114)
        opened = []

        def observe(s, pc):
            slot = s.number(0x6000,1)
            script = s.number(0x60ca+2*slot)
            if script in (1,2):
                script = 64 if starts[slot-1][1] == 0x31c else 203
                s.word(0x60ca+2*slot, script)
            # Omitir el dispositivo de sonido y el dibujo del cartel,
            # conservar las esperas, la lectura y escritura de 502 y la marcha.
            if script == 205 and pc == 0:
                s.word(0x7730, int(music))
            s.skip = {0:5,0x17:0x20,0x20:0x27,0x2d:0x34,0x3d:0x3f} if script == 205 else {}
            if script == 203 and pc == 0x28:
                require(s.number(0x456a+502,1) == 15, 'estado de 502')
                opened.append(3*s.tick)

        start = 3*self.run(starts[0][0], starts[0][1], 0x327,
                           callback=observe, parallel=[starts[1]], limit=29)
        require(opened == [66] and start == (66 if reverse else 69), (opened,start))
        require(self.number(0x7730+2*163) == (114 if music else 109), 'selección de tema')
        # 046C despacha guiones antes de que 04AE llame a B81C. Una vez
        # emitida la orden, se aísla la marcha de las demás tareas de sala.
        for tick in range(85):
            if tick >= start and tick % 3 == 0:
                self.cpu.reg_write(UC_X86_REG_SP, 0xf000)
                self.vm.run(0xb81c, 0xb83d, limit=50000)
            yield (209,tick,int(music),int(tick >= opened[0]),*self.actor())


def compare(program):
    disk = index_disks(root/'MONKEY')
    rows = iter(subprocess.check_output([program], text=True).splitlines())
    deadlines(disk, rows)
    retirement(disk, rows)
    for music in (False, True):
        reverse = list(Sign(disk).cross(disk, music, True))
        require(reverse[66][4:] == (154,124,3), 'control de ranuras')
        for reference in Sign(disk).cross(disk, music, False):
            actual = tuple(map(int, next(rows).split()))
            require(reference == actual, ('barranco',actual,reference))
    require(next(rows,None) is None, 'sobran muestras')
    print('209. 170 pasos. Cambio de 502 en 66, primer movimiento en 69. Orden inverso en DOS, 66.')


if __name__ == '__main__':
    compare(sys.argv[1])
