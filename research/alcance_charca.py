"""LF 40. Selección de la cuerda y respuesta de SC 2, OC 583 y SC 3.

Uso desde la raíz: python -B research/alcance_charca.py [prueba_debug.exe]
Las seis instantáneas varían solo las clases que afectan a findObject.
La marcha se mide aparte. Al despachar la orden los pies ya están en destino.
"""
from collections import Counter
from struct import pack
import subprocess
import sys

from unicorn.x86_const import UC_X86_REG_AX

from bloques import children, require
from cancelacion_respuestas import Orders
from fuentes_comercio import DS, source
from marcha import prepare, order
from seleccion_dos import SeleccionDOS


def selections(m, exe):
    # SC 164 oculta la nota. SC 44 cambia los dos pares de objetos.
    # El código 50 de pickupObject en OC 582 activa la clase 24 en 7AC3.
    require(source(m.blocks, 40, 'OC_0297')[0x28:0x2e] == bytes.fromhex('0a a4 01 29 01 ff'), 'nota')
    require(source(m.blocks, 20, 'SC_0164')[0x81:0x88] == bytes.fromhex('dd 00 40 01 98 00 ff'), 'SC 164')
    require(source(m.blocks, 40, 'OC_0582')[0x52:0x55] == bytes.fromhex('50 46 02'), 'coger 582')
    require(m.cpu.mem_read(0x7ac3, 5) == bytes.fromhex('80 8f 8c 22 80'), 'clase 24')
    changes = {583:152, 572:152, 584:24, 582:24}
    raw = source(m.blocks, 15, 'SC_0044')
    require(raw[0x16b:0x187] == b''.join(pack('<BHBHB', 0x5d, n, 1, k, 255)
                                          for n, k in changes.items()), 'SC 44')
    rows = subprocess.check_output([exe, '--charca']).splitlines() if exe else None
    if rows is not None:
        require(len(rows) == 6*144, len(rows))
    count = 0
    for wet, taken in ((False, False), (True, False), (True, True)):
        for note in (False, True):
            scene = SeleccionDOS(40)
            if note:
                scene.clase(297, 24, True)
            if wet:
                for n, k in changes.items():
                    scene.clase(n, 24, k == 152)
            if taken:
                scene.clase(582, 24, True)
            counts = Counter()
            for y in range(144):
                ids = [scene.hit(x, y) for x in range(320)]
                counts.update(ids)
                if rows is not None:
                    actual = list(map(int, rows[count].split()))
                    for x, (original, current) in enumerate(zip(ids, actual, strict=True)):
                        require(original == current, (wet, taken, note, x, y, original, current))
                count += 1
            require(counts[583] == (0 if wet else 256), counts)
            require(counts[572] == (0 if wet else 1536), counts)
            require(counts[582] == (192 if wet and not taken else 0), counts)
            require(counts[584] == (512 if wet else 0), counts)
            require(counts[297] == (0 if note else 384), counts)
            print('Agua, cuerda recogida, nota leída', wet, taken, note, dict(sorted(counts.items())))
    print('4980.', 320*count, 'posiciones', 'comparadas con el motor' if exe else 'solo en DOS')


def setup(m):
    # La orden de marcha recibe el punto del OC, no el del ratón.
    scene = SeleccionDOS(40)
    require((scene.hit(207,45), scene.hit(192,24)) == (583,572), 'objetos superpuestos')
    require(source(m.blocks, 40, 'EN')[0x7f:0x83] == bytes.fromhex('30 01 02 00'), 'zona seca')
    rope = source(m.blocks, 40, 'OC_0583')
    require(rope[13:17] == pack('<HH', 198, 36) and rope[0x1e:0x21] == bytes.fromhex('0a 03 ff'), 'OC 583')
    trials = [(92,121,0,14), (198,142,2,11), (198,121,2,1), (152,125,2,6)]
    for x, y, zone, cycles in trials:
        path = order(prepare(x, y, 1, 40, zone), 198, 36)
        require(len(path) == cycles and path[-1][:2] == (198,121), (x, y, path))
    print('Marcha a (198,36). Cuatro llegadas a (198,121) en 14, 11, 1 y 6 ciclos')

    # Orders prepara los textos y la barra de verbos. Reemplazar la sala
    # de su ensayo inicial y cargar los dos guiones adicionales residentes.
    for n, seg in ((2,0x4100),(8,0x4400),(23,0x4900)):
        m.resident(n,seg, m.blocks[10,f'SC_{n:04}'][2])
    c = m.cpu
    c.mem_write(DS + 0x4f78, bytes([40,40]))
    m.var(4,40)
    m.write(0x5be8,40)
    c.mem_write(0xd0000, scene.room)
    c.mem_write(DS + 0xe000 + 40*4, pack('<HH', 0, 0xd000))
    m.run(0x3256,0x3560)
    bx = next(p+6 for p,t,b in children(scene.room,6) if t == b'BX')
    m.put(0x4f8a,bx)
    c.mem_write(0xd0000+bx+1+20*2+17, bytes([0]))
    m.write(0x4f55,2)
    m.write(0x3109,2)
    m.write(0x4e25,3)
    m.put(0x7742,11)
    for x, y, distance in ((92,121,106), (198,142,21), (198,121,0)):
        m.put(0x3d1c,x)
        m.put(0x3d90,y)
        c.mem_write(DS+0xf000, pack('<HHHH',0x4444,0,1,583))
        m.run(0x70a0,0x4444)
        require(c.reg_read(UC_X86_REG_AX) == distance, ('70A0', x, y))
    print('70A0. Distancias 106, 21 y 0 a la cuerda')


