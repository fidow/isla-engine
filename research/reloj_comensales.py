"""Sala 28. Esperas de cámara y sorteos de LS 207 y 210 en el intérprete local."""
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


def seats(code, path):
    s = Scheduler()
    s.word(0x7730+2*163, 8)
    for addr,value in ((0x544c,0xa943de35), (0x5564,0x37a9ed27)):
        s.cpu.mem_write(s.vm.DS+addr, pack('<I', value))
    draws = {}

    def observe(s, pc):
        if pc == 0:
            if s.tick >= len(path):
                s.stop = pc
            else:
                camera(s,path)
        elif pc == 0x3b:
            draws[s.tick] = s.local(0),s.local(2)

    # De la consulta de clase a la expresión de espera. Aislar el control
    # de la mesa sin arrancar LS 208/209 ni los sorteos de fuego o cocina.
    s.run(code, 0, 0x41, {0x16: 0x2e}, callback=observe, limit=len(path)+10)
    require({base for base,delay in draws.values()} == set(range(341,366,3)), 'nueve mesas')
    require({delay for base,delay in draws.values()} == set(range(24,43)), '19 demoras')
    return draws


def compare(program, records, path, stop):
    end,frames = pirate(records[28,'LS_0207'][2][7:],path)
    require(end == stop, ('fin de LS 207',end,stop))
    draws = seats(records[28,'LS_0210'][2][7:],path)
    data = ''.join(f'{left} {goal}\n' for left,goal in path)
    result = subprocess.run([program,'--comensales'], input=data, text=True, capture_output=True, check=True)
    for t,(frame,line) in enumerate(zip(frames,result.stdout.splitlines(),strict=True)):
        expected = frame,*draws.get(t,(0,0))
        received = tuple(map(int,line.split()))
        require(received == expected, ('ciclo',t,expected,received))
    print(len(path),'ciclos. LS 207 termina en',end,'y LS 210 efectúa',len(draws),'pares de sorteos.')


if __name__ == '__main__':
    records = index_disks(ROOT/'MONKEY')
    compare(sys.argv[1], records, [(0,0)]*3300, 3200)
    # La cámara y el destino 111 comparten franja. El destino 112 pertenece
    # a la siguiente. En el ciclo 15 la transición a 368 sigue adelante.
    moving = [(104,112 if t<4 or 10<=t<49 else 111) for t in range(3300)]
    compare(sys.argv[1], records, moving, 3217)
