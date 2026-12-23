"""Coteja con la copia local la primera pausa, la selección, las esperas y OC 497."""
import subprocess
import sys
from struct import pack

from marcha_pueblo import disks, machine
from panoramas import Script
from reloj_mirador import DS, message_clock, require
from seleccion_dos import SeleccionDOS


def first():
    vm, dispatch = machine(38,320,72,4,2)
    s = Script()
    s.vm, s.cpu, s.dispatch = vm, vm.cpu, dispatch
    code = disks()[38,'LS_0203'][2][7:]
    require(code[0xa:0x18] == bytes.fromhex('2e3c0000 9c5500 9e010001015c00'), 'LS 203')
    # Desde delay(60) hasta walkActorTo, con el sonido de Var[85] ya cargado.
    # Se omite la llamada al controlador. Al llegar a la espera, ceder el turno.
    s.install(203,code[0xa:0xe]+code[0x11:0x18]+b'\x80')
    for i in range(13):
        dispatch()
        if s.read(0x6006) > 4:
            require(s.read(0x6006)==12, 'destino')
            return 3*i, int.from_bytes(code[0x14:0x16],'little'), int.from_bytes(code[0x16:0x18],'little')
        require(s.read(0x606a)==60-6*i,('delay',i))
        s.next_cycle()
    raise ValueError('primera orden ausente')


