"""Mide cesiones y esperas del gimnasio, del circo, de Carla y de los viajeros.

Se ejecutan las secciones de guion de los discos en el planificador de la copia
aportada. El vídeo, los desplazamientos y la reproducción de audio se aíslan.
"""
from struct import pack
import subprocess
import sys

from unicorn import UC_HOOK_CODE
from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_IP, UC_X86_REG_SP
from pasos import Original, ROOT, require
from bloques import index_disks


class Scheduler:
    def __init__(self):
        self.vm = Original()
        self.cpu = self.vm.cpu
        self.cpu.hook_add(UC_HOOK_CODE, self.load, begin=0x65b8, end=0x65b8)
        self.cpu.hook_add(UC_HOOK_CODE, self.observe, begin=0x6526, end=0x6526)

    def number(self, offset, size=2):
        return int.from_bytes(self.cpu.mem_read(self.vm.DS + offset, size), 'little')

    def word(self, offset, value):
        self.cpu.mem_write(self.vm.DS + offset, pack('<H', value))

    def local(self, index):
        return self.number(0x6240 + 34*self.number(0x6000, 1) + 2*index)

    def load(self, cpu, addr, size, data):
        slot = self.number(0x6000, 1)
        self.word(0x7704, 0)
        self.word(0x7706, 0x4000 + slot*0x200)
        cpu.reg_write(UC_X86_REG_IP, 0x65a6)

    def observe(self, cpu, addr, size, data):
        pc = self.number(0x6f5a) - 1
        self.events.append((pc, self.tick, self.elapsed))
        if self.callback:
            self.callback(self, pc)
        if pc == self.stop:
            cpu.emu_stop()
        elif pc in self.skip:
            # Avanzar al siguiente opcode después de registrar la orden de dibujo.
            self.word(0x6f5a, self.skip[pc])
            cpu.reg_write(UC_X86_REG_IP, 0x652a)

    def run(self, body, start, stop, skip=None, local=None, callback=None, limit=200, parallel=()):
        self.stop, self.skip, self.callback = stop, skip or {}, callback
        self.events = []
        self.elapsed = 0
        self.cpu.mem_write(self.vm.DS + 0x6052, bytes(20))
        self.word(0x7756, 6)
        self.word(0x7732, 1)
        for slot, (code, entry, args) in enumerate([(body, start, local or {}), *parallel], 1):
            self.cpu.mem_write(self.vm.DS + 0x6052 + slot, b'\x02')
            self.cpu.mem_write(self.vm.DS + 0x60b6 + slot, b'\x02')
            self.word(0x60ca + 2*slot, slot)
            self.word(0x6002 + 4*slot, entry)
            self.word(0x6004 + 4*slot, 0)
            self.cpu.mem_write(self.vm.DS + 0x6066 + 4*slot, bytes(4))
            self.cpu.mem_write(self.vm.DS + 0x6240 + 34*slot, bytes(34))
            for index, value in args.items():
                self.word(0x6240 + 34*slot + 2*index, value)
            self.cpu.mem_write(0x40000 + slot*0x2000, code)
        for self.tick in range(limit):
            if self.tick:
                interval = self.number(0x7756)
                self.elapsed += interval
                self.word(0x2ed0, 4*interval)
                self.cpu.reg_write(UC_X86_REG_SP, 0xf000)
                self.vm.run(0x3e8, 0x423)
            self.cpu.reg_write(UC_X86_REG_SP, 0xf000)
            self.cpu.emu_start(0x649c, 0x64d7, count=50000)
            if self.events and self.events[-1][0] == self.stop:
                return self.tick
            require(self.cpu.reg_read(UC_X86_REG_IP) == 0x64d7,
                    ('despacho', self.tick, self.events[-4:]))
        raise AssertionError((hex(start), hex(stop), self.events[-4:]))


