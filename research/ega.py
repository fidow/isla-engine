"""Verifica los argumentos de vídeo, las tablas SP y el tramado de dos líneas."""
import csv
import json
import re
from collections import Counter
import sys
from struct import pack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_INSN, UC_HOOK_MEM_WRITE
from unicorn.x86_const import (UC_X86_INS_OUT, UC_X86_REG_DI, UC_X86_REG_SI, UC_X86_REG_AX, UC_X86_REG_DX, UC_X86_REG_BP, UC_X86_REG_CS,
    UC_X86_REG_DS, UC_X86_REG_SS, UC_X86_REG_SP, UC_X86_REG_IP)
from analizar import ROOT, unpack
from bloques import index_disks, children, read_block, require, transform

DS=0x197b0
BASE=0x40000
FILE=ROOT/'assets/ega.json'


def extract():
    tables={}
    for disk in range(1,9):
        data=(ROOT/f'MONKEY/DISK{disk:02}.LEC').read_bytes().translate(transform)
        for _,tag,lf in children(data,6):
            if tag!=b'LF' or lf[12:14]!=b'RO':continue
            key=f"{int.from_bytes(lf[6:8],'little'):04}"
            _,room=read_block(lf,8)
            blocks=[b for _,kind,b in children(room,6) if kind==b'SP']
            if not blocks:continue
            require(key not in tables and len(blocks)==1 and len(blocks[0])==262,key)
            tables[key]=blocks[0][6:].hex()
    require(set(tables)=={p.stem for p in (ROOT/'assets/palettes').glob('*.json')},'salas SP')
    return tables