def queued(m, i=0):
    return m.byte(0x5344+i), m.word(0x3d7e+2*i), m.word(0x3da8+2*i)


def point(m, x, y):
    for k,v in ((20,x),(21,y),(44,x),(45,y),(52,1)):
        m.var(k,v)
    m.call(23)
    m.call(4,2)


def give(m):
    require(m.byte(0x5470) == 255 and m.var(110) == 132, 'Dar espera destinatario')
    require(m.letters[1].endswith(b'Dar cuerda a'), 'título de Dar')
    point(m,192,24)
    require(m.var(108) == 583 and not m.var(109) and m.byte(0x5470) == 255, '572 no acepta la entrega')
    m.call(4,1,9)
    require((m.var(107),m.var(108),m.var(110)) == (9,0,0), 'cancelar con Mirar')
    m.call(4,1,3)
    point(m,207,45)
    # LS 202, 0038 hace a Herman receptor de Dar. Fijar su selección
    # sin esperar a que el traje del actor 7 cruce el puntero.
    m.var(109,7)
    m.call(4,2)
    require(queued(m) == (3,583,7) and m.byte(0x5470) == 0, 'Dar a Herman')
    m.clear()
    # Sacar de la cola los tres parámetros y despacharlos en SC 2.
    m.cpu.mem_write(DS+0xde00,pack('<16H',*queued(m),*([0]*13)))
    m.cpu.mem_write(DS+0xf000,pack('<6H',0x4444,0,2,0,0,0xde00))
    m.write(0x5470,255)
    m.run(0x6bae,0x4444)
    require(m.byte(0x5470) == 1 and queued(m) == (3,583,7) and queued(m,1) == (11,583,0), '0230–0237')
    m.write(0x5470,0)
    m.call(2,*queued(m,1)[:2])
    require(m.byte(0x5470) == 255 and m.letters[2].decode('cp850') == m.book['other'][0], 'entrega cancelada')
    print('Dar. Selección, descarte de 572, cancelación y recogida fallida al elegir a Herman')


def responses(m):
    for verb in (1,2,4,5,6,7,8,9,10,11,13,3):
        m.prepare(verb)
        m.write(0x6053,0)
        m.write(0x5470,255)
        m.var(102,0)
        for k, v in enumerate((10,0,0,0),107):
            m.var(k,v)
        m.call(4,1,verb)
        require(m.var(107) == verb, ('selección', verb))
        m.var(180,65535)
        point(m,207,45)
        if verb == 13:
            require(m.byte(0x5470) == 255 and m.var(107) == 13 and not m.var(108), 'Hablar a')
            require(m.letters[1].endswith(b'Hablar a'), 'título de Hablar')
            continue
        if verb == 3:
            give(m)
            continue
        queue = queued(m)
        require(m.byte(0x5470) == 0 and queue == (verb,583,0), queue)
        require(m.var(107) == 10 and (4,0x4a1) in [r[:2] for r in m.trace], 'SC 11 al emitir orden')
        # Lanzar SC 2 con la orden real. No fijar Var[107] al verbo emitido.
        m.clear()
        m.write(0x5470,255)
        m.call(2, *queue[:2])
        trace = [r[:2] for r in m.trace]
        if verb == 10:
            require((2,0x1f8) in trace and not m.letters[2] and not m.word(0x5978), 'Ir a')
            continue
        if verb == 11:
            require(any(n == 583 for n,_ in trace) and (3,5) in trace, 'Coger llama a OC 583')
        else:
            require((2,0x1f2) in trace, ('SC 2', verb))
        reply, pc = {1:('open',0x59), 6:('move',0x89), 7:('move',0x89),
                     9:('look',0xa8)}.get(verb, ('other',0x10e))
        require((3,pc) in trace and m.letters[2].decode('cp850') == m.book[reply][0], (verb, trace))
        units = m.word(0x5978)
        require(units == 60 + 3*len(m.letters[2]), (verb,units))
        print('SC 3', verb, reply, units, 'unidades,', 3*((units+5)//6), 'pasos')
    # Control aislado. En ausencia de SC 4, forzar Var[107] a 11 sí
    # seleccionaría la frase de Coger, que no se ha usado en el motor.
    m.prepare(11)
    m.write(0x6053,0)
    m.var(108,583)
    m.var(109,0)
    m.call(2,11,583)
    require(m.letters[2].decode('cp850') == m.book['take'][0], 'sin reinicio de SC 4')


if __name__ == '__main__':
    machine = Orders()
    setup(machine)
    responses(machine)
    selections(machine, sys.argv[1] if len(sys.argv)>1 else None)