def flags(body, program):
    # EN instala primero LS 200(624) y a continuación LS 200(627). Cada uno
    # consume el registro al despertar, no al dibujar.
    s = Scheduler()
    seeds = (0xa943de35, 0x37a9ed27)
    for address, seed in zip((0x544c, 0x5564), seeds):
        s.cpu.mem_write(s.vm.DS + address, pack('<I', seed))
    draws, rolls = [[], []], []
    cycles = 180

    def observe(s, pc):
        if s.tick >= cycles:
            s.stop = pc
        elif pc in (0x1b, 0x3d):
            slot = s.number(0x6000, 1) - 1
            draws[slot].append((s.tick, s.local(1 if pc == 0x1b else 3)))
        elif pc in (0x30, 0x52):
            rolls.append((s.tick, s.local(0), s.local(4), s.number(0x544c, 4), s.number(0x5564, 4)))

    s.run(body, 0, None, {0x1b:0x22, 0x3d:0x44}, {0:624}, observe,
          parallel=[(body, 0, {0:627})])
    for i, events in enumerate(draws):
        require([v - 624 - 3*i for t, v in events] == [[0, 1, 2, 1][n % 4] for n in range(len(events))],
                ('secuencia', i))
        require({b[0]-a[0] for a, b in zip(events, events[1:])} == {2,3,4}, ('intervalos', i))
    require(all(a[1] < b[1] for a, b in zip(rolls, rolls[1:]) if a[0] == b[0]), 'orden')
    print('LS 200, sala 52.', len(rolls), 'sorteos. Ciclos de dibujo', draws[0][:5], draws[1][:5])
    if not program:
        return
    out = subprocess.run([program], input=f'52 0 0 0 0 0 0 {cycles}\n',
                         text=True, capture_output=True, check=True)
    require(len(out.stdout.splitlines()) == cycles, 'muestras de banderines')
    for t, line in enumerate(out.stdout.splitlines()):
        fields = line.split()
        if t:
            first, _, second, _, a, b = map(int, fields[2:])
        else:
            first, second, (a, b) = 0, 0, seeds
        actual = (624 + [0,1,2,1][first], 627 + [0,1,2,1][second], a, b)
        frames = [next(frame for time, frame in reversed(seq) if time <= t) for seq in draws]
        rng = next((r[3:] for r in reversed(rolls) if r[0] <= t), seeds)
        require(actual == (*frames, *rng), (t, actual, frames, rng))
    print('Motor propio y edición original.', cycles, 'ciclos de ambos objetos y registros coincidentes.')


def gym_door(sc, door):
    s = Scheduler()
    # La búsqueda de entradas se hace en 697E. En AA56 se suministra la
    # dirección de OC 592 sin cargar los demás objetos de la sala 43.
    s.cpu.mem_write(0x4f000, door)

    def lookup(cpu, addr, size, user):
        s.word(0x38dc, 0)
        s.word(0x38de, 0x4f00)
        cpu.reg_write(UC_X86_REG_AX, 1)
        cpu.reg_write(UC_X86_REG_IP, 0xaa69)

    s.cpu.hook_add(UC_HOOK_CODE, lookup, begin=0xaa56, end=0xaa56)
    s.word(0x34ba, 0)
    s.word(0x34bc, 0)
    for verb, pc in ((1,0x24), (2,0), (8,0x28), (90,0x2c)):
        s.run(sc(10,2), 0x16a, 0x171, local={0:verb,1:592,3:1})
        require(s.number(0x7730) == pc, ('OC 592', verb))

    def stand(s, pc):
        # Objeto de la sala, protagonista ya en el destino de OC 713.
        if pc == 0x1a3:
            s.word(0x7730, 15)
        if pc == 0x1e4:
            s.word(0x7730, 0)

    skip = {0x19e:0x1a3,0x1d4:0x1d9,0x1dd:0x1e4}
    s.run(sc(10,2), 0x16a, 0x1f2, skip, {0:2,1:592,3:1}, stand)
    require(sc(10,2)[0x1f2:0x1f8] == bytes.fromhex('42 03 81 00 40 ff'), 'chainScript')
    s.run(sc(10,3), 0, 0x10e, local={0:2})
    require(sc(10,3)[0x110:0x128] == b'Eso no parece funcionar.', 'SC 3, 010E')
    print('OC 592, Cerrar. SC 2 en 01F2 conduce a SC 3 en 010E.')


def choices(sc, ls):
    for body, start, stop, draw in ((sc(88,76),0x19,0x28,0x1e), (sc(88,77),0x19,0x28,0x1e),
                                    (ls(49,200),0x36c,0x37b,0x371)):
        for duration in (0,1,3,7):
            s = Scheduler()

            def waiting(s, pc):
                if pc == 0xfe:
                    s.word(0x7736, int(s.tick < duration))

            # Solo se sustituye el estado del mensaje. Los sorteos, las
            # cesiones, la escritura de 193 y el despacho los hace el original.
            skip = {0xf7:0xfe, 0x102:0x105}
            s.run(sc(10,14), 0xf2, stop, skip, {0:1,1:120}, waiting, parallel=[(body,start,{})])
            require(s.tick == duration+2 and s.number(0x7730+386) == 120, 'Var 193')
            require([t for p,t,d in s.events if p == draw] == list(range(duration+2)), s.events)
    print('SC 14, SC 76/77 y LS 200. Doce elecciones con dos cesiones después de la voz.')


