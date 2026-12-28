"""Contrasta Usar con la tinta desembarcada y el pétalo de la cocina.

Requiere los discos y el ejecutable de estudio. SC 4 recibe eventos del
panel, con la ranura de inventario ya elegida. Se omiten el repintado de
SC 12 y el borrado de la cola, como en ordenes_barco. En la bolsa SC 2
ejecuta la consulta de verbo y la distancia con ambos OC. Para el escenario
se comprueba la entrada por separado antes de medir la llegada en sala.
"""
import json
import re
from itertools import product

from ordenes_barco import Machine, SeleccionDOS, ROOT, DS, children, require


def press(m,event,control=0,button=1):
    # SC 8 usa sus propias variables locales, que se descartan al volver.
    m.load(10,'SC_0004')
    for i,value in enumerate((event,control,button,0,0,0,0)):
        m.local(i,value)
    pc=m.until(0,{0x3ca,0x40e})
    if pc==0x3ca:
        args=[m.local(i) for i in range(7)]
        m.load(10,'SC_0008')
        m.local(0,m.var(108))
        m.until(0,{0x22})
        m.load(10,'SC_0004')
        for i,value in enumerate(args):
            m.local(i,value)
        pc=0x3d0
    pc=m.until(pc,{0x451,0x4a4,0x42b,0x444},{0x40e:0x411,0x446:0x451})
    return m.sentence(pc) if pc==0x451 else None


def clear(m):
    m.var(111,10)  # Verbo por defecto al limpiar la orden en SC 11.
    m.var(181,0)
    m.load(10,'SC_0011')
    m.until(0,{0x19})
    require(press(m,1,8) is None and m.var(107)==8,'Usar')


def hover(m,obj):
    # SC 23 recibe el identificador de findObject o de la fila. Se omite
    # el cambio de color y se ejecuta la entrada 90 cuando está disponible.
    m.load(10,'SC_0023')
    m.local(0,obj)
    require(m.until(0x3f,{0x110,0x154})==0x110,obj)
    m.until(0x128,{0x132})
    if obj==179:
        m.load(14,'OC_0179')
        require(m.step(0x33)==0x38 and m.var(181)==9,'sugerencia del fuego')
    if obj==670:
        m.load(58,'OC_0670')
        require(m.step(0x2d)==0x32 and m.var(181)==9,'sugerencia del pétalo')


def petal(m):
    """El punto y el verbo sugerido proceden de cada objeto de la cocina."""
    scene=SeleccionDOS(14)
    fire,pot=scene.hit(191,118),scene.hit(196,94)
    require((fire,pot)==(179,176),'objetos de la cocina')
    m.byte(0x4f78,14)
    m.byte(0x5be8,14)
    m.byte(0x456a+670,1)
    count=0
    for single,first,second,slot in product((False,True),(1,2),(1,2),range(6)):
        m.var(134+slot,670)
        m.load(10,'SC_0004')
        m.step(0x244 if single else 0x21d)  # Bit 547, uno o dos botones.
        suggested=first==2 and not single
        verb=9 if suggested else 8
        clear(m)
        hover(m,fire)
        require(press(m,2,0,first)==(verb,179,0),'fuego sin complemento')
        clear(m)
        hover(m,670)
        result=press(m,1,101+slot,first)
        if suggested:
            require(result==(9,670,0),'Mirar pétalo')
        else:
            require(result is None and m.var(110)==130,'pétalo pendiente')
            hover(m,fire)
            require(press(m,2,0,second)==(8,670,179),'pétalo con fuego')
        clear(m)
        hover(m,pot)
        require(press(m,2,0,first) is None and m.var(110)==130,'caldero pendiente')
        hover(m,670)
        require(press(m,1,101+slot,second)==(8,176,670),'caldero con pétalo')
        m.var(134+slot,0)
        count+=1
    print(f'LF 14 · {count} combinaciones de interfaz, botones y fila. Ninguna produce (8,179,670).')


# PC en el que el destino reenvía Usar, empieza su respuesta o llama a otro guion.
FORWARD={683:0x35,80:0x3b,497:0x63,582:0x4b,842:0x48,277:0x3b,
         780:0x85,749:0x53,845:0x35,846:0x64,409:0x81}
ANSWER={800:0xfc,721:0x67,859:0x2e,860:0x2e,861:0x2e,321:0xf3,312:0x260,
        762:0xaf,759:0x4e,775:0xfa,783:0xa5,843:0x8f,892:0x30,729:0x94}
SCRIPT={253:(0xcf,3),163:(0x235,3),311:(0xc2,107)}
DEFAULT={273,274,275,298,299,940,292,317,738}


