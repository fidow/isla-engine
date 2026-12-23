"""LS 202 de la cárcel. Respuesta a una nueva visita y devolución de Usar."""
from collections import Counter
import json
from struct import pack
import subprocess
import sys
from reloj_mirador import DS, ROOT, message_clock, require


def verify(exe):
    cpu,records,run,word,_ = message_clock()

    def jump(pc):
        cpu.mem_write(DS+0x6f5a,pack('<HH',pc,0x4000))
        run(0x64fe,0x652a)
        return word(0x6f5a)

    def put(off,value):
        cpu.mem_write(DS+off,pack('<H',value))

    def bit(n,value):
        address = DS+0x4d44+n//8
        old = cpu.mem_read(address,1)[0]
        mask = 1<<(n%8)
        cpu.mem_write(address,bytes([(old|mask) if value else (old&~mask)]))

    def get(n):
        return bool(cpu.mem_read(DS+0x4d44+n//8,1)[0]&(1<<(n%8)))

    def owner(n,has):
        cpu.mem_write(DS+0x456a+n,bytes([1 if has else 15]))

    script = records[31,'LS_0202'][2][7:]
    cpu.mem_write(0x40000,script)
    put(0x7732,1)
    owner(586,False)
    bit(476,True)
    result = subprocess.check_output([exe,'--respuesta'],text=True).splitlines()
    tally = Counter()
    for bits,row in zip(range(2048),result,strict=True):
        # Otis ya conoce al protagonista. El repelente deja el inventario
        # al cambiarlo por el pastel. Se prueban incluso combinaciones forzadas.
        for n,value in ((91,bits&1),(119,not bits&2),(120,not bits&4),(121,not bits&8),
                        (95,bits&64),(93,bits&128),(304,bits&256),(477,bits&512),
                        (487,bits&1024),(486,False)):
            bit(n,value)
        owner(892,bits&16)
        owner(889,bits&16 and not bits&32)
        pc = 0x5c
        for _ in range(50):
            if pc in (0x14b,0x16c8,0x17bf,0x17f8,0x110):
                break
            # En 0106 se oculta la interfaz antes de la réplica. Omitir
            # esa llamada y conservar la consulta 010B del bit 486.
            pc = 0x10b if pc==0x106 else jump(pc)
        else:
            raise ValueError((bits,hex(pc)))
        menu = pc in (0x14b,0x110)
        if menu:
            require(jump(0x14b)==0x150 and jump(0x150)==0x155,'reinicio de la marca 487')
        require(tuple(map(int,row.split()))==(pc,get(487),menu),(bits,row,hex(pc),get(487),menu))
        tally[f'{pc:04X}'] += 1
    print('LS 202, respuestas y estado del menú',dict(tally))

    lines = json.loads((ROOT/'game/dialogues/carcel.json').read_bytes())
    for key,pcs in (('grateful',[0x13d2]),('noMore',[0x16d2,0x1751]),('alreadyTold',[0x17c4]),
                    ('needLawyer',[0x1802]),('dissolveLock',[0x1867]),('enoughTalk',[0x18b9])):
        pages = []
        for pc in pcs:
            require(script[pc:pc+3]==b'\x14\x04\x0f',pc)
            pages.extend(script[pc+3:script.index(0,pc+3)].split(b'\xff\x03'))
        require([p.decode('cp850') for p in pages]==lines[key],key)
    require(script[0x18b0:0x18b9]==bytes.fromhex('2e3c0000 11040b ae02'),'gesto al hablar de la cerradura')
    require(jump(0x13bb)==0x19e9,'salida de la lima')

    cake = records[31,'OC_0893'][2]
    cell = records[31,'OC_0414'][2]
    for opened in (False,True):
        cpu.mem_write(0x40000,cake)
        cpu.mem_write(DS+0x228a+3*893,bytes([4 if opened else 32]))
        put(0x6240,414)
        require(jump(0x32)==(0x43 if opened else 0x3b),'abrir o reenviar')
        if opened:
            put(0x5470,0)
            put(0x7730+2*7,893)
            require(jump(0x43)==0x49 and word(0x3d80)==414 and word(0x3daa)==893,'Usar')
        cpu.mem_write(0x40000,cell)
        put(0x6240,893)
        require(jump(jump(jump(0x69)))==(0x7e if opened else 0xb0),'respuesta')
    require(cell[0x80:cell.index(0,0x80)].decode('cp850')==lines['wasteFile'][0],'texto')
    print('11 páginas de Otis, salida a 19E9, gesto 11 y OC 893 → 414')


if __name__ == '__main__':
    verify(sys.argv[1])