def inventory(body):
    s = Scheduler()
    for slot in range(6):
        for obj in (331,333,334,1):
            for verb in (3,8,10):
                for waiting in (0,1):
                    s.word(0x7730+2*107,verb)
                    s.word(0x7730+2*(134+slot),obj)
                    s.word(0x7730+2*110,waiting)
                    accepted = obj==333 and verb==8 and not waiting
                    s.run(body,0,0x21 if accepted else 0x128,local={0:1,1:101+slot})
                    require((s.events[-1][0]==0x21)==accepted, (slot,obj,verb,waiting))
                    if accepted:
                        require(s.number(0x7730+2*108)==333,'uso')
    for actor in (0,3,4,5):
        for obj in (331,333,334,1,0):
            s.word(0x7730+2*107,3)
            s.word(0x7730+2*108,obj)
            accepted = actor in (3,4) and obj!=0
            reached = 0x39 if obj==333 else 0x90
            skip = {0x13:0x1a,0x21:0x30}
            s.run(body,0,reached if accepted else 0xde,skip,local={0:2,3:actor})
            require(s.tick==(2 if accepted else 0),'giro')
    print('LS 200 del circo. 144 combinaciones de inventario y 20 entregas.')


def captions(sc, ls):
    from reloj_mirador import DS, message_clock
    for script, offset, foot_x, foot_y, expected, time in [
        (ls(51,202),0xf,327,121,(215,41,1),None),
        (ls(51,202),0x1d,327,121,(160,8,255),None),
        (ls(51,205),0xc,100,110,(80,30,3),None),
        (ls(51,207),0x24,100,110,(80,30,3),None),
        (sc(43,57),0x140b,0,0,(10,10,255),54),
        (sc(43,57),0x147e,0,0,(10,10,255),60),
        (sc(61,58),0x20,0,0,(240,8,255),None),
        (sc(61,61),0x2f,0,0,(240,8,255),None),
    ]:
        cpu, records, run, word, glyphs = message_clock()

        def w(k, v):
            cpu.mem_write(DS+k, pack('<H', v))
        w(0x7732, 1)
        w(0x779c, 65536-80)
        w(0x3d1c, foot_x)
        w(0x3d90, foot_y)
        cpu.mem_write(0x40000, script)
        cpu.mem_write(DS+0x6f5a, pack('<HH', offset, 0x4000))
        w(0x4ec2, 65535)
        w(0x7762, 255)
        run(0x64fe, 0xa309)
        w(0x21dc, 272)
        run(0xa309, 0xa36e)
        point = word(0x5108), word(0x536c), word(0x7762)
        print(hex(offset), 'centro, altura y actor', point)
        require(point == expected, (hex(offset), point))
        if time:
            w(0x6fa2, 0)
            w(0x6fa4, 0x4800)
            cpu.mem_write(0x48006, (ROOT/'MONKEY/904.LFL').read_bytes()[21:])
            cpu.mem_write(DS+0x563f, b'\x04')
            cpu.mem_write(DS+0x3246, b'\x01')
            cpu.mem_write(DS+0x6156, b'\0')
            w(0x3e92, word(0x7262))
            glyphs.clear()
            run(0xa422, 0xa4f2)
            steps = (word(0x5978) + 5)//6 * 3
            print('SC 57', hex(offset), len(glyphs), word(0x5978), 'unidades', steps, 'pasos')
            require(steps == time, (offset, steps))


