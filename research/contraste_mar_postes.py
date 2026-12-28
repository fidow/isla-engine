"""Contrasta findObject y la decisión de LS 206 en las dos orillas de LF 48."""
from collections import Counter
import subprocess
import sys

from ordenes_barco import Machine, SeleccionDOS, require


def shore(m,scene,zone,expected=None):
    if zone==6:
        script,pole,limit,active='LS_0202',599,109,{599,602,603,604,605,597,600}
    else:
        script,pole,limit,active='LS_0201',598,55,{598,602,603,596,606}
    # Los dos guiones cambian la clase 24 de los objetos de la orilla.
    m.load(48,script)
    m.until(0x28,{0x60})
    for obj in scene.ids:
        scene.clase(obj,24,bool(m.byte(0x228c+3*obj)&128))
    m.byte(0x4f55,zone)
    m.load(48,'LS_0206')
    for event in (1,3,4):
        m.local(0,event)
        require(m.step(0)==0x80,('evento',event))
    m.local(0,2)
    decisions={}
    counts=Counter()
    for y in range(144):
        for x in range(320):
            obj=scene.hit(x,y)
            if (obj,y) not in decisions:
                # A partir de 0031 solo se consultan objeto, altura y poste.
                # 4980 ya se ejecutó en scene.hit para este punto.
                m.var(20,x)
                m.var(21,y)
                m.until(0,{0x2a})
                require((m.local(3),m.local(4))==(limit,pole),('poste',zone))
                m.local(5,obj)
                pc=m.until(0x31,{0x3f,0x7a,0x80})
                decisions[obj,y]=int(pc!=0x80)
            down=decisions[obj,y]
            if expected is not None:
                native=next(expected)
                require(native==(obj,down),('selección',zone,x,y,native,obj,down))
            counts[obj,down]+=1
    require({obj for obj,down in counts}=={0,*active},('objetos',zone))
    require(decisions[0,limit]==0 and decisions[0,limit+1]==1,('límite',zone))
    print(f'Zona {zone} · {len(decisions)} pares de objeto y altura · '
          f'{sum(counts.values())} píxeles · {sum(n for (_,down),n in counts.items() if down)} bajadas')


if __name__=='__main__':
    m=Machine()
    scene=SeleccionDOS(48)
    m.var(1,1)
    m.var(8,13)
    m.byte(0x4f78,48)
    m.byte(0x5be8,48)
    expected=None
    if len(sys.argv)>1:
        data=subprocess.check_output([sys.argv[1]],text=True).splitlines()
        require(len(data)==2*320*144,'tamaño de la traza')
        expected=(tuple(map(int,line.split())) for line in data)
    for zone in (6,9):
        shore(m,scene,zone,expected)
    if expected is not None:
        print('Coinciden 92 160 selecciones y decisiones de descenso.')
