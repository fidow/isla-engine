"""Cruces, servicio de mesas y retratos. Requiere la copia local y Unicorn."""
from struct import pack, unpack_from

from unicorn.x86_const import UC_X86_REG_AX, UC_X86_REG_SP
from bloques import children, index_disks, require, root
from marcha import prepare, order
from ritmo_melee import Scheduler
from seleccion_dos import SeleccionDOS


def layers(disk):
    # La orden de sala y la posición se leen sin traducir el nombre del actor.
    require(disk[28, 'LS_0204'][2][7+0x81:7+0x8a] ==
            bytes.fromhex('2d031c 0103b8018400'), 'líderes')
    require(disk[28, 'LS_0205'][2][7+0x25:7+0x2e] ==
            bytes.fromhex('2d061c 0106ac017d00'), 'cocinero sentado')
    vm = prepare(440, 110, 1, 28, 7)
    def draw(actors):
        vm.cpu.mem_write(vm.DS+0x5be8, bytes(28 if i in actors else 0 for i in range(1,13)))
        vm.cpu.mem_write(vm.DS+0x3d90, pack('<12h', *(actors.get(i,0) for i in range(1,13))))
        vm.cpu.reg_write(UC_X86_REG_SP, 0xf000)
        vm.run(0xb83e, 0xb8b4, limit=10000)
        return tuple(unpack_from(f'<{len(actors)}H', vm.cpu.mem_read(vm.DS+0x5018, 2*len(actors))))
    for actor, y in ((3,132),(6,125)):
        for feet in (110, y, 140):
            ids = draw({1:feet,actor:y})
            require(ids == ((1,actor) if feet<=y else (actor,1)), (feet,ids))
    for hero, chef, expected in [(110,140,(1,3,6)),(140,110,(6,3,1)),
                                 (125,120,(6,1,3)),(120,125,(1,6,3))]:
        require(draw({1:hero,3:132,6:chef}) == expected, (hero,chef))
    print('B83E. Diez cruces de actores, incluidos los dos empates.')


def crossing():
    vm = prepare(550,120,1,28,8)
    for flags,goal,positions in [
            (128,(595,125),[(557,121),(565,122),(573,123),(581,125),(589,126),(593,127)]),
            (0,(660,120),[(598,124),(606,122),(614,120),(622,119),(630,117),(638,116)])]:
        vm.cpu.mem_write(0x42000+1+20*10+17, bytes([flags]))
        path = order(vm,*goal)
        require([p[:2] for p in path] == positions, path)
        print('BD0C y B81C. Zona 10, marca', flags, positions)