def script_modes():
    records=index_disks(ROOT/'MONKEY')
    counts=Counter()
    with (ROOT/'research/cobertura.csv').open(encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            block=row['bloque']
            raw=records[int(row['sala_de_archivo']),block][2]
            for line in (ROOT/row['origen']).read_text('utf8').splitlines():
                if 'VAR_VIDEOMODE' not in line:continue
                match=re.match(r'([0-9A-F]+): unless \(VAR_VIDEOMODE (==|!=) (\d+)\)',line)
                require(match,line)
                at,op,n=match.groups()
                start=int(at,16)+(7 if block.startswith('LS_') else 6)
                require(raw[start:start+5]==pack('<BHH',0x48 if op=='==' else 8,49,int(n)),line)
                counts[op,int(n)]+=1
    require(counts=={('==',4):216,('!=',4):2,('==',14):2},counts)
    print(sum(counts.values()),'comparaciones de la variable 49')


def verify(tables):
    image,_=unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())
    require(image[DS+0x533:DS+0x536]==b'SP\0','nombre de bloque')
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x100000)
    cpu.mem_write(0,image)
    def word(address,value):
        cpu.mem_write(DS+address,pack('<H',value))
    def run(start,stop,cs=0):
        cpu.reg_write(UC_X86_REG_CS,cs)
        cpu.reg_write(UC_X86_REG_DS,DS>>4)
        cpu.reg_write(UC_X86_REG_SS,DS>>4)
        cpu.reg_write(UC_X86_REG_SP,0xe000)
        cpu.emu_start(start,stop,count=20000)
        require(cpu.reg_read(UC_X86_REG_IP)+16*cs==stop,hex(start))

    cases=0
    for args,forced in [('',0),('e',14),('E',14),('V',19),('v',19),('Ev',19),('Ve',14)]:
        word(0xe004,len(args)+1)
        word(0xe006,0x9000)
        for i,c in enumerate(args,1):
            word(0x9000+2*i,0x9100+2*i)
            cpu.mem_write(DS+0x9100+2*i,bytes([ord(c),0]))
        run(0,0x35a)
        require(cpu.mem_read(DS+0x2008,2)==pack('<H',forced),args)
        for a in range(6):
            for b in range(6):
                cpu.reg_write(UC_X86_REG_BP,0xc000)
                cpu.mem_write(DS+0xbffc,bytes([a,0,b,0]))
                run(0xf230,0xf28a)
                expected=forced or (19 if max(a,b)>=4 else 14 if max(a,b)==3 else 0)
                for start,end in [(0xf0f6,0xf0fe),(0xa40,0xa48)]:
                    run(start,end)
                    require(cpu.mem_read(DS+0x7792,2)==pack('<H',expected),(args,a,b))
                cases+=1

    # El manejador de SetPalColor recibe origen en SI y destino en DI.
    records=index_disks(ROOT/'MONKEY')
    shore=records[48,'LS_0200'][2][7:]
    exit48=records[48,'EX'][2][6:]
    forest=records[58,'EN'][2][6:]
    require(records[48,'EN'][2][6+0x41:6+0x44]==bytes.fromhex('2a c8 ff'),'inicio LS 200')
    require(shore[0x34:0x36]==bytes([128,128]) and
            shore[0x42:]==bytes.fromhex('80 80 18 e1 ff a0'),'cesiones LS 200')
    require(shore[7:28]==bytes.fromhex('1a64006500 fa6400040cff 466400 4464006a00f0ff'),'resaltado')
    require(exit48[0x13:0x28]==shore[7:16]+bytes([13])+shore[17:28],'salida del inventario')
    ports=[]
    def capture(cpu,port,size,value,user):
        if port==0x3c0:ports.append(value)
    cpu.hook_add(UC_HOOK_INSN,capture,None,1,0,UC_X86_INS_OUT)
    def registers(block,start,count,expected):
        ports.clear()
        word(0x2098,0)
        for i in range(start,start+6*count,6):
            require(block[i:i+2]==bytes([0x33,4]),i)
            cpu.reg_write(UC_X86_REG_SI,int.from_bytes(block[i+2:i+4],'little'))
            cpu.reg_write(UC_X86_REG_DI,int.from_bytes(block[i+4:i+6],'little'))
            run(0x96ef,0x96fa)
        require(cpu.mem_read(DS+0x2098,1)==bytes([2]),'actualizar registros')
        run(0xf3c2,0xf3f2)
        require(ports==expected,(hex(start),ports))
    run(0xf322,0xf339)
    registers(shore,0x1c,4,[10,20,13,22])
    registers(shore,0x36,2,[10,22,13,20])
    registers(exit48,7,2,[10,18,13,21])
    run(0xf322,0xf339)
    registers(forest,0x75e,2,[4,22,5,6])
    print('Registros EGA del cable, salida y flores verificados')
    from PIL import Image
    def counts(file,key,colors=None):
        with Image.open(ROOT/'assets'/file) as image:
            histogram=image.histogram()
        table=bytes.fromhex(tables[key])
        total=Counter()
        for index,n in enumerate(histogram):
            if not n or (colors and not index):continue
            pair=table[colors[index] if colors else index]
            total[pair>>4]+=n
            total[pair&15]+=n
        return total
    samples=[counts('backgrounds/0048.png','0048'),counts('objects/0048-0596.png','0048')]
    for suit in ['0001','0035','0036']:
        colors=json.loads((ROOT/f'assets/animations/{suit}.json').read_bytes())['palette']
        samples.append(counts(f'sprites/{suit}.png','0048',colors))
    require(all(not c[10] and not c[13] for c in samples),'tintas alternas de 48')
    flowers=counts('objects/0058-0659.png','0058')
    require((flowers[4],flowers[5])==(148,28),'tintas de flores')

    # Cargar dos tablas de 256 tintas desde el bloque SP.
    cpu.reg_write(UC_X86_REG_BP,0xc000)
    word(0x2e8c,0)
    word(0x2e8e,BASE>>4)
    word(0x4f92,0)
    word(0x2098,1)
    word(0x4cb6,0)
    word(0x4cbc,0)
    word(0x4e56,2)
    word(0x32ca,0)
    word(0x73c6,0)
    word(0x34b8,0x5000)
    masks=[]
    dots=[]
    def port(cpu,port,size,value,user):
        if port==0x3cf and value:masks.append(value)
    def latch(cpu,access,address,size,value,user):
        dots.append(value)
    cpu.hook_add(UC_HOOK_INSN,port,None,1,0,UC_X86_INS_OUT)
    cpu.hook_add(UC_HOOK_MEM_WRITE,latch,None,0xa7fff,0xa7fff)
    for key,hexes in tables.items():
        data=bytes.fromhex(hexes)
        cpu.mem_write(BASE,data)
        cpu.reg_write(UC_X86_REG_AX,0)
        cpu.reg_write(UC_X86_REG_DX,BASE>>4)
        run(0xf36d,0xf3b3)
        high=bytes(c>>4 for c in data)
        low=bytes(c&15 for c in data)
        require(cpu.mem_read(DS+0x162e,256)==high and cpu.mem_read(DS+0x172e,256)==low,key)
        for i in range(0,256,8):
            strip=bytes(range(i,i+8))
            cpu.mem_write(0x50000,strip)
            cpu.mem_write(0x50140,strip)
            word(0x34b6,0)
            cpu.mem_write(DS+0x182e,b'\xff'*8)
            masks.clear()
            dots.clear()
            run(0x13cea,0x140d8,0xf55)
            # Cada línea de ocho píxeles produce dos grupos de ocho puntos.
            previous=[255]*8
            expected=[]
            for left,right in [(high,low),(low,high)]:
                for start in (0,4):
                    group=[p for j in strip[start:start+4] for p in (left[j],right[j])]
                    expected.extend((128>>k,v) for k,v in enumerate(group) if previous[k]!=v)
                    previous=group
            require(len(masks)==len(dots) and list(zip(masks,dots))==expected,(key,i))
    print(cases,'configuraciones de arranque,',len(tables),'tablas SP,',len(set(tables.values())),'distintas,',len(tables)*256,'pares de tintas')


if __name__=='__main__':
    script_modes()
    data=extract()
    verify(data)
    if '--export' in sys.argv:
        FILE.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n','utf8')
    require(json.loads(FILE.read_bytes())==data,'assets/ega.json')
