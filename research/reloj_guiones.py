"""Ensayo aislado del contador de espera de la edición DOS española."""
import subprocess
import sys
from struct import pack, unpack_from
from unicorn import Uc, UC_HOOK_CODE, UC_ARCH_X86, UC_MODE_16
from unicorn.x86_const import (UC_X86_REG_CS, UC_X86_REG_DS, UC_X86_REG_SS,
                              UC_X86_REG_SP, UC_X86_REG_IP, UC_X86_REG_AX)
from analizar import ROOT, unpack
from bloques import index_disks, require

DS = 0x197b0
BASE = 0x40000

def verify(program=None,duel_probe=None):
    image,meta=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    records=index_disks(ROOT/'MONKEY')
    duel=records[88,'SC_0097'][2][6:]
    h=bytes.fromhex
    require(meta['entry']==0x14b78 and unpack_from('<H',image,0x14b86)[0]*16==DS,'segmento')
    # PIT. Tres variantes incrementan por pulso y AdLib una vez cada dos.
    for pc,divisor in [(0x11467,5041),(0x11bc4,5041),(0x1380c,5041),(0x129b6,2521)]:
        require(image[pc:pc+13]==h('b0 b6 e643 b8')+pack('<H',divisor)+h('e640 8ac4 e640'),hex(pc))
    for pc in (0x114b1,0x11c39,0x1389c,0x12d56):
        require(image[pc:pc+5]==h('26 ff06 d02e'),hex(pc))
    require(image[0x12d47:0x12d52]==h('fe0e a503 7513 c606 a503 02'),'división de AdLib')
    require(image[0x3e8:0x3f0]==h('8b3e d02e d1ef d1ef'),'cuatro pulsos')
    require(image[0x3fa:0x400]==h('393e 5677 77e8'),'Var 19')
    require(image[0x46a:0x46f]==h('900e e82d60'),'despacho posterior al reloj')
    require(image[0x6ca4:0x6cbb]==h('56 be0100 eb01 46 83fe14 7d0c 80bc526000 75f3 8bc6 5e cb'),'primera ranura libre')
    require(records[10,'SC_0001'][2][6+0x760:6+0x765]==h('1a13000600'),'ritmo habitual')
    require(duel[:10]==h('9a02401300 1a13000a00'),'ritmo SC 97')
    require(duel[0x14a:0x153]==h('2e1e0000 9a13000240'),'espera antes de restaurar')
    pier=records[83,'SC_0062'][2][6:]
    require(pier[0x46:0x4a]==h('2e780000'),'espera SC 62')
    for start,count in [(0xbb,2),(0x11f,1),(0x1a1,5),(0x1bb,4),(0x1c3,25)]:
        require(pier[start:start+count]==bytes([0x80])*count,hex(start))
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,image)
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,0x3000)
    def run(start,stop):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=50000)
        require(cpu.reg_read(UC_X86_REG_IP)==stop,(hex(start),hex(cpu.reg_read(UC_X86_REG_IP))))
    def read(offset,n=2):
        return int.from_bytes(cpu.mem_read(DS+offset,n),'little')
    def word(offset,value):
        cpu.mem_write(DS+offset,pack('<H',value))
    child=records[88,'SC_0098'][2][6:]
    def slot(i,number):
        cpu.mem_write(DS+0x6052+i,b'\x02')
        cpu.mem_write(DS+0x60b6+i,b'\x02')
        word(0x60ca+2*i,number)
    # Los guiones ya están en memoria. Sustituir solo el acceso al recurso.
    def load_script(cpu,addr,size,user):
        i=read(0x6000,1)
        word(0x7704,0)
        word(0x7706,(BASE>>4)+0x200*i)
        cpu.reg_write(UC_X86_REG_IP,0x65a6) # retf
    cpu.hook_add(UC_HOOK_CODE,load_script,begin=0x65b8,end=0x65b8)
    cpu.mem_write(DS+0x6052,bytes(20))
    hits=[]
    # El manejador ha leído el índice. Registrar sin acceder a la tarjeta.
    def sound(cpu,addr,size,user):
        hits.append((tick,cpu.reg_read(UC_X86_REG_AX)))
        cpu.reg_write(UC_X86_REG_IP,0x8147)
    cpu.hook_add(UC_HOOK_CODE,sound,begin=0x813f,end=0x813f)
    cpu.mem_write(DS+0x44e3,b'\x00')
    def install(i,number,s,pc):
        slot(i,number)
        cpu.mem_write(BASE+i*8192,s)
        word(0x6002+4*i,pc)
        word(0x6004+4*i,0)
        cpu.mem_write(DS+0x6066+4*i,bytes(4))

    def countdown(i,units,interval):
        state=0x6052+i
        counter=0x6066+4*i
        require(read(state,1)==1 and read(counter,4)==units,('inicio',units))
        word(0x7756,interval)
        observed=[units]
        for n in range(1,64):
            # Intervalo exacto, sin ralentización ni avance rápido.
            word(0x2ed0,interval*4)
            run(0x3e8,0x423)
            observed.append(read(counter,4))
            if read(state,1)==2:break
        require(observed==list(range(units,-1,-interval))+[0] and read(state,1)==2,observed)
        print('delay',units,'intervalo',interval,'ciclos',n,'contador',observed)

    # El primer ciclo incluye la espera de SC 97 por el último intercambio y la primera
    # llamada de sonido de SC 98. Se omite la preparación de poses.
    for parent,actor in [(1,2),(2,1)]:
        cpu.mem_write(DS+0x6052,bytes(20))
        hits.clear()
        install(parent,97,duel,0x140)
        install(actor,98,child,0x20d)
        cpu.mem_write(DS+0x544c,pack('<I',0xa943de35))
        cpu.mem_write(DS+0x5564,pack('<I',0x37a9ed27))
        for tick in range(9):
            run(0x649c,0x64d7)
            if read(0x6052+parent,1)==1:break
        require(tick==(7 if parent<actor else 6) and read(0x6052+actor,1)==0,'orden')
        require(hits==list(enumerate((38,41,41,38,40,40))),hits)
        print('SC 97 y 98 en ranuras',parent,actor,'sonidos',hits,'espera desde ciclo',tick)
        countdown(parent,30,10)

    cpu.mem_write(DS+0x6052,bytes(20))
    install(1,62,pier,0x46)
    run(0x649c,0x64d7)
    countdown(1,120,6)

    lesson=records[43,'SC_0057'][2][6:]
    require(lesson[0x10ac:0x10b1]==bytes([0x80])*5,'desenvainar')
    for pc in (0x10db,0x10fb,0x11ca,0x11e0,0x13ef,0x1469,0x14b1):
        extra=int(pc==0x14b1)
        end=pc+10+extra
        for parent,actor in [(1,2),(2,1)]:
            cpu.mem_write(DS+0x6052,bytes(20))
            hits.clear()
            # Detener el padre al alcanzar la instrucción siguiente.
            install(parent,57,lesson[:end]+bytes([0x80]),pc)
            install(actor,98,child,0x20d)
            for tick in range(10):
                run(0x649c,0x64d7)
                if read(0x6002+4*parent)==end+1:break
            require(tick==(7 if parent<actor else 6)+extra,(hex(pc),tick))
            require([t for t,s in hits]==list(range(6)) and all(38<=s<=41 for t,s in hits),hits)
            print('SC 57',hex(pc),'ranuras',parent,actor,'ciclos',tick)

    # SC 57 llama realmente a SC 139 y SC 98. Se omiten el vídeo y el dispositivo de audio.
    orders=next(v[2][6:] for (_,name),v in records.items() if name=='SC_0139')
    def resource(cpu,addr,size,user):
        i=read(0x6000,1)
        n=read(0x60ca+2*i)
        if n in (98,139):
            cpu.mem_write(BASE+i*8192,child if n==98 else orders)
    cpu.hook_add(UC_HOOK_CODE,resource,begin=0x65b8,end=0x65b8)
    until=0
    calls=[]
    moves=[]
    def opcode(cpu,addr,size,user):
        nonlocal until
        i=read(0x6000,1)
        n=read(0x60ca+2*i)
        pc=read(0x6f5a)-1
        if n==139 and pc in (0x22,0x56,0x79,0xa9,0xdb):
            end=orders.index(0,pc+3)
            calls.append((tick,i,read(0x7730+200)))
            until=tick+(60+(9-level)*(end-pc-3)+5)//6
            word(0x7736,1)
            word(0x6f5a,end+1)
            cpu.reg_write(UC_X86_REG_IP,0x652a)
        if n==98 and pc==0x20d:
            moves.append((tick,i,*(read(0x6240+34*i+2*j) for j in (2,4,5,6,7))))
    cpu.hook_add(UC_HOOK_CODE,opcode,begin=0x6526,end=0x6526)
    # OC 592 en un hueco libre. Aislar el primer retorno de SC 57 con una
    # cesión, sin ejecutar el diálogo ni cargar la sala en este ensayo.
    door=records[43,'OC_0592'][2]
    require(door[0x24:0x28]==h('0a39ff00'),'puerta 592')
    for first in (1,2,3):
        cpu.mem_write(DS+0x6052,bytes(20))
        for i in range(1,first):
            cpu.mem_write(DS+0x6052+i,b'\x01')
        install(first,592,door,0x24)
        cpu.mem_write(BASE+(first+1)*8192,b'\x80')
        run(0x649c,0x64d7)
        require(read(0x6052+first,1)==0 and read(0x6053+first,1)==2,'retorno de la puerta')
        require(read(0x60ca+2*(first+1))==57 and read(0x6002+4*(first+1))==1,'inicio SC 57')
    print('OC 592 libera la ranura inmediatamente anterior cuando no hay huecos previos')

    # SC 2 → OC 592 → SC 57 → SC 17. Mantener el asignador y el retorno anidado.
    sentence=records[10,'SC_0002'][2][6:]
    verbs=records[10,'SC_0017'][2][6:]
    cpu.mem_write(0x4f000,door)
    # Proporcionar la dirección del objeto de sala. 697E busca el verbo en su tabla.
    def lookup(cpu,addr,size,user):
        word(0x38dc,0)
        word(0x38de,0x4f00)
        cpu.reg_write(UC_X86_REG_AX,1)
        cpu.reg_write(UC_X86_REG_IP,0xaa69)
    cpu.hook_add(UC_HOOK_CODE,lookup,begin=0xaa56,end=0xaa56)
    word(0x34ba,0)
    word(0x34bc,0)
    # Primera cesión tras ocultar los verbos. SC 12 solo actualiza la interfaz.
    def nested(cpu,addr,size,user):
        i=read(0x6000,1)
        n=read(0x60ca+2*i)
        code={592:door,57:lesson[:0x10]+bytes([0x80]),17:verbs,12:bytes([0xa0])}.get(n)
        if code is not None:cpu.mem_write(BASE+i*8192,code)
    loader=cpu.hook_add(UC_HOOK_CODE,nested,begin=0x65b8,end=0x65b8)
    def skip_ui(cpu,addr,size,user):
        i=read(0x6000,1)
        if read(0x60ca+2*i)==17:
            pc=read(0x6f5a)-1
            if pc in (0x68,0xa5):
                word(0x6f5a,0x99 if pc==0x68 else 0x172)
                cpu.reg_write(UC_X86_REG_IP,0x652a)
    cpu.hook_add(UC_HOOK_CODE,skip_ui,begin=0x6526,end=0x6526)
    cpu.mem_write(DS+0x6052,bytes(20))
    # SC 23 ocupa una ranura hasta stopScript(23) en SC 17.
    slot(1,23)
    cpu.mem_write(DS+0x6053,bytes([1]))
    install(2,2,sentence,0x395)
    word(0x6240+68,1)
    word(0x6240+70,592)
    word(0x6240+72,0)
    run(0x649c,0x64d7)
    require([read(0x6052+i,1) for i in range(1,6)]==[0,0,0,2,0],'retorno de SC 2, OC 592 y SC 17')
    require(read(0x60ca+8)==57 and read(0x6002+16)==0x11,'SC 57 tras ocultar verbos')
    cpu.hook_del(loader)
    # Omitir las instrucciones de dibujo de los dos actores.
    def pose(cpu,addr,size,user):
        i=read(0x6000,1)
        if read(0x60ca+2*i)==98 and read(0x6f5a)==0x1f5:
            word(0x6f5a,0x20d)
            cpu.reg_write(UC_X86_REG_IP,0x652a)
    cpu.hook_add(UC_HOOK_CODE,pose,begin=0x6526,end=0x6526)
    for begin,end,count,extra in [(0x10ac,0x1105,3,5),(0x11be,0x11ea,2,0),(0x1444,0x1478,1,0),(0x14a5,0x14bc,1,1)]:
        hits.clear()
        moves.clear()
        word(0x7736,0)
        install(4,57,lesson[:end]+bytes([0x80]),begin)
        for tick in range(26):
            run(0x649c,0x64d7)
            if read(0x6002+16)==end+1:break
        start=5 if begin==0x10ac else 0
        require(tick==count*6+extra,(hex(begin),tick))
        require([m[:2] for m in moves]==[(start+6*j,1) for j in range(count)],moves)
        require([t for t,s in hits]==list(range(start,start+count*6)),hits)
    print('SC 2, OC 592, SC 57 y SC 17. Tres ranuras libres, ejercicios de 23, 12, 6 y 7 ciclos')

    def series(parent):
        nonlocal tick,until
        cpu.mem_write(DS+0x6052,bytes(20))
        hits.clear()
        calls.clear()
        moves.clear()
        install(parent,57,lesson[:0x1405]+bytes([0x80]),0x13c2)
        cpu.mem_write(DS+0x544c,pack('<I',0xa943de35))
        cpu.mem_write(DS+0x5564,pack('<I',0x37a9ed27))
        word(0x7730+536,0)
        word(0x7730+538,0)
        until=0
        for tick in range(145):
            if tick>=until:word(0x7736,0)
            run(0x649c,0x64d7)
            if read(0x6002+4*parent)==0x1406:break
        interval=6 if parent>=3 else 7
        require(tick==20*interval and len(hits)==120,(parent,level,tick,len(hits)))
        require([m[0] for m in moves]==list(range(0,tick,interval)),moves)
        require([t for t,s in hits]==[t for t in range(tick) if t%interval<6],hits)
        require(all(m[1]==(2 if parent>=3 else 3) for m in moves),moves)
        require(calls and all(i==(2 if parent==1 else 1) for t,i,n in calls),calls)
        require(read(0x6052+calls[0][1],1)==0,'stopScript(139)')
        sounds=dict(hits)
        ordersAt={t:n for t,i,n in calls}
        return [(level,t,ordersAt.get(t,0),*moves[t//interval][3:],sounds.get(t,0)) for t in range(tick)]

    expected=[]
    for level in range(10):
        for parent in (1,2,3,4):
            result=series(parent)
            if parent==4:expected.extend(result)
    print('SC 57, 98 y 139. 40 series, 800 ataques y 4800 sonidos')
    if program:
        raw=subprocess.check_output([program,'--clase'],text=True)
        actual=[tuple(map(int,line.split())) for line in raw.splitlines()]
        require(len(expected)==len(actual),len(actual))
        for a,b in zip(expected,actual):
            require(a==b,(a,b))
        print('Coinciden 1200 ciclos de ataque, órdenes y sonido con tres ranuras anteriores libres')

    # Cada menú sortea al entrar y tras cada ciclo sin respuesta.
    for start in (0x345,0x8bf,0xbb6,0xe3f,0x18ca,0x1b9e):
        cpu.mem_write(DS+0x6052,bytes(20))
        install(4,57,lesson[:start+10]+bytes([0x80]),start-5)
        cpu.mem_write(DS+0x544c,pack('<I',0xa943de35))
        cpu.mem_write(DS+0x5564,pack('<I',0x37a9ed27))
        for tick in range(11):
            if tick==10:word(0x7730+386,120)
            run(0x649c,0x64d7)
            require(read(0x6012)==start+(11 if tick==10 else 5),(start,tick,read(0x6012)))
            if tick==0:require(read(0x7730+200)==0,'primer sorteo')
            if tick==9:state=read(0x544c,4),read(0x5564,4)
        require(state==(2609424047,1305466667),'diez sorteos')
        require(state==(read(0x544c,4),read(0x5564,4)),'sorteo extra al elegir')
    print('Seis menús, diez ciclos de espera',state)

    # Conservar una única tabla de ranuras desde SC 2 hasta la última estocada.
    import re
    scripts={}
    skip={}
    menuRows=[]
    owned={391,402}
    options=set()
    def add(number,room,name):
        key=room,name
        data=records[key][2]
        scripts[number]=data[0 if name.startswith('OC') else 7 if name.startswith('LS') else 6:]
        path=next((ROOT/'src/salas').glob(f'*/LE/LF_{room:04d}/**/{name}.sc'))
        lines=re.findall(r'^([0-9A-F]{4}): *(.*)$',path.read_text('latin1'),re.M)
        for (addr,op),(after,_) in zip(lines,lines[1:]):
            if number==57 and op.startswith('VerbOps') and 'Key(Var[229])' in op:
                pc=int(addr,16)
                require(lesson[pc:pc+9]==h('fa6400450000e40002') and
                        lesson[int(after,16)-5:int(after,16)]==h('0692e500ff'),op)
                options.add(pc)
            if op.startswith(('print','WaitForActor','WaitForMessage','ActorOps','animateCostume','walkActor','putActor','drawObject','setState','startSound','InitCharset','VerbOps','Userput','Cursor','cutscene','endCutscene','endOverride','Resource','RoomColor','lights','doSentence','setOwnerOf','setObjectName')):
                skip[number,int(addr,16)]=int(after,16)
    for n in (5,6,7,11,12,17,32):add(n,10,f'SC_{n:04d}')
    add(57,43,'SC_0057')
    add(110,88,'SC_0110')
    add(497,38,'OC_0497')
    scripts[592]=door
    for r in (43,76,60):
        add(r+100,r,'EN')
        add(r+110,r,'EX')
    for r in (43,76):add(r+200,r,'LS_0200')
    # Adaptar loadRoom a llamadas a las salidas y entradas sin cambiar la
    # longitud de las instrucciones del guion principal.
    room=43
    rooms=[]
    bridge={}
    script=bytearray(lesson[:0x14bc]+bytes([0x80]))
    for addr,target in [(0x578,76),(0x76a,43),(0x100f,60),(0x1405,0),(0x142c,60),(0x1478,0),(0x14a3,60)]:
        bridge[addr]=(len(script),target)
        for n in [7]+([room+110] if room else [])+[5]+([target+100] if target else [])+[6]:
            script.extend([0x0a,n,255])
        script.extend(bytes([0x18])+pack('<h',addr+2-len(script)-3))
        room=target
    scripts[57]=bytes(script)
    room=43
    cpu.mem_write(0x4f100,scripts[497])
    def resolve(cpu,addr,size,user):
        if read(0x60ca+2*read(0x6000,1))==57:
            word(0x38de,0x4f10)
            cpu.reg_write(UC_X86_REG_AX,0)
    def code(cpu,addr,size,user):
        i=read(0x6000,1)
        n=read(0x60ca+2*i)
        if n==200:n+=room
        if n in scripts:cpu.mem_write(BASE+i*8192,scripts[n])
    lesson_seed=None
    def display(cpu,addr,size,user):
        nonlocal room,until,lesson_seed
        i=read(0x6000,1)
        n=read(0x60ca+2*i)
        if n==200:n+=room
        pc=read(0x6f5a)-1
        target=None if n==57 and pc>=0x14bc else skip.get((n,pc))
        if pc==0 and n in (243,276,110,32):starts.append(n)
        if n==32 and pc==0:menuRows.append([])
        if n==57:
            if pc==0x10ac:
                lesson_seed=(read(0x544c,4),read(0x5564,4))
            if pc in options:
                menuRows[-1].append(tuple(read(0x7730+2*j) for j in (100,228,229)))
            if pc==0x142f:
                # La frase de mejora reemplaza la última orden de SC 139.
                length=lesson.index(0,pc+3)-pc-3
                until=tick+(60+(9-level)*length+5)//6
                word(0x7736,1)
            if pc in bridge:
                target,room=bridge[pc]
                rooms.append(room)
            if pc in (0x57b,0x1016):target=pc+5
            if pc in (0xb56,0xcec,0xde4,0x131e):
                word(0x7730,int((402 if pc==0xcec else 391) in owned and pc!=0x131e))
                target=pc+(4 if pc==0x131e else 5)
            if pc in (0xb71,0xdff,0xf28,0xfe0,0xc6b):
                chicken.append(pc)
            if pc in menus and read(0x7730+386):
                require(tick==voiceEnd+2 and read(0x7730+386)==chosen,'entrega de SC 14')
                answers.append(pc)
        if target is not None:
            word(0x6f5a,target)
            cpu.reg_write(UC_X86_REG_IP,0x652a)
    cpu.hook_add(UC_HOOK_CODE,resolve,begin=0xaa56,end=0xaa56)
    cpu.hook_add(UC_HOOK_CODE,code,begin=0x65b8,end=0x65b8)
    cpu.hook_add(UC_HOOK_CODE,display,begin=0x6526,end=0x6526)
    cpu.mem_write(DS+0x6052,bytes(20))
    slot(1,23)
    cpu.mem_write(DS+0x6053,bytes([1]))
    install(2,2,sentence,0x395)
    word(0x6240+68,1)
    word(0x6240+70,592)
    word(0x6240+72,0)
    word(0x7730+388,100)
    word(0x7730+2,1)
    word(0x7736,0)
    word(0x7756,6)
    level=6
    answers=[]
    chicken=[]
    menus=(0x34a,0x8c4,0xbbb,0xe44)
    choices=[120,120,120,120,123,120,122,124,120]
    voice=records[10,'SC_0014'][2][6:6+0x10a]+bytes([0xa0])
    voiceEnd=-3
    moves.clear()
    hits.clear()
    starts=[]
    calls.clear()
    until=0
    for tick in range(500):
        # Una voz de tres ciclos. SC 14 espera en 00FE y cede dos veces.
        if tick>voiceEnd+2 and read(0x6012) in menus:
            require(not read(0x6053,1),'ranura de la voz')
            chosen=choices[len(answers)]
            install(1,14,voice,0xfe)
            word(0x6242+34,chosen)
            voiceEnd=tick+3
            word(0x7736,1)
        if tick>=max(until,voiceEnd):word(0x7736,0)
        if tick:
            word(0x2ed0,24)
            run(0x3e8,0x423)
        run(0x649c,0x64d7)
        if read(0x6012)==0x14bd:break
    require(read(0x6012)==0x14bd,'última estocada')
    require(rooms==[76,43,60,0,60,0,60],rooms)
    require(answers==[0x34a]+[0x8c4]*3+[0xbbb]*2+[0xe44]*3,answers)
    require(chicken==[0xb71,0xc6b,0xb71,0xdff,0xf28,0xfe0],chicken)
    require(starts==[243,32,276,276]+[32]*8+[110,110],starts)
    require(read(0x7730+388)==70,'pago de 30')
    require([m[1] for m in moves]==[1]*5+[2]*20+[1]*5,moves)
    require(all(i==1 for t,i,n in calls) and calls,calls)
    require([t for t,s in hits]==[m[0]+j for m in moves for j in range(6)],hits)
    require(moves[24][0]-moves[5][0]==19*6,'ritmo de la máquina')
    print('Desde la puerta hasta la última estocada. Nueve respuestas, siete cargas y 30 ataques')
    if duel_probe:
        require(lesson_seed,'generador en 10AC')
        data=' '.join(map(str,lesson_seed))+'\n'
        raw=subprocess.check_output([duel_probe,'--clase'],input=data,text=True)
        actual=[tuple(map(int,line.split())) for line in raw.splitlines()]
        expected=[(*moves[i//6][3:],sound) for i,(_,sound) in enumerate(hits)]
        require(len(expected)==180 and len(actual)==181,(len(expected),len(actual)))
        for i,(before,after) in enumerate(zip(expected,actual[:-1],strict=True)):
            require(before==after,('clase',i,before,after))
        require(actual[-1]==(read(0x544c,4),read(0x5564,4)),('azar de la clase',actual[-1]))
        print('Coinciden 180 órdenes, las poses de los 30 ataques y el azar final.',lesson_seed,actual[-1])

    # Teclas consecutivas aunque los números de verbo no lo sean.
    def check_keys(expected):
        require(len(menuRows)==len(expected),menuRows)
        for rows,verbs in zip(menuRows,expected):
            require(rows==[(verb,145+8*j,49+j) for j,verb in enumerate(verbs)],rows)
    check_keys([[120,121,123],[120,121,122],[120,121],[120,121],
                [120,121,122,123],[120,121,122,123],[120,124,122],[120,124],[120,124]])
    menuRows.clear()
    # Reutilizar los bits 106 y 107 del pago y reiniciar los locales de SC 57.
    # Desde el saludo 0108, comprobar dos negativas y una nueva visita.
    for refusals in (2,0):
        cpu.mem_write(DS+0x6052,bytes(20))
        cpu.mem_write(DS+0x6240+34*4,bytes(34))
        install(4,57,scripts[57],0x108)
        chicken.clear()
        starts.clear()
        word(0x7736,0)
        run(0x649c,0x64d7)
        require(read(0x6012)==0xe44 and chicken==[0xdff],'regreso al menú de espada')
        for attempt in range(refusals):
            chosen=124
            install(1,14,voice,0xfe)
            word(0x6242+34,chosen)
            voiceEnd=tick+1
            for _ in range(3):
                tick+=1
                run(0x649c,0x64d7)
            require(read(0x6012)==(0xe44 if attempt==0 else 0x1002),'rechazo de espada')
        require(read(0x7730+388)==70 and len(starts)==1+min(refusals,1),'pago repetido')
    print('Dos negativas cierran la puerta. Al volver se conservan los 70 doblones y reaparece el pollo')

    check_keys([[120,124,122],[120,124,122],[120,124,122]])
    menuRows.clear()
    # Volver a abrir las opciones sin pollo, sin espada o sin dinero suficiente.
    for pc,cash,owned in [(0x140,70,set()),(0xa5a,30,set()),(0xa5a,30,{391}),
                          (0xce9,30,{391}),(0xce9,30,{402})]:
        cpu.mem_write(DS+0x6052,bytes(20))
        cpu.mem_write(DS+0x6240+34*4,bytes(34))
        word(0x7730+388,cash)
        install(4,57,scripts[57],pc)
        run(0x649c,0x64d7)
        require(read(0x6012) in menus,'espera de respuesta')
    check_keys([[120,121,122,123],[121,122],[121,122,123],[121,124,122],[120,124]])
    print('SC 32 y SC 57. Teclas y alturas de 17 menús con opciones variables')

if __name__=='__main__':verify(*sys.argv[1:])
