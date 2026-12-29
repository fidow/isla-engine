"""Mediciones de comercio, peaje y casa de Meathook con la copia local.

Ejecutar con el binario nativo de tests/pueblo.cpp. La traza C++ no usa los
datos de la copia histórica. Las sondas de Python sí requieren esa copia.
"""
import json
import subprocess
import sys
from collections import defaultdict
from struct import pack, unpack

from unicorn.x86_const import (UC_X86_REG_BP, UC_X86_REG_DI, UC_X86_REG_SI,
                              UC_X86_REG_SP)

from analizar import ROOT
from bloques import children, require
from marcha import Original, advance, order, prepare
from profundidad import table
from reloj_barco import animation, timeline
from reloj_mirador import DS, message_clock
from seleccion_dos import SeleccionDOS


def delay(room, name, start, end, skip=None, local=0):
    """Pasos de 30 Hz hasta el siguiente despacho, a seis unidades por ciclo."""
    return timeline(room, name, start, end, skip=skip, param=local, local1=local)[-1][1]


def trace(exe):
    rows = defaultdict(list)
    for line in subprocess.check_output([exe, '--comercio'], text=True).splitlines():
        key, *data = line.split()
        rows[key].append(tuple(map(int, data)))
    return rows


def check_gifts():
    cpu,records,run,word,_=message_clock()

    def jump(pc,limit=1):
        cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        for _ in range(limit):
            run(0x64fe,0x652a)
        return word(0x6f5a)

    cpu.mem_write(0x40000,records[59,'SC_0056'][2][6:])
    count=0x7730+2*277
    for n in range(6):
        cpu.mem_write(DS+count,pack('<H',n))
        require(jump(0x21d9)==(0x21e0 if n==5 else 0x226f),'rechazo de la tarjeta')
        pc=jump(0x24fe)
        if pc==0x2505:
            jump(pc)
        require(word(count)==min(n+1,5),('cuenta de tarjetas',n))
    cpu.mem_write(0x40000,records[28,'OC_0329'][2])
    cpu.mem_write(DS+0x6240,pack('<H',683))
    require(jump(0x47)==0x4e and jump(0x7f)==0x84 and word(count)==0,'chimenea')
    cpu.mem_write(0x40000,records[59,'OC_0800'][2])
    for part in (1,2,3):
        cpu.mem_write(DS+0x7730+2*276,pack('<H',part))
        require(jump(0xea,1+(part==3))==(0xfc if part==3 else 0x13c),'brújula')
    # Var[276] describe la entrada al muelle. El valor 3 se fija al zarpar.
    cpu.mem_write(0x40000,records[85,'OC_0872'][2])
    require(jump(0x39)==0x3e and word(0x7730+2*276)==3,'salida al barco')
    cpu.mem_write(0x40000,records[83,'EN'][2][6:])
    require(jump(0x87)==0x8e,'selección de LS 200')
    cpu.mem_write(0x40000,records[59,'OC_0800'][2])
    require(jump(0xea,2)==0xfc,'uso de la brújula tras zarpar')
    cpu.mem_write(0x40000,records[25,'LS_0203'][2][7:])
    for item in (683,800,859,860,861):
        cpu.mem_write(DS+0x6240,pack('<H',item))
        require(jump(0x29,1 if item==860 else 3)=={860:0x30,800:0xaf}.get(item,0x152),
                ('entrega tras la promesa',item))
        require(jump(0x19a,11)==(0x34b if item==860 else 0x376),('entrega anterior',item))
    print('Stan, seis umbrales de tarjeta, chimenea, tres usos de brújula y diez entregas')


def check_machine():
    cpu,records,run,word,_=message_clock()
    cpu.mem_write(0x40000,records[59,'OC_0671'][2])
    cpu.mem_write(DS+0x3950,pack('<H',268))
    for center in range(160,481):
        cpu.mem_write(DS+0x21dc,pack('<H',center))
        cpu.mem_write(DS+0x6f5a,pack('<HH',0xcc,0x4000))
        run(0x64fe,0x652a)
        require(word(0x6f5a)==(0xce if 264<=center<=271 else 0xcc),('WaitForCamera',center))
    require([p[2] for p in turn(actor(59,268,97,3,1),2)]==[0,2,2],'orden 246')
    print('OC 671, 321 centros para el aviso y giro de la orden 246')


