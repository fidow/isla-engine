"""Sala 28. Lámpara, esperas, gestos y sorteos de LS 206–210 en el intérprete local."""
from struct import pack
import subprocess
import sys

from bloques import index_disks, require
from ritmo_melee import ROOT, Scheduler


def camera(s, path):
    # La sonda y el motor reciben el borde izquierdo. El intérprete usa
    # centros de pantalla. Se fuerza un centro anterior distinto para
    # diferenciar WaitForCamera de la espera adicional al imprimir una voz.
    current, destination = path[min(s.tick, len(path)-1)]
    s.word(0x21dc, 160+current)
    s.word(0x3950, 160+destination)
    s.word(0x30d2, 152+current)


def lamp(program, code):
    """LS 206 da dos órdenes por ciclo, aunque la cámara esté en tránsito."""
    from objetos_dos import composite
    expected = []
    s = Scheduler()

    def observe(s, pc):
        if s.tick == 13:
            s.stop = pc
        elif pc in (0x1d, 0x2f):
            require(code[pc:pc+7] == bytes.fromhex('850240ff00ff00'), ('drawObject', pc))
            expected.append((s.tick, s.local(2)))

    # El despachador ejecuta las expresiones, ambos contadores y breakHere.
    # Registrar los dos objetos antes de omitir la escritura en la página VGA.
    s.run(code, 0, None, {0x1d:0x24, 0x2f:0x36}, callback=observe, limit=14)
    require(expected == [(t, obj) for t in range(13) for obj in (335+t%6, 370+t%3)],
            ('órdenes de LS 206', expected))
    data = subprocess.check_output([program, '--lampara'], text=True).splitlines()
    require(len(data) == 37, 'dos vueltas y nuevo comienzo')
    for index, row in enumerate(data):
        tick, pixels = row.split()
        cycle = index//3
        _, rider = expected[2*cycle]
        _, chain = expected[2*cycle+1]
        rgb = composite(28,chain,0,True) + composite(28,rider,0,True)
        require(int(tick) == index+1 and bytes.fromhex(pixels) == rgb, (tick, rider, chain))
    print('LS 206, 26 órdenes, 37 pasos y', len(data)*(8*24+64*48),
          'píxeles RGB de cadena, lámpara y pirata. Restauración en cada paso.')


def pirate(code, path):
    s = Scheduler()
    images = {}

    def observe(s, pc):
        if pc == 5:
            camera(s, path)
        if pc in (7, 0x12):
            images[s.tick] = int.from_bytes(code[pc+1:pc+3], 'little')

    # Se omite la copia de las dos imágenes. Ejecutar el contador de vueltas,
    # la comparación de la cámara, los dos delay y el salto de continuación.
    end = s.run(code, 0, 0x27, {7: 0xe, 0x12: 0x19}, callback=observe, limit=len(path))
    require(code[0x27] == 0xa0 and s.local(0) == 101, ('fin de LS 207', end))
    require(list(images.values()) == [369, 368]*100, 'cien vueltas completas')
    require(end == max(images)+21, ('retardo final', end, max(images)))
    require(all(b-a == 11 for a,b in zip(list(images)[::2],list(images)[1::2])), 'delay(60)')
    current = 368
    result = []
    for t in range(len(path)):
        current = images.get(t,current)
        result.append(current)
    return end,result


class Tables(Scheduler):
    """LS 210 abre sus propias ranuras para LS 208 y 209."""
    def load(self, cpu, addr, size, data):
        from unicorn.x86_const import UC_X86_REG_IP
        slot = self.number(0x6000, 1)
        if slot == 1:
            return super().load(cpu, addr, size, data)
        script = self.number(0x60ca+2*slot)
        require(script in (208,209), ('hijo de LS 210', slot, script))
        self.word(0x7704,0)
        self.word(0x7706,0x5000+(script-208)*0x200)
        cpu.reg_write(UC_X86_REG_IP,0x65a6)


