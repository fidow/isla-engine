"""SC 25 y 31. Comprueba las puertas con clase 6 y la excepción del sheriff."""
from struct import pack
import json
import subprocess
import sys
from bloques import children,root
from reloj_mirador import DS,message_clock,require

cpu,records,run,word,_=message_clock()

def install(room,name):
    skip=0 if name.startswith('OC_') else 7 if name.startswith('LS_') else 6
    code=records[room,name][2][skip:]
    cpu.mem_write(0x40000,code)
    return code


def put(address,value):
    cpu.mem_write(DS+address,pack('<H',value))


def store(address,value):
    cpu.mem_write(DS+address,bytes([value]))


def step(pc):
    cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
    run(0x64fe,0x652a)
    return word(0x6f5a)


def debug_only():
    script=install(10,'SC_0014')
    require(script[0x162:0x164]==bytes.fromhex('d8 0f'),'SC 14, 0162')
    put(0x6240,4)
    put(0x6242,64)
    for mode in (0,1):
        for active in (0,1):
            put(0x7730+2*39,mode)
            store(0x6053,2*active)
            store(0x60b7,2)
            put(0x60cc,56)
            pc=0x10a
            for _ in range(6):
                pc=step(pc)
                if pc in (0x18f,0x140):
                    break
            require(pc==(0x140 if mode and active else 0x18f),(mode,active,pc))
    store(0x6053,0)
    put(0x7730+2*39,0)
    print('SC 14, cuatro combinaciones de depuración y SC 56 activo')


def doors():
    directory,=[b for _,kind,b in children((root/'MONKEY/000.LFL').read_bytes(),0) if kind==b'0O']
    def init(door):
        data=directory[8+4*door:12+4*door]
        cpu.mem_write(DS+0x228a+3*door,data[:3])
        store(0x456a+door,data[3])
        put(0x773e,door)
        put(0x7732,1)
    def outcome(door,argument):
        install(10,'SC_0025')
        put(0x6240,argument)
        pc=0
        for _ in range(4):
            pc=step(pc)
            if pc in (0x19,0x3a,0x65):
                break
        require(word(0x6240)==door,(door,'VAR_ME'))
        # 0019 inicia la apertura. 003A muestra el rechazo y 0065 termina.
        return {0x19:1,0x3a:2,0x65:0}[pc]
    def action(room,door,verb):
        obj=install(room,f'OC_{door:04}')
        entries={obj[i]:obj[i+1]+256*obj[i+2] for i in range(19,obj[18]-1,3)}
        if verb==90:
            # OC del botón secundario. Dos instrucciones fijan Var[181].
            step(step(entries[90]))
            verb=word(0x7730+2*181)
        if verb in (6,7,8):
            pos=entries[verb]
            require(obj[pos:pos+3]==bytes.fromhex('0a 1f ff'),(door,verb))
            install(10,'SC_0031')
            put(0x6240,0)
            put(0x5470,0)
            pc=0
            for _ in range(4):
                pc=step(pc)
            require(word(0x5470)==1 and word(0x3d80)==door,('SC 31',door))
            verb=word(0x5345)&255
            install(room,f'OC_{door:04}')
        require(verb==1,(door,verb))
        pc=entries[verb]
        if door==634:
            pc=step(step(pc))
            if pc==0x33:
                return 3
        require(obj[pc:pc+2]==b'\x0a\x19',(door,pc))
        argument=door if obj[pc+2]==1 else 0
        if argument:
            require(obj[pc+3:pc+5]==pack('<H',door),door)
        return outcome(door,argument)

    report=[]
    for door,room in ((303,25),(314,27)):
        init(door)
        for verb in ((1,8,6,7,90) if door==303 else (1,8,90)):
            report.append((door,0,action(room,door,verb)))
        # La entrega abre la puerta y desactiva la clase 6 en ambas caras.
        install(25,'LS_0205')
        pc=0x252 if door==303 else 0x25d
        require(step(step(pc))==pc+11,door)
        require(outcome(door,door)==0,door)
        # Tras la orden de cerrar se vuelve a poder abrir por SC 31.
        install(10,'SC_0026')
        put(0x6240,door)
        require(step(0x15)==0x19,door)
        report.append((door,1,word(0x456a+door)>>4&15))
        report.append((door,1,action(room,door,8)))

    for door in (632,634):
        for stage in range(3):
            init(door)
            if stage:
                if door==632:
                    install(53,'LS_0210')
                    require(step(0x46c)==0x473,door)
                else:
                    install(53,'LS_0214')
                    require(step(0)==7 and step(0x29)==0x30,door)
            # OC 634 reserva otra respuesta para quien lleva el manual.
            store(0x456a+890,(15,1,14)[stage])
            for verb in (1,8,90):
                report.append((door,stage,action(53,door,verb)))

    init(784)
    install(75,'OC_0784')
    require(step(0x45)==0x4e,'escotilla con llave')
    install(72,'OC_0759')
    require(step(0x2e)==0x35,'desbloqueo de 784')
    install(75,'OC_0784')
    require(step(0x45)==0x94 and outcome(784,784)==1,'escotilla sin bloqueo')
    lines=json.loads((root/'game/dialogues/respuestas.json').read_bytes())
    original=install(10,'SC_0025')
    require(original[0x3c:0x64].decode('cp850')==lines['lockedDoor'][0],'texto de SC 25')
    cell=json.loads((root/'game/dialogues/carcel.json').read_bytes())
    upstairs=install(53,'OC_0634')
    require(upstairs[0x35:upstairs.index(0,0x35)].decode('cp850')==cell['sheriff'][0],'texto de OC 634')
    return report


if __name__=='__main__':
    debug_only()
    expected=doors()
    rows=subprocess.check_output([sys.argv[1],'--puertas'],text=True).splitlines()
    actual=[tuple(map(int,row.split())) for row in rows]
    require(actual==expected,(expected,actual))
    print(len(expected),'acciones de puertas en 25, 27 y 53 y control de escotilla 784')