def check_extras(rows):
    # Primer trato sin intervenciones anteriores. SC 56 es el único listado
    # que nombra Var[208]. Se prueba su lectura y su escritura indexada.
    cpu, records, run, word, _ = message_clock()
    script = records[59, 'SC_0056'][2][6:]
    cpu.mem_write(0x40000, script)
    cpu.mem_write(DS+0x6f5c,pack('<H',0x4000))

    def var(index):
        return word(0x7730+2*index)

    require(var(208)==0, 'inicio de Var[208]')
    # Quitar y volver a incluir los extras, dejando a SC 56
    # recorrer sus índices (31CD–31D9). El valor 137 es un testigo inyectado
    # para distinguir la inicialización de una lectura de memoria anterior.
    def cycle(opcode):
        prices=[]
        for i in range(7):
            require(var(206)==i,('índice',i))
            cpu.mem_write(DS+0x6f5a,pack('<H',opcode))
            run(0x64fe,0x652a)
            prices.append(var(201)+2000)
            cpu.mem_write(DS+0x6f5a,pack('<H',0x31cd))
            run(0x64fe,0x652a)
            run(0x64fe,0x652a)
            if word(0x6f5a)==0x31d9:run(0x64fe,0x652a)
            require(word(0x6f5a)==0x31de,'fin de opción')
        require(var(206)==0,'vuelta al índice cero')
        return prices
    for prior in (0,137):
        if prior:cpu.mem_write(DS+0x7730+2*208,pack('<H',prior))
        cpu.mem_write(DS+0x6f5a,pack('<H',0x1c4))
        for _ in range(54):run(0x64fe,0x652a)
        require(word(0x6f5a)==0x234 and var(201)==8000 and var(206)==0 and var(207)==7,'SC 56')
        require([var(i) for i in range(208,216)]==[prior]+[450]*7,'persistencia de Var[208]')
        prices=cycle(0x3199)
        require(prices==[10000-prior-i*450 for i in range(7)],'quitar siete')
        if not prior:require(list(enumerate(prices))==rows['extra'],('extras',prices,rows['extra']))
        require(cycle(0x2f97)==[7300+i*450 for i in range(7)],'volver a incluir siete')
    print('SC 56, coste de luces 0, seis rebajas de 450, vuelta a 10000 y testigo 137')


def seed_registers(cpu, seed):
    seed=(seed+0x9e3779b9)&0xffffffff
    state=((seed^(seed>>16))*0x85ebca6b)&0xffffffff
    state^=state>>13
    cpu.mem_write(DS+0x544c,pack('<I',state))
    cpu.mem_write(DS+0x5564,pack('<I',state^0x37a9ed27))
    return seed


def remarks(mask):
    # Preparar los bits ejecutando las escrituras de LS 204 y LS 211.
    cpu,records,run,word,_=message_clock()
    for bit,name,pc in [(1,'LS_0204',0x97),(2,'LS_0211',0x651),(4,'LS_0211',0x9af)]:
        if mask&bit:
            cpu.mem_write(0x40000,records[30,name][2][7:])
            cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
            run(0x64fe,0x652a)
    code=records[30,'LS_0212'][2][7:]
    cpu.mem_write(0x40000,code)
    seed=30
    for _ in range(40):
        cpu.mem_write(DS+0x6f5a,pack('<HH',0x50,0x4000))
        for _ in range(180):
            pc=word(0x6f5a)
            if code[pc]==0x14:
                break
            if pc==0x5b:
                seed=seed_registers(cpu,seed)
            run(0x64fe,0x652a)
        require(code[pc]==0x14,('comentario',mask,pc))
        cue=word(0x7730+2*100)
        # Tras la impresión, 02F2 sortea el intervalo siguiente.
        seed=seed_registers(cpu,seed)
        cpu.mem_write(DS+0x6f5a,pack('<H',0x2f2))
        run(0x64fe,0x652a)
        yield mask,cue,word(0x6240),seed