def install(m,room,obj,slot):
    # AA6A recorre los 80 identificadores y exige puntero al OC en la
    # tabla paralela. El valor bajo de 456A es el propietario.
    seg=0x4400+slot*0x100
    raw=m.records[room,f'OC_{obj:04}'][2]
    require(len(raw)<=4096,('longitud',obj))
    m.value(0x34c4+slot*2,obj)
    m.value(0x3564+slot*4,0)
    m.value(0x3566+slot*4,seg)
    m.cpu.mem_write(seg*16,raw)
    m.byte(0x456a+obj,1)
    return raw


def dispatch(m,a,b):
    m.load(10,'SC_0002')
    for i,value in enumerate((8,a,b,0,0,0,0)):
        m.local(i,value)
    if m.until(0,{0x16a,0x22})==0x22:
        return 'límite'
    require(m.step(0x16a)==0x171,('verbo',a))
    entry=m.var(0)
    distance=m.until(0x171,{0x2e2,0x1dd})
    pc=m.step(distance)
    require(m.var(0)==0,('distancia',a,b))
    stop=m.until(pc,{0x39a,0x1f2,0x2f0})
    if not entry:
        require(stop==0x1f2 and a in DEFAULT,('sin entrada',a))
        return 'SC 3'
    require(stop==0x39a and m.var(7)==a and m.local(2)==b,('destino',a,b))
    return entry


def refusal(m):
    m.load(10,'SC_0003')
    m.local(0,8)
    m.until(0,{0x10e})
    raw=m.records[10,'SC_0003'][2][6:]
    line=raw[0x110:raw.index(0,0x110)].decode('cp850')
    require([line]==json.loads((ROOT/'game/dialogues/respuestas.json').read_bytes())['other'],'SC 3')


def ink(m):
    panel=(ROOT/'game/rooms/costa.hpp').read_text('utf-8')
    ids=panel.split('islandIds[][5]=',1)[1].split(';',1)[0]
    targets={int(s) for s in re.findall(r'\d+',ids)}-{88}
    require(targets==FORWARD.keys()|ANSWER.keys()|SCRIPT.keys()|DEFAULT,'inventario de isla')
    texts=json.loads((ROOT/'game/dialogues/playa.json').read_bytes())
    refusal(m)
    replies={762:texts['crewJug'][3],759:texts['captainRoom759'][0],
             775:texts['ratCellar775'][4],783:texts['brig783'][2],
             800:json.loads((ROOT/'game/dialogues/astillero.json').read_bytes())['compassIsland'][0]}
    m.var(1,1)
    m.var(8,13)
    # Estado controlado de la isla antes del regreso. La posición del
    # actor es fija y se calcula getDist con ambos objetos en poder del actor 1.
    m.var(276,3)
    m.byte(0x4f78,75)
    m.byte(0x5be8,75)
    m.value(0x3d1c,226)
    m.value(0x3d90,105)
    install(m,7,88,0)
    m.var(134,88)
    for index,obj in enumerate([*sorted(targets),783]):
        bottle=index==len(targets)
        room,=[lf for lf,name in m.records if name==f'OC_{obj:04}']
        raw=install(m,room,obj,1)
        if bottle:
            # La entrega en la aldea convierte la raíz en botella sin cambiar de OC.
            m.load(25,'SC_0103')
            require(m.step(0x58d)==0x597,'entrega')
            replies[783]=texts['brig783'][3]
        clear(m)
        m.var(135,obj)
        require(press(m,1,101) is None and m.var(110)==130,'Usar tinta')
        require(press(m,1,102)==(8,88,obj),('clic',obj))
        for i in (102,103,104):
            m.var(i,0)
        require(dispatch(m,88,obj)==0x29,('OC 88',obj))
        m.load(7,'OC_0088')
        m.local(0,obj)
        require(m.sentence(0x29)==(8,obj,88),('reenvío',obj))
        entry=dispatch(m,obj,88)
        if obj in DEFAULT:
            require(entry=='SC 3',obj)
            continue
        m.load(room,f'OC_{obj:04}')
        m.local(0,88)
        m.local(1,8)
        if obj in FORWARD:
            pc=FORWARD[obj]
            m.until(entry,{pc})
            require(m.sentence(pc)==(8,88,obj),('vuelta',obj))
            # SC 2 corta el quinto envío. Confirmar ambas llamadas intermedias.
            require(dispatch(m,88,obj)==0x29 and dispatch(m,obj,88)==entry and
                    dispatch(m,88,obj)=='límite',('alternancia',obj))
        elif obj in SCRIPT:
            pc,script=SCRIPT[obj]
            m.until(entry,{pc})
            require(raw[pc:pc+2]==bytes((10,script)),('guion',obj))
        else:
            pc=0xfa if bottle else ANSWER[obj]
            m.until(entry,{pc})
            start=pc+(4 if obj==843 else 2)
            require(raw[pc:start] in (b'\xd8\x0f',b'\x94\x01\x00\x0f'),('texto',obj))
            if obj in replies:
                line=raw[start:raw.index(0,start)].decode('cp850').replace('\x0f','™')
                require(line==replies[obj],('respuesta',obj,line))
                print(f'OC {obj} · {pc:04X} · {line}')
    print(f'OC 88 · {len(targets)} destinos. {len(DEFAULT)} sin verbo, {len(FORWARD)} reenvíos, '
          f'{len(SCRIPT)} llamadas y {len(ANSWER)} respuestas. Además se contrasta la botella.')