def lookout():
    s = Script()
    def dispatch(pc):
        s.w(0x6f5c,0x4000)
        s.w(0x6f5a,pc)
        s.vm.run(0x64fe,0x652a)
        return s.read(0x6f5a)
    objects = SeleccionDOS(38)
    s.cpu.mem_write(0x40000,disks()[38,'LS_0200'][2][7:])
    for n in range(4):
        for letter in (0,1):
            s.w(0x7730+2*195,n)
            s.w(0x4d44+449//8,letter*2)
            pc = dispatch(0)
            if pc == 7:
                pc = dispatch(pc)
            require(pc in (0xc,0x18),pc)
            # Omitir la colocación del actor y ejecutar setClass(498).
            dispatch(0xf if pc==0xc else 0x3f)
            hidden = bool(s.read(0x228a+3*498+2)&128)
            objects.clase(498,24,hidden)
            yield ''.join('1' if objects.hit(x,y)==498 else '0'
                          for y in range(0,144,8) for x in range(0,320,8))
    for n,pc in ((200,0x29),(201,0xb)):
        s.cpu.mem_write(0x40000,disks()[38,f'LS_{n:04d}'][2][7:])
        dispatch(pc)
        require(s.read(0x228a+3*(n-198)+2)&255 == 0x30, ('clases 150 y 149',n))


def waits():
    pattern = bytes.fromhex('1ac1000000 16640001 80 a8c100f6ff')
    found = sum(row[2].count(pattern) for row in disks().values())
    print('Secuencia de espera exacta en los discos',found)
    for room,n,pc in ((38,202,0x6a6),(38,202,0xc76),(53,217,0x1e4),(83,203,0x3c2)):
        s = Script()
        code = disks()[room,f'LS_{n:04d}'][2][7:]
        require(code[pc-5:pc+10]==pattern,(room,hex(pc)))
        s.call(0xe4a)
        s.install(n,code[pc-5:pc+10]+b'\x80')
        registers = []
        for i in range(62):
            if i==61:
                s.w(0x7730+2*193,120)
            s.dispatch()
            state = tuple(int.from_bytes(s.cpu.mem_read(s.vm.DS+at,4),'little') for at in (0x544c,0x5564))
            if i<61:
                require(s.read(0x6006)==10,('breakHere',i))
                registers.append(state)
            else:
                require(s.read(0x6006)==16 and state==registers[-1],('elección',i))
            s.next_cycle()
        yield [registers[n//3] for n in range(181)]


def offers():
    import json
    from reloj_mirador import ROOT
    cpu,records,run,word,_ = message_clock()
    lines = json.loads((ROOT/'game/dialogues/taberna.json').read_bytes())
    def jump(pc):
        cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        run(0x64fe,0x652a)
        return word(0x6f5a)
    def pages(data,at,key):
        raw = data[at:data.index(0,at)]
        require([v.decode('cp850') for v in raw.split(b'\xff\x03')]==lines[key],key)
    chiefs = records[28,'OC_0332'][2]
    cpu.mem_write(0x40000,chiefs)
    ids = {int(key[3:]) for _,key in records if key.startswith("OC_")}
    require(len(ids)==939,"tabla de objetos")
    for item in sorted(ids):
        cpu.mem_write(DS+0x6240,pack('<H',item))
        pc = 0x48
        for _ in range(3):
            pc = jump(pc)
            if pc not in (0x58,0x68):
                break
        trial = {721:1,729:3,586:2}.get(item,0)
        require(chiefs[pc:pc+6] == pack('<3BHB',10,220 if trial else 221,1,trial or 7,255),item)
    pages(chiefs,0x87,'wrongProof')
    dog = records[28,'OC_0350'][2]
    require(dog[0x30:0x3a]==bytes.fromhex('14 ff 01 07 00 18 01 3c 00 0f'),'voz 255, tinta 7')
    require(dog[0x43:0x47]==bytes.fromhex('ae02 d80f'),'espera y protagonista')
    pages(dog,0x3a,'snarl')
    pages(dog,0x47,'dogBone')
    intro = records[28,'LS_0222'][2][7:]
    require(intro[0xdf:0xec]==bytes.fromhex('12 f0 00 ae03 14ff 00 d200 3c00 ff'),'centro de cámara 240 y texto 210')
    script = records[28,'LS_0220'][2][7:]
    for pc,key in ((0x35,'alreadyKnows'),(0x8a,'shown'),(0x1469,'acceptSword'),
                   (0x1503,'acceptIdol'),(0x1594,'acceptGold')):
        pages(script,pc+3,key)
    require(script[0x1566:0x156a]==bytes.fromhex('29 4a02 00'),'retirada del ídolo')
    print('OC 332, 939 ofrecimientos, respuestas de LS 220 y OC 350')


def coins():
    cpu,records,run,word,_ = message_clock()
    def jump(pc):
        cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        run(0x64fe,0x652a)
        return word(0x6f5a)
    def put(off,value):
        cpu.mem_write(DS+off,pack('<H',value))
    def flags():
        return (word(0x4d47)>>5)&127
    stan = records[59,'SC_0056'][2][6:]
    cpu.mem_write(0x40000,stan)
    ships = []
    for pc in (0x8e5,0x941,0x997):
        require(jump(pc)==pc+5 and jump(0x15a9)==0x15b4,hex(pc))
        ships.append(word(0x6244))
    require(ships == [6,2,3], ships)
    for i in range(7):
        put(0x6242,672+i)
        require(jump(0x15a9)==0x15b4 and word(0x6244)==i,i)
        require(jump(0x1666)==0x166d and jump(0x19e9)==0x19f0,i)
        require(flags()==(2<<i)-1 and jump(0x1666)==0x171d,i)
    cash = records[38,'OC_0497'][2]
    cpu.mem_write(0x40000,cash)
    for item in (333,410,630,671,683,889,890):
        put(0x6240,item)
        put(0x7730+2*7,497)
        put(0x5470,0)
        require(jump(0x63)==0x69 and word(0x5470)==1,item)
        require((word(0x5345)&255,word(0x3d80),word(0x3daa))==(8,item,497),('reenvío',item))
    for n in range(128):
        for income,cost in ((0,1),(0,0),(2,2),(3,2)):
            put(0x6240,income)
            put(0x6242,cost)
            put(0x7730+2*194,5)
            put(0x4d47,(n<<5)|0x1000)
            pc = 0x6a
            for _ in range(40):
                if pc==0x9b:
                    break
                pc = jump(pc)
            require(pc==0x9b and word(0x4d47)&0x1000,('bit 36',pc))
            mask = sum(((flags()>>j)&1)<<i for i,j in enumerate(ships))
            yield word(0x7730+2*194), flags(), mask


if __name__ == '__main__':
    rows = iter(subprocess.check_output([sys.argv[1]],text=True).splitlines())
    opening = first()
    require(tuple(map(int,next(rows).split()))==opening,opening)
    print('LS 203, paso y primer destino',opening)
    for i,expected in enumerate(lookout()):
        require(next(rows)==expected,('498',i))
    print('LS 200, LS 201 y 5.760 muestras de selección del vigía')
    actual = [tuple(map(int,next(rows).split())) for _ in range(181)]
    for i,expected in enumerate(waits()):
        require(actual==expected,('espera',i))
    print('4 bucles de 61 sorteos y elección sin otro sorteo')
    for i,expected in enumerate(coins()):
        require(tuple(map(int,next(rows).split()))==expected,('497',i))
    require(next(rows,None) is None,'datos sobrantes')
    print('7 reenvíos, 7 marcas y 512 cambios de saldo y ofertas')
    offers()