def check_visits(rows):
    # El campo de guardado de la tienda tiene una sola palabra. El motor lo
    # expande para cada visita. No se presupone la misma semilla de una partida.
    cpu, records, run, word, _ = message_clock()
    code = records[30,'EN'][2][6:]
    cpu.mem_write(0x40000,code)
    seed=7919
    absent=0
    require(len(rows['absent'])==40, 'número de visitas')
    for stored, result in rows['absent']:
        seed=seed_registers(cpu,seed)
        require(seed==stored,'semilla de tienda')
        cpu.mem_write(DS+0x6f5a, pack('<HH',0xa1,0x4000))
        run(0x64fe, 0x652a)
        require(word(0x6f5a)==0xa5 and (word(0x7730+2*100)==0)==result,('visita', seed))
        absent+=result
    print('EN 30,',absent,'ausencias de 40 con estados del generador igualados')


def check_selection(rows):
    yard=SeleccionDOS(59)
    for state in ['hit','held']:
        if state=='held':
            # Sufijo de pickupObject que aplica la clase 24 al objeto 800.
            yard.cpu.mem_write(DS+0x3dc2, pack('<H',800))
            yard._run(0x7ab9,0x7ac8,30)
        require(len(rows[state])==18,state)
        for y, row in enumerate(rows[state]):
            expected=tuple(yard.hit(x,8*y) for x in range(0,640,8))
            require(row==expected,(state,y,expected,row))
    door=SeleccionDOS(37)
    for open_ in [0,1]:
        door.estado(477,open_)
        require(all(door.hit(x,y)==477 for x in range(48,112,8) for y in range(64,112,8)), 'OC 477')
    print('findObject, 2 × 1.440 celdas del astillero y 2 × 48 de OC 477')



def warning():
    cpu, records, run, word, glyphs = message_clock()
    text = records[57, 'LS_0203'][2][7+0x2b:7+0x3b]
    require(text == json.loads((ROOT/'game/dialogues/puente.json').read_bytes())['none'][0].encode('cp850'), 'aviso')
    cpu.mem_write(DS+0x5108, pack('<H', 135))
    run(0xa353, 0xa36e)
    cpu.mem_write(DS+0x3e92, pack('<H', word(0x5108)))
    cpu.mem_write(DS+0x3246, b'\1')
    cpu.mem_write(DS+0x6156, b'\0')
    cpu.mem_write(DS+0x2fd2, text+b'\0')
    run(0xa422, 0xa4f2)
    require(glyphs == text, ('texto', glyphs, text))
    ticks = word(0x5978)
    for count in range(1, 100):
        cpu.reg_write(UC_X86_REG_DI, 6)
        run(0x423, 0x42f)
        if not word(0x5978):
            return len(text), ticks, count
    raise RuntimeError('El aviso no terminó')



def house_camera():
    cpu, records, run, word, _ = message_clock()

    def put(addr, v):
        cpu.mem_write(DS+addr, pack('<H', v))

    run(0x981, 0x98d)
    require((word(0x1f9e), word(0x34aa)) == (10, 30), 'umbrales')
    for addr, value in [(0x7752,160), (0x7754,320), (0x7764,0), (0x7766,0),
                        (0x4f74,60), (0x4f78,37), (0x5be8,37), (0x3d1c,299),
                        (0x394a,0), (0x21dc,160), (0x3950,160), (0xf004,1)]:
        put(addr, value)
    run(0x865e, 0x86ea)
    require(word(0x4e5f) % 256 == 2 and word(0x4ecf) % 256 == 1, 'seguimiento')
    for phase, (name, start) in enumerate([('LS_0201', 0x607), ('SC_0049', 0x13d)]):
        code = records[37, name][2][7 if phase == 0 else 6:]
        cpu.mem_write(0x40000, code)
        cpu.mem_write(DS+0x6f5a, pack('<HH', start, 0x4000))
        put(0x7734,320)
        run(0x64fe, 0x652a)
        require(word(0x6f5a) == start+5 and code[start+13:start+16] == b'\x0a\xcf\xff', name)
        for x in range(480):
            put(0x21dc,320)
            put(0x3950,320)
            put(0x394a,20)
            put(0x728c,0)
            put(0x3d1c,x)
            run(0x1570, 0x16fe)
            left = word(0x394a)*8
            put(0x7734,left+160)
            put(0x6f5a,start+6)
            run(0x64fe, 0x652a)
            pc = word(0x6f5a)
            require(pc in (start+5, start+13), (name, pc))
            yield phase, x, left, int(pc == start+13)