def scenery(m):
    """Seleccionar en la sala y reinyectar el pie obtenido al llegar."""
    texts=json.loads((ROOT/'game/dialogues/playa.json').read_bytes())
    for room,obj,x,y,entry in ((1,18,125,113,0x28),(20,272,224,12,0x6b),
                               (25,300,40,70,0x6a),(25,310,350,104,0x42),
                               (40,572,200,20,0x44),(40,584,160,124,0x58)):
        scene=SeleccionDOS(room)
        if obj==310:
            m.load(25,'LS_0217')
            require(m.step(6)==0xd,'activar nativos')
        if obj==584:
            m.load(15,'SC_0044')
            m.until(0x16b,{0x187})
            scene.estado(584,1)
        for target in scene.ids:
            scene.clase(target,24,bool(m.byte(0x228c+3*target)&128))
        require(scene.hit(x,y)==obj,('selección',obj))
        bx,=[b for _,tag,b in children(scene.room,6) if tag==b'BX']
        m.cpu.mem_write(0x42000,bx[6:])
        m.value(0x2fce,0x5100)
        m.value(0x5100,0)
        m.value(0x5102,0x4200)
        m.byte(0x4f78,room)
        m.byte(0x5be8,room)
        m.byte(0x6233,1)
        m.var(1,1)
        m.var(8,13)
        n=len(scene.ids)
        for at,size in ((0x3eac,1),(0x4126,2*n),(0x446d,n),(0x3fc8,2*n),(0x4054,2*n),(0x40df,n)):
            m.cpu.mem_write(DS+at,bytes(scene.cpu.mem_read(DS+at,size)))
        # Obtener la entrada de Usar del OC en una ranura temporal. Quitarla
        # antes de resolver la interacción con el objeto del escenario.
        install(m,7,88,0)
        raw=install(m,room,obj,1)
        m.load(10,'SC_0002')
        m.local(0,8)
        m.local(1,obj)
        require(m.step(0x16a)==0x171 and m.var(0)==entry,('verbo',obj))
        m.value(0x34c6,0)
        m.byte(0x456a+obj,15)
        m.var(134,88)
        clear(m)
        require(press(m,1,101) is None and m.var(110)==130,'tinta en la bolsa')
        hover(m,obj)
        require(press(m,2)==(8,88,obj),('clic en la sala',obj))
        for a,b,first,second in ((88,obj,1,15),(obj,88,15,1)):
            require(m.route(a,b,first,second)==(0x2d9,obj),('marcha',obj))
            m.step(0x2d9)
            feet=m.word(0x2eea),m.word(0x2efe)
            m.value(0x3d1c,feet[0])
            m.value(0x3d90,feet[1])
            require(m.step(0x2e2)==0x2e9 and m.var(0)==0,('distancia',obj))
            require(m.until(0x2e9,{0x39a,0x2f0})==0x39a and m.var(7)==a,('despacho',obj))
            if a==88:
                m.load(7,'OC_0088')
                m.local(0,obj)
                require(m.sentence(0x29)==(8,obj,88),('reenvío',obj))
        if obj==18:
            m.load(room,'OC_0018')
            for beach,pc,dest in ((130,0x2f,3),(131,0x44,5),(132,0x59,6)):
                m.var(4,beach)
                require(m.until(entry,{0x2f,0x44,0x59,0x67})==pc and raw[pc+3]==dest,beach)
        elif obj in (272,572):
            require(raw[entry:entry+6]==bytes.fromhex('0a 03 01 4f 00 ff'),('alcance',obj))
            m.load(10,'SC_0003')
            m.local(0,79)
            m.until(0,{0xf4})
            block=m.records[10,'SC_0003'][2][6:]
            require(block[0xf6:block.index(0,0xf6)].decode('cp850')==texts['crackReach'][0],obj)
        else:
            pc=0x74 if obj==300 else entry
            key,first={300:('villageHead',2),310:('favorLook0042',0),584:('pondDisgust',0)}[obj]
            require(raw[pc:pc+2]==b'\xd8\x0f',('texto',obj))
            pages=raw[pc+2:raw.index(0,pc+2)].split(b'\xff\x03')
            require([line.decode('cp850') for line in pages]==texts[key][first:first+len(pages)],obj)
        print(f'OC {obj} · clic ({x},{y}) · llegada {feet} · Usar en {entry:04X}')


if __name__=='__main__':
    ink(Machine())
    petal(Machine())
    scenery(Machine())