def tables():
    scene = SeleccionDOS(28)
    cpu = scene.cpu
    directory = next(b for _,t,b in children((root/'MONKEY/000.LFL').read_bytes(),0) if t==b'0O')
    def word(address,value):
        cpu.mem_write(scene.ds+address,pack('<H',value))
    word(0x7740,12)
    word(0x5be8,28)
    pos = next(p+6 for p,t,b in children(scene.room,6) if t==b'BX')
    word(0x4f8a,pos)
    cpu.mem_write(0x40000+pos+1+20*10+17,bytes([128]))
    targets = [(114,130),(235,135),(201,135),(285,135),(55,131),
               (114,130),(203,135),(114,130),(201,135),(55,131)]
    count = 0
    for obj in range(341,370):
        x,y = targets[(obj-341)//3]
        cpu.mem_write(scene.ds+0x456a+obj, directory[11+4*obj:12+4*obj])
        for dx in (-5,-4,0,4,5):
            for dy in (-5,-4,0,4,5):
                word(0x3d1c,x+dx)
                word(0x3d90,y+dy)
                cpu.reg_write(UC_X86_REG_SP,0xf000)
                cpu.mem_write(0x3f000,pack('<HHHH',0x4444,0,1,obj))
                scene._run(0x70a0,0x4444,100000)
                value = cpu.reg_read(UC_X86_REG_AX)
                require(value==max(abs(dx),abs(dy)), (obj,dx,dy,value))
                count += int(value<5)
    print('70A0. 725 distancias desde Guybrush,', count, 'activan el desvío de LS 217.')


def timers(disk):
    def ls(n,room=28):
        return disk[room,f'LS_{n:04}'][2][7:]
    s = Scheduler()
    for n,start,end,ticks in [(211,3,4,1),(211,30,33,301),(212,0,8,102),
                              (214,11,15,6),(214,65,66,1),(215,12,16,4),
                              (215,51,55,5),(215,59,63,2),(216,103,104,1)]:
        require(s.run(ls(n),start,end,local={0:1800},limit=600)==ticks, (n,start,s.tick))
    require(ls(216)[0x17:0x1b]==bytes.fromhex('62d3 62d4'),'cancelación de LS 211 y 212')
    # Dos ranuras reales. Se prepara el instante después de la liberación de
    # la escena y se para antes de cargar LS 216 o de mover al personaje.
    for units, winner, expected in [(1800,0x20,102),(60,0x39,11)]:
        def install(m,pc):
            if pc != 0:
                return
            m.cpu.mem_write(m.vm.DS+0x6054,b'\x02')
            m.cpu.mem_write(m.vm.DS+0x60b8,b'\x02')
            m.word(0x60ce,211)
            m.word(0x600a,30)
            m.word(0x600c,0)
            m.cpu.mem_write(0x44000,ls(211))
            m.word(0x6284,units)
        require(s.run(ls(212),0,winner,callback=install)==expected,(units,s.events))
        remaining = s.number(0x606e if units==1800 else 0x606a,4)
        require(remaining==(1188 if units==1800 else 234),remaining)
        print('Plazos simultáneos. LS', 212 if units==1800 else 211,
              'vence en el ciclo',expected,'y quedan', remaining,'unidades del otro.')
    for room,number,pc in [(79,88,0x34),(81,89,0x34),(82,90,0x2f)]:
        body = disk[room,f'SC_{number:04}'][2][6:]
        require(s.run(body,pc,pc+3)==3, ('saludo',room))
    for room,n,pc,frames,holds in [(79,200,0,3,1),(81,200,23,4,1),
                                    (82,200,10,4,1),(82,201,0,2,2)]:
        code = ls(n,room)
        starts = [pc+i*(7+holds) for i in range(frames)]
        require(all(code[a]==5 for a in starts), (room,starts))
        require(s.run(code,pc,starts[-1]+7+holds,{a:a+7 for a in starts})==frames*holds,room)
    print('Reloj 649C. 9 tramos de servicio y 7 de retratos.')


def service_paths(disk,exe):
    from subprocess import check_output
    output = check_output([exe,'--servicio'],text=True)
    actual = [[] for _ in range(29)]
    for line in output.splitlines():
        table,tick,phase,x,y,face = map(int,line.split())
        require(tick==len(actual[table])+1,(table,tick))
        actual[table].append((x,y,face))
    scene = SeleccionDOS(28)
    code = disk[28,'LS_0216'][2][7:]
    total = 0
    for table in range(29):
        # Cargar en el planificador el directorio, los OC y la sala. La
        # ranura de guion de Scheduler ocupa otro segmento.
        s = Scheduler()
        cpu,ds = s.cpu,s.vm.DS
        def put(offset,value):
            cpu.mem_write(ds+offset,bytes([value]))
        def load(offset):
            return s.number(offset,1)
        cpu.mem_map(0x50000,0x20000)
        cpu.mem_write(ds,bytes(scene.cpu.mem_read(scene.ds,65536)))
        cpu.mem_write(0x50000,scene.room)
        s.word(0xe000+28*4+2,0x5000)
        s.word(0x7740,12)
        bx = next(p+6 for p,t,b in children(scene.room,6) if t==b'BX')
        s.word(0x4f8a,bx)
        cpu.mem_write(0x50000+bx+1+20*10+17,b'\x80')
        # Actor 6 al terminar la orden de apertura sobre la puerta 323.
        a = 6
        put(0x5be7+a,28)
        s.word(0x3d1a+2*a,660)
        s.word(0x3d8e+2*a,100)
        s.word(0x38c2+2*a,255)
        put(0x4e24+a,0)
        s.word(0x4fc0+2*a,8)
        s.word(0x4ffc+2*a,2)
        for i,base in enumerate((0x1d86,0x6158,0x7250,0x44d6,0x728e),1):put(base+a,i)
        for base in (0x4f54,0x3108,0x3122):put(base+a,255)
        put(0x228c+a*3,0x30)
        def position():
            return s.number(0x3d1a+2*a),s.number(0x3d8e+2*a),load(0x4e24+a)
        def path():
            for _ in range(120):
                cpu.reg_write(UC_X86_REG_SP,0xf000)
                s.vm.run(0xb81c,0xb83d,limit=50000)
                yield position()
                if not load(0x4dce+a):return
            raise AssertionError(('marcha sin fin',table))
        # La primera marcha se sustituye por putActor en el mismo turno.
        require(s.run(code,0x20,0x41)==2,table)
        require(position()==(593,127,0) and load(0x4f54+a)==9,position())
        expected = [position()]*2
        # Fijar solo el resultado del sorteo de mesa y conservar el orden
        # de los cuatro guiones de la sala. El viaje no se interrumpe.
        s.run(code,0x58,0x5c,local={0:341+table})
        expected.extend(path())
        require(s.run(code,0x67,0x71)==1,table)
        expected.append(position())
        s.run(code,0x71,0x75)
        expected.extend(path())
        s.run(code,0x7d,0x8d)
        expected.extend(path())
        for i,(wanted,drawn) in enumerate(zip(expected,actual[table]),1):
            require(wanted==drawn,(table,i,wanted,drawn))
        require(len(expected)==len(actual[table]),(table,len(expected),len(actual[table])))
        total+=len(expected)
    # LS 220 activo en una segunda ranura hasta antes de la sexta consulta.
    def talking(s,pc):
        if not s.tick and pc==0x67:s.word(0x60ce,220)
        if pc==0x68 and s.tick==6:put(0x6054,0)
    require(s.run(code,0x67,0x71,callback=talking,parallel=[(bytes([128]*40),0,{})],limit=20)==6,'LS 220')
    print(f'LS 216. {total} posiciones y orientaciones en 29 visitas. Espera de LS 220 comprobada.')


if __name__ == '__main__':
    import sys
    records = index_disks(root/'MONKEY')
    layers(records)
    crossing()
    tables()
    timers(records)
    if len(sys.argv)>1:service_paths(records,sys.argv[1])