def flags(centers):
    scene = SeleccionDOS(59)
    cpu = scene.cpu
    record = next(data for _, name, data in children(scene.room, 6)
                  if name == b'LS' and data[6] == 205)
    code = record[7:]
    cpu.mem_write(0x50000, code)
    cpu.mem_write(scene.ds+0x6f5a, pack('<HH', 0, 0x5000))
    cpu.mem_write(scene.ds+0x4f78, bytes([59,59]))
    cpu.mem_write(scene.ds+0x4f72, b'\0')
    cpu.reg_write(UC_X86_REG_SP, 0xf000)
    cpu.mem_write(0x3f000, pack('<HHH',0x600,0,0))
    scene._run(0xe4a,0x600,1000)

    def word(offset):
        return unpack('<H', cpu.mem_read(scene.ds+offset,2))[0]

    for center in centers:
        cpu.mem_write(scene.ds+0x7734, pack('<H',center))
        cpu.mem_write(scene.ds+0x4f72, b'\0')
        cpu.mem_write(scene.ds+0x6f5a, pack('<H',0))
        for _ in range(120):
            pc = word(0x6f5a)
            if pc == 0xa3:
                break
            cpu.reg_write(UC_X86_REG_BP,0xf100)
            cpu.reg_write(UC_X86_REG_SP,0xf000)
            scene._run(0x64fe,0x652a,50000)
        require(word(0x6f5a)==0xa3 and cpu.mem_read(scene.ds+0x4f72,1)==b'\3',('LS 205',pc,word(0x6f5a),cpu.mem_read(scene.ds+0x4f72,1)))
        images = [0]*6
        for i,v in enumerate(cpu.mem_read(scene.ds+0x456a+693,18)):
            if v>>4:
                require(not images[i//3], (center, images))
                images[i//3] = 693+i
        state = [unpack('<I',cpu.mem_read(scene.ds+n,4))[0] for n in (0x544c,0x5564)]
        yield (center,*images,*state)



def actor(room,x,y,face,zone,direct=False,speed=8):
    data=json.loads((ROOT/f'game/rooms/{room:04}.json').read_bytes())
    vm=prepare(x,y,face,room,zone,direct)
    cpu=vm.cpu
    cpu.mem_write(vm.DS+0x3123,bytes([zone]))
    for i,scaling in enumerate(data.get('scaling',[])):
        if scaling[1] == scaling[3]:
            continue
        scale=table(Original(), scaling)
        segment=0x4300+i*0x10
        cpu.mem_write(segment*16+6,scale)
        cpu.mem_write(vm.DS+0x6fb2+i*4,pack('<HH',0,segment))
    cpu.mem_write(vm.DS+0x38c4,pack('<H',255 if direct else data['areas'][zone]['scale']))
    cpu.mem_write(vm.DS+0x4fc2,pack('<H',speed))
    return vm


LEGS=[
    (34,744,125,1,442), (35,242,136,1,458), (33,774,134,0,435),
    (85,66,106,2,866), (218,154,93,3,0), (215,255,85,3,666),
    (203,284,110,1,668), (202,265,110,1,668), (205,46,120,0,669),
    (217,154,84,3,0), (209,111,125,1,662), (61,160,135,1,720),
]

def guide(route, crossing=False):
    stage,x,y,face,obj=route
    if crossing:
        x,y,face=guide(route)[1][-1][:3]
        obj=668
    room=58 if stage>=200 else stage
    scene=json.loads((ROOT/f'game/rooms/{room:04}.json').read_bytes())
    direct=room==58 and stage!=209
    o=actor(room,x,y,face,0,direct,speed=2 if stage==85 else 8)
    cpu=o.cpu
    if direct:
        for cls in [20,149]:
            cpu.reg_write(UC_X86_REG_SI,1)
            cpu.reg_write(UC_X86_REG_DI,cls)
            o.run(0x9a58,0x9aa9)
    if room==58:
        woods=json.loads((ROOT/'game/rooms/bosque.json').read_bytes())[str(stage)]
        for idx,a in enumerate(scene['areas']):
            a['flags']=0 if idx in woods['areas'] and (idx!=2 or crossing) else 128
    # EN y los cambios de sala fijan el bit de acceso. Se usa el mapa BX
    # del disco, con las variantes indicadas del bosque y del mapa de Mêlée.
    for idx,area in enumerate(scene['areas']):
        cpu.mem_write(0x42000+1+idx*20+17,bytes([area['flags']]))
    cpu.mem_write(o.DS+0x2e92,bytes([1]))
    def call(offset,*args):
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.mem_write(0x3f000,pack('<HH'+'h'*len(args),0x7000,0,*args))
        o.run(offset,0x7000,limit=50000)
    if stage==209 and not crossing:
        # La carga conserva las zonas de 217 antes de ejecutar EN de 209.
        prev=json.loads((ROOT/'game/rooms/bosque.json').read_bytes())['217']['areas']
        for idx in range(len(scene['areas'])):
            cpu.mem_write(0x42000+1+idx*20+17,bytes([0 if idx in prev else 128]))
    call(0xcae2,x,y)
    if stage==209 and not crossing:
        for idx,area in enumerate(scene['areas']):
            cpu.mem_write(0x42000+1+idx*20+17,bytes([area['flags']]))
    zone=cpu.mem_read(o.DS+0x6f32,1)[0]
    sx,sy=[unpack('<h',cpu.mem_read(o.DS+addr,2))[0] for addr in [0x2eea,0x2efe]]
    if not direct:
        cpu.mem_write(o.DS+0x3d1c,pack('<h',sx))
        cpu.mem_write(o.DS+0x3d90,pack('<h',sy))
        for offset in [0x4f55,0x3109,0x3123]:
            cpu.mem_write(o.DS+offset,bytes([zone]))
        cpu.mem_write(o.DS+0x38c4,pack('<H',scene['areas'][zone]['scale']))
    tx,ty,arrival=154,74,255
    if obj:
        loader=SeleccionDOS(room)
        index=loader.ids.index(obj)+1
        for offset,size in [(0x3fc6,2),(0x4052,2),(0x40de,1)]:
            p=offset+index*size
            value=bytes(loader.cpu.mem_read(loader.ds+p,size))
            if room==58 and size==2:
                target=next(layer for layer in woods['layers'] if layer['object']==obj)
                initial=next(row for row in scene['objects'] if row['id']==obj)
                key='x' if offset==0x3fc6 else 'y'
                value=pack('<h',unpack('<h',value)[0]+target[key]-initial[key])
            cpu.mem_write(o.DS+p,value)
        call(0xac42,index)
        tx,ty=[unpack('<h',cpu.mem_read(o.DS+addr,2))[0] for addr in [0x563c,0x59e4]]
        arrival=cpu.mem_read(o.DS+0x2283,1)[0]
    frames=order(o,tx,ty,arrival=arrival)
    return (zone,sx,sy,tx,ty,arrival),frames



def turn(vm, face):
    vm.cpu.mem_write(vm.DS+0x534d, bytes([face]))
    vm.cpu.reg_write(UC_X86_REG_SP, 0xf000)
    vm.cpu.mem_write(0x3f000, pack('<HHH', 0x7000, 0, 1))
    vm.run(0xcad0, 0x7000)
    return advance(vm)

def across_bridge():
    vm=actor(57,78,136,1,0)
    for i in [1,2]:
        vm.cpu.mem_write(0x42000+1+i*20+17,b'\x80')
    start=order(vm,110,125,arrival=1)[-1]
    for i in [1,2]:
        vm.cpu.mem_write(0x42000+1+i*20+17,b'\0')
    path=order(vm,211,86,arrival=3)
    return [start,*path],turn(vm,2),turn(vm,3)



def check_restock(rows):
    _,records,_,_,_=message_clock()
    code=records[30,'LS_0211'][2][7:]
    room=json.loads((ROOT/'game/rooms/0030.json').read_bytes())
    point=next(obj for obj in room['objects'] if obj['id']==408)
    x,y=point['approach']
    for obj,start,rest,back,owner in [(402,0x681,0x697,0x69b,0x6b6),(410,0x9f7,0xa0c,0xa11,0xa35)]:
        tx,ty=unpack('<HH',code[start+3:start+7])
        vm=actor(30,x,y,point['facing'],0)
        outward=order(vm,tx,ty)
        require(code[start+11:start+19]==pack('<BHBBHB',0x91,1,10,7,obj,0),'pose y estado')
        require(code[rest:rest+4]==pack('<BHB',0x91,1,3),'fin del gesto')
        # Se omite la orden de postura. Se cuentan las cesiones anteriores y posteriores.
        marks=timeline(30,'LS_0211',start+19,back,keep=[rest],skip={rest:rest+4})
        reach,pause=(mark[1] for mark in marks)
        if obj==402:
            require(code[back:back+5]==pack('<BHH',0xb6,1,408),'volver al tendero')
            home=order(vm,x,y,arrival=point['facing'])
        else:
            require(code[back:back+7]==pack('<BHHH',0x9e,1,x,y),'regreso de la escalera')
            home=order(vm,x,y)
        require(code[owner:owner+15]==pack('<BHBBHBBHBHB',0x29,obj,0,0x29,obj,15,0x5d,obj,1,24,255),
                'propietario y clase')
        expected=[]
        for i,p in enumerate(outward+[outward[-1]]*(pause//3)+home,1):
            t=3*(i-len(outward))
            expected.append((obj,3*i,*p[:3],10 if 0<=t<reach else 0,int(t>=0),int(t<pause+3*len(home))))
        found=[f for f in rows['restock'] if f[0]==obj]
        require(found==expected,('devolución',obj,len(found),len(expected),
                                   next(((f,e) for f,e in zip(found,expected) if f!=e),None)))
        print('LS 211',obj,'ida',len(outward),'gesto',reach,'de',pause,'pasos, vuelta',len(home),
              'ciclos, total',expected[-1][1],'pasos')


def check_shop(rows):
    a=delay(30,'LS_0200',0x1b,0x1f)
    b=delay(30,'LS_0212',0,4)
    require(rows['greeting']==[(a,b)],'saludo')
    bell=timeline(30,'LS_0207',6,0x31,keep=[0xa],skip={0xa:0x2d})
    require(rows['entry']==[(bell[0][1],)] and rows['bell']==[(bell[1][1],)],'campanilla')
    comments=[delay(30,'LS_0212',0x303,0x306,local=n) for n in range(600,1201,60)]
    require(comments==list(range(303,604,30)),'intervalos')
    intervals=dict(zip(range(600,1201,60),comments))
    expected=[(mask,cue,intervals[units],seed)
              for m in range(8) for mask,cue,units,seed in remarks(m)]
    require(rows['remark']==expected,'comentarios LS 212')
    print('LS 212,',len(expected),'comentarios con ocho combinaciones de hurto y compras')
    vm=actor(30,80,126,1,0)
    counter=order(vm,289,135)+turn(vm,0)[:1]
    require(rows['counter']==[p[:3] for p in counter], 'LS 207 regreso y giro')
    entry=order(actor(30,335,175,0,0,True),215,156)
    approach=order(actor(30,215,156,0,0,True),300,143)
    vm=actor(30,300,143,1,3)
    at_desk=order(vm,289,135)
    face=turn(vm,0)
    hero=order(actor(30,80,126,1,0),232,135,arrival=1)
    # La sonda omite el reproche con un clic. La siguiente orden empieza
    # en el paso inmediatamente posterior, aquí el 46.
    owner=approach+at_desk+face
    expected=[p[:3]+(80,126,1) for p in entry]
    expected.append(expected[-1])
    for i, frame in enumerate(hero):
        expected.append(owner[min(i,len(owner)-1)][:3]+frame[:3])
    require(rows['debt']==expected[:-1] and rows['ask']==[(1+3*(len(entry)+len(hero)),*expected[-1])],
            'regreso conjunto LS 204')
    require(rows['collect']==[(45,1),(46,2),(79,3),(91,4)],'demanda de pago')
    print('Tienda, saludo',a,'entrada',bell[0][1],'voz',bell[1][1],
          'comentarios',b,comments[0],comments[-1],'regreso',len(counter)-1,'ciclos y giro')
    print('LS 204, tramos del tendero',len(entry),len(approach),len(at_desk),'y de Guybrush',len(hero))


def check_guide(rows):
    gesture=delay(30,'SC_0064',0x33f,0x343)
    require(gesture==12,'gesto del bosque')
    lengths=[]
    for route in LEGS:
        stage=route[0]
        _,frames=guide(route)
        if stage==209:
            frames+=guide(route,True)[1]
        lengths.append(len(frames))
        # La pausa del cartel la gobierna la sala. Se abre entre órdenes.
        extra=gesture//3 if stage in (218,215,217) else 0
        count=len(frames)
        expected=[]
        for i in range(count+extra):
            retiring=1+3*(i+1-count) if extra and count-1<=i<count-1+extra else 0
            expected.append((stage,3*(i+1),*frames[min(i,count-1)][:3],retiring))
        found=[f for f in rows['guide'] if f[0]==stage]
        require(found==expected,('SC 64',stage,len(found),len(expected)))
    print('SC 64,',sum(lengths),'ciclos de marcha y giro en doce tramos',lengths,
          'más tres gestos de',gesture,'pasos')


def check_visit(rows):
    pause=timeline(61,'SC_0121',0x5b,0x83,skip={0x60:0x65,0x67:0x81},keep=[0x67])
    require(rows['greet']==[(t[1],) for t in pause],'saludo SC 121')
    delays=timeline(61,'SC_0121',0x373,0x38b,skip={0x377:0x387},keep=[0x377])
    start,follow=(t[1] for t in delays)
    path=order(actor(61,370,75,1,7,True),475,83)
    expected=[]
    for tick in range(3,start+3*len(path)+1,3):
        frame=(370,75,1) if tick<=start else path[(tick-start)//3-1][:3]
        expected.append((tick,int(tick<follow),*frame))
    require(rows['leave']==expected,'salida SC 121')
    hero=actor(61,78,129,1,1)
    wait=delay(61,'SC_0121',8,9)
    hide=order(hero,202,137)
    # En la muestra final el motor ya aplica el giro 246 de 0019.
    expected=[(wait+3*(i+1),*frame[:3]) for i,frame in enumerate(hide)]
    expected[-1]=(expected[-1][0],*turn(hero,2)[0][:3])
    require(rows['hide']==expected,'entrada SC 121')
    print('SC 121, escondite',len(hide),'ciclos, interior y saludo',*(p[1] for p in pause),
          'salida',start,'seguimiento',follow,'fin',start+3*len(path))


def check_house(rows):
    require(rows['camera']==list(house_camera()),'cámara 37, LS 201 y SC 49')
    commands=timeline(37,'SC_0060',0x17ca,0x17ec,keep=(0x17e1,0x17e8),
                      skip={0x17ca:0x17de,0x17e1:0x17e6,0x17e8:0x17ec})
    first,second=[event[1] for event in commands[:2]]
    initial=order(actor(37,155,129,0,3),145,129)
    hero=order(actor(37,105,129,1,1),94,107,arrival=3)
    host=order(actor(37,145,129,0,3),94,107,arrival=3)
    door=first+3*len(hero)
    expected=[]
    for tick in range(0,door+1,3):
        one=hero[(tick-first)//3-1][:3] if tick>first else (105,129,1)
        if not tick:
            two=(155,129,0)
        elif tick<=second:
            two=initial[min(tick//3,len(initial))-1][:3]
        else:
            two=host[(tick-second)//3-1][:3]
        expected.append((tick,*one,*two,int(tick==door)))
    require(expected==rows['chase'],'persecución SC 60')
    print('Sala 37, 960 decisiones de cámara, persecución con órdenes a',first,second,'y puerta a',door)


def check_flags(rows):
    samples=rows['flag']
    expect=list(flags(x[0] for x in samples[::3]))
    require(len(expect)==60 and samples==[frame for frame in expect for _ in range(3)],'banderines')
    rattle=delay(59,'LS_0200',0x12,0x65,{0x12:0x22,0x30:0x40,0x4e:0x5e})
    access=[delay(59,k,5,0xb) for k in ('LS_0203','LS_0204')]
    lights=[[delay(59,'LS_0202',pc,pc+3,local=i) for i in (6,12,18)] for pc in (0x2b,0x5f)]
    require((rattle,access,lights)==(39,[18,18],[[6,9,12],[6,9,12]]),'máquina, accesos o luces')
    print('Astillero, 60 ciclos de LS 205 y 180 pasos de motor, máquina',rattle,'accesos',access,'luces',lights)


def check_orders():
    # LS 202 se detiene justo antes de transferir el control a SC 2. Los
    # argumentos de chainScript en 002B son fijos en el orden 3, L2, L1.
    cpu,records,run,word,_=message_clock()
    code=records[57,'LS_0202'][2][7:]
    require(code[0x2b:0x37]==bytes.fromhex('42 02 01 03 00 81 02 40 81 01 40 ff'),'Dar')
    require(code[0x37:0x43]==bytes.fromhex('42 02 81 00 40 81 01 40 81 02 40 ff'),'Usar')
    cpu.mem_write(0x40000,code)
    for a,b,expected in [(637,889,(8,637,889)),(889,637,(8,889,637)),(378,637,(3,378,637)),
                         (637,378,(3,378,637)),(637,0,(3,0,637))]:
        cpu.mem_write(DS+0x6240,pack('<HHH',8,a,b))
        cpu.mem_write(DS+0x6f5a,pack('<HH',0,0x4000))
        for _ in range(12):
            pc=word(0x6f5a)
            if pc in (0x2b,0x37):
                break
            run(0x64fe,0x652a)
        actual=(3,b,a) if pc==0x2b else tuple(word(0x6240+i*2) for i in range(3))
        require(pc in (0x2b,0x37) and actual==expected,('orden puente',a,b,actual))


def check_training():
    from cursor_dos import Panel
    p=Panel()
    # La orden de SC 57 llama a la entrada 250 de OC 497. Ejecutamos la
    # aritmética dentro de esa entrada con los dos argumentos del disco.
    order=p.blocks[43,'SC_0057'][2][6+0xbc7:6+0xbd2]
    require(order==bytes.fromhex('37 f1 01 fa 01 0000 01 1e00 ff'),'pago del curso')
    for amount,pay in [(29,False),(30,False),(31,True),(60,True)]:
        p.var(194,amount)
        p.var(228,145)
        p.var(229,49)
        p.script(43,'SC_0057',0xa5d,(0xaac,))
        require((p.var(228),p.var(229))==((153,50) if pay else (145,49)),('oferta',amount))
        require(p.var(194)==amount,'abrir el menú no cobra')
        if pay:
            for i,offset in enumerate((5,8)):
                p.put(0x6240+2*i,int.from_bytes(order[offset:offset+2],'little'))
            p.script(38,'OC_0497',0x6a,(0x7e,))
            require(p.var(194)==amount-30,('cobro',amount))
    print('SC 57 y OC 497, sin pago con 29 y 30, saldos de 1 y 30 con 31 y 60')


def check_toll(rows):
    chars,units,c=warning()
    intervals=[delay(57,'LS_0203',0x11,0x14,local=t) for t in (240,300,360,420)]
    require(rows['warning']==[(interval,3*c) for interval in intervals],'aviso puente')
    require((chars,units,c)==(16,108,18),'duración del aviso')
    keys=[0,14,29,49,62,71,83]
    poses=timeline(57,'LS_0205',0,0x60,skip={i:i+3 for i in keys},keep=keys)
    hand=delay(57,'LS_0204',0x2e,0x40,{0x30:0x34,0x36:0x3a})
    path,left,right=across_bridge()
    require(rows['paid']==[frame[:3] for frame in path],'camino 636')
    moves=[(6,hand//3),(7,len(path)-1)]
    moves+=[(8+i,(b[1]-a[1])//3) for i,(a,b) in enumerate(zip(poses,poses[1:]))]
    # Se omite la voz para medir solo las capas de las posturas. Se leen
    # las celdas que DAA6 envía al dibujante sin parchear el avance BC60.
    layers,_=animation(20,2,moves)
    require([act for act,count in moves for _ in range(count)]==[r[0] for r in rows['guard']], 'poses')
    found=[tuple(zip(r[1::2],r[2::2])) for r in rows['guard']]
    require(layers==found,'capas del traje 20')
    turns=timeline(57,'LS_0204',0x81,0x94,keep=(0x85,0x8d),skip={0x85:0x89,0x8d:0x91})
    samples=[]
    for step in range(0,turns[-1][1],3):
        frames=right if step>=turns[1][1] else left
        passed=step-(turns[1][1] if frames is right else turns[0][1])
        samples.append((frames[min(passed//3,len(frames)-1)][2] if passed>=0 else path[-1][2],))
    require(samples==rows['turn'],'giros 246 y 247')
    print('Puente, avisos',intervals,'duración',3*c,'marcha',len(path)-1,'ciclos, traje 20',
          len(found),'ciclos y',sum(map(len,layers)),'celdas, giros',turns[-1][1],'pasos')


def main(exe):
    rows=trace(exe)
    check_extras(rows)
    check_gifts()
    check_machine()
    check_visits(rows)
    check_selection(rows)
    check_shop(rows)
    check_restock(rows)
    check_guide(rows)
    check_visit(rows)
    check_house(rows)
    check_flags(rows)
    check_orders()
    check_toll(rows)
    check_training()


if __name__=='__main__':
    main(sys.argv[1])
