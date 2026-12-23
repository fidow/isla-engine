"""Entregas y menús de retrato en el planificador de la copia local."""
import re
from struct import pack

from bloques import index_disks, require, root
from ritmo_melee import Scheduler


def handover(s, disk):
    # Se observan los puntos de despacho. Aislar el reloj de las órdenes
    # de orientación, animación y escritura del propietario en la escena.
    body = disk[10, 'SC_0010'][2][6:]
    isolated = {0xf: 0x14, 0x14: 0x19, 0x1b: 0x20, 0x24: 0x29, 0x2e: 0x33,
                0x37: 0x3b, 0x3f: 0x43}
    for obj in (0, 333):
        for gesture in (0, 7):
            ticks = s.run(body, 5, 0x43, isolated, {0: obj, 1: 1, 2: 3, 3: gesture})
            times = dict((pc, tick) for pc, tick, _ in s.events)
            require(ticks == 11 and s.local(3) == (gesture or 10), (ticks, s.local(3)))
            require([times[pc] for pc in (0x1b, 0x24, 0x37, 0x3f)] == [2, 5, 8, 11], times)
            require(times.get(0x2e) == (5 if obj else None), times)
    print('SC 10. Cuatro casos. Pasos 6, 15, 24 y 33. Solo se transfiere un objeto distinto de cero.')


def portraits(s, disk):
    # Cada punto de espera tiene un sorteo antes de la cesión. Se hace llegar
    # la elección a la consulta del ciclo 20. El generador pertenece a la copia.
    loops = bytes.fromhex('16640001 80 a8c100 f6ff')
    nmenus = jumps = 0
    for room, script, count, targets in (
            (79, 88, 5, (0x9f, 0x9ff, 0xabf, 0xd0f, 0xf6d, 0x1250)),
            (81, 89, 3, (0x90, 0x5d8, 0x675, 0x76d, 0x927, 0xc29, 0xe81)),
            (82, 90, 1, (0x3da,))):
        body = disk[room, f'SC_{script:04}'][2][6:]
        choices = [m.start() for m in re.finditer(re.escape(loops), body)]
        require(len(choices) == count, (script, choices))
        for pc in choices:
            for a, val in ((0x544c, 0xa943de35), (0x5564, 0x37a9ed27)):
                s.cpu.mem_write(s.vm.DS + a, pack('<I', val))
            def choose(m, addr):
                if addr == pc+5 and m.tick == 20:
                    m.word(0x7730 + 193*2, 120)
            s.word(0x7730 + 193*2, 0)
            require(s.run(body, pc, pc+10, callback=choose) == 20, (script, pc))
            require([t for addr, t, _ in s.events if addr == pc] == list(range(20)), script)
            require((s.number(0x544c, 4), s.number(0x5564, 4)) == (0xf048f7f2, 0x4ca96459), pc)
            nmenus += 1
        # Se entra en la instrucción de salto que se usa al interrumpir.
        # Esto no simula la pulsación física ni la cola de teclado.
        override = [m.start()+2 for m in re.finditer(b'\x58\x01\x18', body)]
        for pc, target in zip(override, targets, strict=True):
            require(s.run(body, pc, target) == 0 and len(s.events) == 2, (script, pc))
            jumps += 1
    print(f'SC 88–90. {nmenus} menús de 20 ciclos y {jumps} saltos de anulación.')


def sign(s, disk):
    body = disk[82, 'SC_0090'][2][6:]
    label = disk[82, 'LS_0202'][2][7:]
    require(s.run(body, 0x2c4, 0x2c8) == 6, 'primera espera del vendedor')
    require(s.run(label, 0, 0x12, {2: 6, 10: 14}) == 14, 'rótulo')
    require([t for pc, t, _ in s.events if pc in (2, 10)] == [2, 8], 'parpadeo')
    for cancel, active, end in ((0, 0, 0x4f1), (1, 0, 0x3e8), (1, 1, 0x3eb)):
        s.word(0x7730+2*5, cancel)
        def setup(m, pc):
            if active and pc == 0x3da:
                m.cpu.mem_write(m.vm.DS+0x6054, b'\x02')
                m.cpu.mem_write(m.vm.DS+0x60b8, b'\x02')
                m.word(0x60ce, 202)
        require(s.run(body, 0x3da, end, callback=setup) == 0, (cancel, active))
    print('SC 90 y LS 202. Rótulo en el paso 24, cada fase dura 18. Tres ramas tras la oferta.')


if __name__ == '__main__':
    records = index_disks(root / 'MONKEY')
    scheduler = Scheduler()
    handover(scheduler, records)
    portraits(scheduler, records)
    sign(scheduler, records)