def seats(records, path):
    from bloques import children
    s = Tables()
    index = {k:b for _,k,b in children((ROOT/'MONKEY/000.LFL').read_bytes(),0)}
    classes = index[b'0O'][8:]
    s.cpu.mem_write(s.vm.DS+0x4e00, index[b'0S'][6:7])
    s.cpu.mem_map(0x50000,0x10000)
    for n in (208,209):
        s.cpu.mem_write(0x50000+(n-208)*0x2000, records[28,f'LS_{n:04d}'][2][7:])
    s.word(0x7730+2*163, 8)
    for addr,value in ((0x544c,0xa943de35), (0x5564,0x37a9ed27)):
        s.cpu.mem_write(s.vm.DS+addr, pack('<I', value))
    draws, changes = {}, {}
    poses = [0]*9

    def observe(s, pc):
        if s.tick >= len(path):
            s.stop = pc
            return
        slot = s.number(0x6000,1)
        base = s.local(0)
        if slot == 1:
            # Suministrar la clase de 0O. El ejecutable decide cuándo abrir
            # y cerrar cada ranura, incluidos los dos hijos del mismo ciclo.
            s.skip = {}
            if pc == 0:
                camera(s,path)
            elif pc == 0x16:
                s.skip = {pc:0x1f if classes[4*base]&0x20 else 0x28}
            elif pc == 0x3b:
                draws[s.tick] = base,s.local(2)
            return
        require(base in range(341,366,3), ('mesa',base))
        seat = (base-341)//3
        if s.number(0x60ca+2*slot) == 209:
            # getState lee el cuadro dejado por el último drawObject.
            if pc == 0x0b:
                s.skip = {pc:0x11 if poses[seat] == 0 else 0x2b}
                return
            s.skip = {0x16:0x1d,0x30:0x37}
        else:
            s.skip = {0x10:0x17,0x27:0x2e}
        if pc in s.skip:
            poses[seat] = s.local(1)-base
            require(poses[seat] in range(3), ('vista',base,poses))
            changes.setdefault(s.tick,[]).append((seat,poses[seat]))

    s.run(records[28,'LS_0210'][2][7:], 0, None, callback=observe, limit=len(path)+10)
    require({base for base,delay in draws.values()} == set(range(341,366,3)), 'nueve mesas')
    require({delay for base,delay in draws.values()} == set(range(24,43)), '19 demoras')
    overlaps = sum(len(v)>1 for v in changes.values())
    require(overlaps>0, 'solapamiento de LS 208')
    print(overlaps, 'ciclos con dos órdenes de mesa.')
    return draws,changes


def compare(program, records, path, stop):
    end,frames = pirate(records[28,'LS_0207'][2][7:],path)
    require(end == stop, ('fin de LS 207',end,stop))
    draws,changes = seats(records,path)
    poses = [0]*9
    data = ''.join(f'{left} {goal}\n' for left,goal in path)
    result = subprocess.run([program,'--comensales'], input=data, text=True, capture_output=True, check=True)
    for t,(frame,line) in enumerate(zip(frames,result.stdout.splitlines(),strict=True)):
        for index,pose in changes.get(t,()):
            poses[index] = pose
        expected = frame,*draws.get(t,(0,0)),*poses
        received = tuple(map(int,line.split()))
        require(received == expected, ('ciclo',t,expected,received))
    print(len(path),'ciclos. LS 207 termina en',end,'y LS 210 efectúa',len(draws),'pares de sorteos.')


if __name__ == '__main__':
    records = index_disks(ROOT/'MONKEY')
    lamp(sys.argv[1], records[28,'LS_0206'][2][7:])
    compare(sys.argv[1], records, [(0,0)]*3300, 3200)
    # La cámara y el destino 111 comparten franja. El destino 112 pertenece
    # a la siguiente. En el ciclo 15 la transición a 368 sigue adelante.
    moving = [(104,112 if t<4 or 10<=t<49 else 111) for t in range(3300)]
    compare(sys.argv[1], records, moving, 3217)