def guards(disk, sc):
    gym = sc(43,57)
    for begin, end in [(0x57b,0x744),(0x1016,0x1d90)]:
        s = Scheduler()
        require(gym[begin:begin+3] == b'\x58\x01\x18', hex(begin))
        require(s.run(gym, begin+2, end) == 0, 'salto de Escape')
    for start, end, expected in (
        (0x398,0x39c,6), (0x39f,0x3a3,11), (0x1331,0x1335,6), (0x135e,0x1362,11),
        (0x140a,0x140b,1), (0x142e,0x142f,1), (0x147d,0x147e,1), (0x14bb,0x14bc,1),
        (0x1526,0x152a,11), (0x18de,0x18e2,11), (0x190f,0x1913,11), (0x19aa,0x19ae,6),
        (0x1bc9,0x1bcd,11), (0x1c6a,0x1c6e,6), (0x1c7a,0x1c7e,6), (0x1cf2,0x1cf6,6),
        (0x1dda,0x1ddb,1)):
        require(s.run(gym, start, end) == expected, (hex(start), s.events))
    print('SC 57. Dos destinos de Escape y diecisiete intervalos.')
    for news in (True, False):
        s = Scheduler()
        s.word(0x4f78,61)
        s.cpu.mem_write(s.vm.DS+0x5bec,b'\x3d')
        if news:
            s.run(sc(61,61),0x337,0x33c)
        def setup(s,pc):
            if not news and pc == 0x55:
                s.word(0x60ca+2,136)
        s.run(disk[61,'EN'][2][6:],0x55,0x73,{0x5d:0x64,0x70:0x73}, callback=setup)
        require(s.number(0x5bec,1) == (0 if news else 61), ('EN 61', news, s.events))
        if news:
            require(s.run(sc(61,61),0x56f,0x576)==0, 'espera con Carla ausente')
        s.word(0x7730+51*2,int(news))
        s.run(sc(61,136),0x41,0x4b if news else 0xa3)
    print('EN 61. La noticia retira al actor 5 antes de la orden de marcha. SC 136 lo conserva.')
    s = Scheduler()
    require(s.run(disk[85,'EN'][2][6:],0x144,0x149,{0x145:0x148}) == 2, 'SC 24')
    def limit(s, pc):
        if s.tick == 24:
            s.stop = pc
    s.run(sc(10,24),0,None,{4:0x73},callback=limit)
    require([t for p,t,d in s.events if p==0]==list(range(24)), 'SC 24')
    print('EN 85 y SC 24. Un sorteo por ciclo desde la primera cesión.')


def walk_limits(disk, ls):
    # La sonda de marcha aplica el límite antes de avanzar. Ejecutar aquí
    # las órdenes que lo eligen, incluidas las dos direcciones del atajo.
    for body, start, end in ((disk[85,'EN'][2][6:],0xa8,0xb1),
                             (ls(85,203),0xe,0x15),
                             (disk[85,'OC_0994'][2],0x37,0x3e)):
        s = Scheduler()
        s.word(0x4f78,85)
        s.word(0x5be8,85)
        s.run(body,start,end)
        require((s.number(0x4fc2),s.number(0x4ffe)) == (2,2), ('velocidad 85',start))
    print('Sala 85. Límite (2,2) en EN, LS 203 y OC 994.')
    # LS 203 cambia de bucle al pasar entre las zonas 7 y 8.
    for zones in (range(17),range(16,-1,-1),(7,8,7,8,0,9)):
        s = Scheduler()
        s.word(0x4f78,52)
        s.word(0x5be8,52)
        result = []
        def check(s,pc):
            if s.tick == len(zones):
                s.stop = pc
            elif pc in (0,0x17,0x2b):
                s.cpu.mem_write(s.vm.DS+0x4f55,bytes([zones[s.tick]]))
            elif pc in (0x16,0x2a):
                result.append((s.number(0x4fc2),s.number(0x4ffe)))
        s.run(ls(52,203),0,None,callback=check)
        require(result == [(8,2) if z<=7 else (16,8) for z in zones], ('velocidad 52',zones,result))
    print('Sala 52. 40 ciclos de LS 203 con zonas 0 a 16 y cambios repetidos entre 7 y 8.')


