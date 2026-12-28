"""Acota escrituras indexadas relacionadas con el bit 321 de la bodega.

Trabaja en memoria con la edición de estudio. Las pruebas de menú ejecutan
el cálculo del índice y su escritura. Las de lucha incluyen cada condición
previa y prueban también el valor que señalaría exactamente al bit 321.
"""
from collections import Counter
import re

from ordenes_barco import Machine, ROOT, require


def bit(m,index,value=None):
    position=0x4d44+index//8
    mask=1<<(index%8)
    if value is not None:
        previous=m.byte(position)
        m.byte(position,previous|mask if value else previous&~mask)
    return bool(m.byte(position)&mask)


def menus(m):
    counts=Counter()
    for path in (ROOT/'src/salas').rglob('*.sc'):
        lines=path.read_text('utf-8').splitlines()
        writes=[i for i,line in enumerate(lines) if 'Bit[384 + Var[100]] = 1' in line]
        if not writes:
            continue
        room,=[int(part[3:]) for part in path.parts if part.startswith('LF_')]
        m.load(room,path.stem)
        for i in writes:
            # La creación visual del botón no modifica el índice de Var[100].
            expr=re.fullmatch(r'Exprmode Var\[100\] = \(\(120 \+ (\d+)\) - 1\);',lines[i-5][6:])
            require(expr and lines[i-2][6:]=='Var[100] -= 120;', (path,lines[i]))
            index=int(expr.group(1))-1
            require(0<=index<=8, (path,index))
            bit(m,384+index,False)
            for offset in (-5,-2,0):
                m.step(int(lines[i+offset][:4],16))
            require(m.var(100)==index and bit(m,384+index) and not bit(m,321),(path,index))
            counts[index]+=1
    require(sum(counts.values())==573 and len(counts)==9,counts)
    print('Menús ·',sum(counts.values()),'escrituras en 384–392',dict(sorted(counts.items())))
    m.load(45,'LS_0200')
    for button in range(120,129):
        m.var(193,button)
        bit(m,461+button-120,False)
        require(m.step(0xe1e)==0xe2d,'índice de diálogo')
        m.step(0xe2d)
        require(bit(m,461+button-120) and not bit(m,321),('iglesia',button))


def duels(m):
    for script,pc,var,base,limit in ((77,0xbd,239,181,34),(79,0x27e,240,222,17),
                                    (80,0x115,239,140,34),(80,0x123,239,181,34),
                                    (80,0x131,239,263,34)):
        m.load(88,f'SC_{script:04}')
        for index in (*range(limit+1),321-base):
            bit(m,base+index,False)
            m.var(var,index)
            m.until(pc,{pc+14})
            require(bit(m,base+index)==(index<limit) and not bit(m,321),
                    ('límite',script,pc,index))
    m.load(10,'SC_0001')
    for b in range(222,263):
        bit(m,b,False)
    m.until(0xd4a,{0xd60})
    require(m.local(1)==41 and all(bit(m,b) for b in range(222,263)),'SC 1')
    m.load(88,'SC_0087')
    cleared=[b for base in (181,263) for b in range(base,base+41)]
    for b in cleared:
        bit(m,b,True)
    m.until(0x14,{0x31})
    require(m.local(0)==41 and not any(bit(m,b) for b in cleared),'SC 87')
    require(not bit(m,321),'bodega')
    print('SC 77, 79 y 80 · cinco límites. SC 1 y 87 · 41 índices por bucle.')


def other(m):
    m.load(59,'SC_0056')
    m.until(0x1ce,{0x203})
    require(m.local(3)==7 and all(bit(m,b) for b in range(52,59)),'ofertas')
    for index in range(7):
        m.local(1,672+index)
        m.step(0x15a9)
        require(m.local(2)==index,'barco')
        for pc,base in ((0x19e9,29),(0x1c64,37),(0x1cc5,44)):
            bit(m,base+index,False)
            m.step(pc)
            require(bit(m,base+index),('opción',pc,index))
        m.var(206,index)
        bit(m,52+index,False)
        m.step(0x2f90)
        require(bit(m,52+index),('oferta',index))
    for room,script,pc,base,indexes in ((10,68,0x97,83,range(1,4)),(20,163,7,521,range(8))):
        m.load(room,f'SC_{script:04}')
        for index in indexes:
            bit(m,base+index,False)
            m.local(0,index)
            m.step(pc)
            require(bit(m,base+index),('contador',script,index))
    require(not bit(m,321),'bodega')
    print('SC 56 · 7 índices. SC 68 · 3 pruebas. SC 163 · 8 índices. Bit 321 a cero.')


if __name__=='__main__':
    machine=Machine()
    require(not bit(machine,321),'estado inicial')
    menus(machine)
    duels(machine)
    other(machine)
