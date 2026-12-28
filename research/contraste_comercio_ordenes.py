"""R39. Despachar la cola real con los dos bloques de objeto y SC 2, 3, 11 y 12.

Compilar contraste_comercio_ordenes.cpp con C++20 y pasar su ejecutable.
Las siete entradas de inventario se preparan en la memoria del intérprete.
"""
from itertools import permutations
from struct import pack
import subprocess
import sys

from bloques import require
from cancelacion_respuestas import Orders
from fuentes_comercio import DS


ITEMS = {333:41,410:30,497:38,630:53,683:59,889:53,890:53}


def prepare():
    machine = Orders()
    machine.cpu.mem_map(0xe0000, 0x10000)
    machine.resident(2, 0xe000, machine.blocks[10,'SC_0002'][2])
    for index,(item,room) in enumerate(ITEMS.items()):
        segment = 0xe100 + index*0x100
        machine.write(0x456a+item, 1)
        machine.put(0x34c4+2*index, item)
        machine.put(0x3564+4*index, 0)
        machine.put(0x3566+4*index, segment)
        machine.cpu.mem_write(segment*16, machine.blocks[room,f'OC_{item:04}'][2])
    return machine


def look(machine):
    # Clic sobre Mirar a mitad de los reenvíos. Seleccionar un verbo
    # actualiza la frase sin retirar de la cola la orden ya enviada.
    machine.put(0x3eaa,165)
    machine.put(0x3d74,104)
    machine.var(20,104)
    machine.var(21,165)
    machine.put(0x21da,0x8000)
    machine.cpu.mem_write(DS+0xf000, pack('<HH',0x4444,0))
    machine.run(0xa8c0,0x4444)
    require(machine.var(107) == 9 and machine.byte(0x5470) == 0, 'Mirar con orden pendiente')


def sequence(m, first, second, click=False):
    for k in (102,103,104):
        m.var(k,0)
    for attempt in range(2):
        m.prepare(8)
        m.write(0x6053,0)
        m.write(0x6000,255)
        for k,v in ((1,1),(107,8),(108,first),(109,second),(110,130)):
            m.var(k,v)
        # Una única orden al entrar en AB3C. El resto las encolan los OC.
        m.write(0x5470,0)
        m.write(0x5344,8)
        m.write(0x770a,1)
        m.put(0x3d7e,first)
        m.put(0x3da8,second)
        for cycle in range(5):
            m.clear()
            if click and cycle == 2:
                look(m)
            m.run(0xab3c,0xabf3)
            stopped = m.byte(0x5470) == 255
            calls = [script for script,pc,*_ in m.trace if script in ITEMS]
            if stopped:
                require(cycle == 4-attempt and not calls, (first,second,attempt,cycle))
                require(m.letters[2].decode('cp850') == m.book['other'][0] and
                        m.word(0x5978) == 132, 'rechazo SC 3')
                require([m.var(i) for i in (107,108,109)] == [10,0,0], 'restaurar Ir a')
            else:
                item = first if cycle%2 == 0 else second
                require(calls == [item,item] and not m.letters[2], (item,calls))
                require(m.byte(0x3dc6+m.title) == 3, 'tinta de SC 12')
                if click and cycle >= 2:
                    require(m.var(107) == 9, 'se conserva Mirar')
            yield 3*cycle, m.var(102), m.var(103), m.var(104), int(stopped)
            if stopped:
                break
        require(stopped, 'bucle de reenvío')
        require(m.byte(0x456a+first) == m.byte(0x456a+second) == 1, 'propiedad')


def compare(program):
    m = prepare()
    cases = list(permutations(ITEMS, 2))
    text = ''.join(f'{a} {b}\n' for a,b in cases)
    rows = iter(subprocess.check_output([program], input=text, text=True).splitlines())
    count = 0
    for first,second in cases:
        for reference in sequence(m, first, second):
            actual = tuple(map(int,next(rows).split()))
            require(actual == reference, (first,second,actual,reference))
            count += 1
    require(next(rows,None) is None, 'sobran registros')
    print(len(cases),'pares,',count,'despachos. SC 3 en el paso 12 y en el 9 al repetir.')
    for pair in ((333,497),(497,333)):
        require(len(list(sequence(m,*pair,click=True))) == 9, pair)
    print('Mirar durante Usar. Se conserva la cola en las cuatro pruebas de 333 y 497.')


if __name__ == '__main__':
    compare(sys.argv[1])