def main():
    disk = index_disks(ROOT/'MONKEY')
    def ls(room, number):
        return disk[room, f'LS_{number:04}'][2][7:]

    def sc(room, number):
        return disk[room, f'SC_{number:04}'][2][6:]

    require(sc(10, 1)[0x760:0x765] == bytes.fromhex('1a13000600'), 'SC 1')
    s = Scheduler()
    flags(ls(52, 200), sys.argv[1] if len(sys.argv)>1 else None)
    gym_door(sc, disk[43, 'OC_0592'][2])
    choices(sc, ls)
    inventory(ls(51,200))
    captions(sc, ls)
    guards(disk, sc)
    walk_limits(disk, ls)
    require(s.run(disk[85, 'EN'][2][6:], 0x14e, 0x152) == 21, 'rótulo del mapa')
    for zone, x in ((4,210), (6,200), (6,201), (6,210)):
        s.word(0x4f78, 52)
        s.word(0x5be8, 52)
        s.word(0x7740, 12)
        s.word(0x3d1c, x)
        s.cpu.mem_write(s.vm.DS + 0x4f55, bytes([zone]))
        s.run(ls(52,202), 0, 0x1e if zone == 6 else 0x2b, {0x18:0x1c,0x1c:0x1e})
        require(sum(p in (0x18,0x1c) for p,t,d in s.events) == 2*(zone==6 and x>200), (zone,x))
    print('LS 202, sala 52. Detener actor y cancelar frase requiere zona 6 y X > 200.')
    for address in (0x4f78,0x5be8,0x5bea):
        s.word(address, 58)
    for x, y in ((0,0),(40,40),(41,39),(-40,-39),(39,41),(45,60)):
        s.word(0x3d1c, 160)
        s.word(0x3d90, 85)
        s.word(0x3d20, 160+x)
        s.word(0x3d94, 85+y)
        s.run(ls(58,202), 0x1d, 0x24, local={0:3})
        require(s.number(0x7730) == max(abs(x),abs(y)), (x,y))
    print('LS 202, sala 58. Distancia máxima por eje en seis parejas, incluidos 40 y 41.')
    hits = ls(43, 200)
    require(s.run(hits, 0, 0x22, {5:9, 9:11, 12:16}) == 9, 'golpes')
    at = [tick for pc, tick, _ in s.events if pc == 9]
    require(at == [0,2,4,5,7], at)
    print('LS 200, puerta del gimnasio. Golpes en ciclos', at, 'fin', s.tick)
    for code, start, stop, expected in [
        (sc(43,57),0xa2,0xa6,6), (sc(43,57),0x1de6,0x1dea,6),
        (sc(61,58),0x12,0x16,6), (sc(61,58),0xee,0xf2,2),
        (sc(61,61),0x2b,0x2f,6), (sc(61,61),0x78,0x7c,2),
        (sc(61,136),0x72,0x86,20), (sc(61,136),0xcb,0xcf,11),
        (sc(61,136),0x22d,0x231,6), (sc(61,136),0x252,0x256,6),
        (sc(61,136),0x26a,0x26e,6), (sc(61,136),0x277,0x27b,11),
        (ls(51,200),0x30,0x32,2), (ls(51,200),0x4d,0x56,11),
        (ls(51,200),0x7c,0x81,5), (ls(51,202),0x19,0x1d,4),
        (ls(51,207),0xe40,0xe43,3), (ls(51,207),0xede,0xee1,3),
        (ls(51,207),0xeee,0xef3,5), (ls(58,202),0x17,0x1d,6),
        (ls(58,202),0x46,0x4b,5),
    ]:
        require(s.run(code, start, stop) == expected, (hex(start), s.events))
    print('SC 57, 58, 61, 136 y LS de la carpa y bosque. 21 intervalos,',
          'delay(10,30,60) consume 2, 6 y 11 ciclos.')
    for units in range(0,121,30):
        cycles = s.run(ls(85,202), 0x1d3, 0x1d7, local={6:units})
        require(cycles == 2 + units//6, (units, cycles))
        print('LS 202, sala 85.', units, 'unidades y una cesión.', cycles, 'ciclos')
    for units in range(6,17):
        require(s.run(ls(51,201), 0xd, 0x10, local={0:units}) == units//6 + 1, units)
    for units in range(61):
        require(s.run(ls(58,202), 4, 7, local={1:units}) == units//6 + 1, units)

    brothers = []
    def place(s, pc):
        if pc == 0x42:
            brothers.append((s.elapsed, s.local(1), s.local(2), s.local(3)))
    require(s.run(ls(51,208), 0, 0x64, {0xa:0x10,0x42:0x4e,0x59:0x5f}, callback=place) == 14, s.events)
    require(brothers == [(i-1,100+8*i,115+12*i,110+2*i) for i in range(1,15)], brothers)
    require(s.number(0x7756) == 6 and s.elapsed == 14, 'restauración del intervalo')
    print('LS 208, 14 desplazamientos en', s.elapsed, 'unidades.', brothers[0], brothers[-1])

    fall = []
    def place_stunt(s, pc):
        if pc in (0x9b,0xb6):
            fall.append((s.tick, s.local(0)))
    skip = {0x4e:0x57,0x5c:0x68,0x69:0x6f,0x70:0x76,0x77:0x7d,0x7e:0x84,
            0x85:0x89,0x9b:0xa1,0xb6:0xbc,0xc7:0xca}
    require(s.run(ls(51,203), 0x31, 0xcb, skip, callback=place_stunt) == 56, s.events)
    require(fall == list(enumerate((51,53,56,60,65,70,75,80,85,90,95,100,105),42)), fall)
    print('LS 203, salida en el ciclo 34, retirada del casco en el 56. Caída', fall)


if __name__ == '__main__':
    main()
