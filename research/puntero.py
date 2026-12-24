"""Rectángulos de las respuestas de texto en la edición DOS española."""
import json
from struct import pack
from unicorn import Uc, UC_ARCH_X86, UC_MODE_16, UC_HOOK_CODE
from unicorn.x86_const import (UC_X86_REG_AX, UC_X86_REG_DS, UC_X86_REG_SS,
                              UC_X86_REG_IP, UC_X86_REG_SP, UC_X86_REG_BP)
from reloj_mirador import ROOT, DS, unpack, index_disks, require


def check_speech(label):
    from reloj_mirador import message_clock
    cpu,records,run,word,glyphs=message_clock(face=2)
    # SC 14, printEgo con getVerb(Local[1]). Resolver el verbo activo.
    sc14=records[10,'SC_0014'][2][6:]
    cpu.mem_write(DS+0x769c+1,bytes([121]))
    for addr in [0x2012,0x5212]:cpu.mem_write(DS+addr+1,bytes([0]))
    cpu.mem_write(DS+0x6fee+4,pack('<HH',0,0x4100))
    cpu.mem_write(0x41006,label+bytes([0]))
    cpu.mem_write(DS+0x6000,bytes([1]))
    cpu.mem_write(DS+0x6242+34,pack('<H',121))
    cpu.mem_write(DS+0x3d44,pack('<H',0x2fd2))
    cpu.mem_write(0x42000,sc14[0xf9:0xfe])
    cpu.mem_write(DS+0xf004,pack('<HH',0,0x4200))
    run(0xa6de,0xa79a)
    require(cpu.mem_read(DS+0x2fd2,len(label)+1)==label+bytes([0]),'getVerb')
    for level in range(10):
        glyphs.clear()
        cpu.mem_write(DS+0x777a,pack('<H',9-level))
        cpu.mem_write(DS+0x5108,pack('<H',243-64))
        run(0xa353,0xa36e)
        cpu.mem_write(DS+0x3e92,pack('<H',word(0x5108)))
        cpu.mem_write(DS+0x3246,bytes([1]))
        cpu.mem_write(DS+0x6156,bytes([0]))
        cpu.mem_write(DS+0x2fd2,label+bytes(2))
        run(0xa422,0xa4f2)
        wrapped=bytes(cpu.mem_read(DS+0x2fd2,len(label)))
        require(wrapped==label.replace(b'de idiota',b'de\ridiota').replace(b'\xfe\x08     ',b'\xfe\x08@@@@@'),wrapped)
        require(len(glyphs)==69 and word(0x5978)==60+69*(9-level),level)
    print('Respuesta del casco. 69 caracteres en las diez velocidades')


def verify():
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x50000)
    cpu.mem_write(0,unpack((ROOT/'MONKEY/MONKEY.EXE').read_bytes())[0])
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,DS>>4)
    cpu.mem_write(DS+0x6f96,pack('<HH',0,0x4800))
    cpu.mem_write(0x48006,(ROOT/'MONKEY/901.LFL').read_bytes()[21:])
    # Omitir la búsqueda de la ventana y la escritura de píxeles. Conservar
    # el avance, desplazamientos, recorte y límites de todos los glifos.
    def skip(c,addr,size,data):c.reg_write(UC_X86_REG_IP,data)
    for start,end in [(0xacc9,0xacdb),(0xae4d,0xaf87)]:
        cpu.hook_add(UC_HOOK_CODE,skip,end,begin=start,end=start)
    def w(addr,v):cpu.mem_write(DS+addr,pack('<H',v))
    def r(addr):return int.from_bytes(cpu.mem_read(DS+addr,2),'little')
    def run(start,end):
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.reg_write(UC_X86_REG_BP,0xf100)
        cpu.emu_start(start,end,count=50000)
        require(cpu.reg_read(UC_X86_REG_IP)==end,hex(cpu.reg_read(UC_X86_REG_IP)))
    def draw(s,y,i=99):
        for addr,val in [(0x5980,1),(0x38e4,1),(0x769c,120),(0x5212,0),(0x4cd8,0)]:
            cpu.mem_write(DS+addr+i,bytes([val]))
        w(0x5118+2*i,0);w(0x527c+2*i,y)
        cpu.mem_write(DS+0x6fee+4*i,pack('<HH',0,0x4000))
        cpu.mem_write(0x40006,s+bytes([0]))
        w(0xf106,i);w(0xf108,0)
        run(0xb5ec,0xb6a6)
        return r(0x537c+2*i),r(0x5472+2*i)-y

    def hit(x,y):
        cpu.mem_write(DS+0xf000,pack('<HHhh',0x7000,0,x,y))
        run(0xb70a,0x7000)
        return cpu.reg_read(UC_X86_REG_AX)

    records=index_disks(ROOT/'MONKEY')
    glyphs=json.loads((ROOT/'assets/fonts/1.json').read_bytes())['glyphs']
    choices=checks=0
    for room,key,name,count in [(43,'SC_0057','gimnasio',25),(57,'SC_0055','puente',25),
                                (51,'LS_0207','circo',14)]:
        book=json.loads((ROOT/f'game/dialogues/{name}.json').read_bytes())
        options=records[room,key][2].split(bytes.fromhex('fa6400450000e40002'))[1:]
        require(len(options)==count,key)
        for j,part in enumerate(options):
            raw,stop,_=part.partition(bytes.fromhex('000692e500ff'))
            require(stop,(key,j))
            money=bytes.fromhex('ff04c200')
            for balance in ([2,30,203,1000] if money in raw else [0]):
                w(0x7730+388,balance)
                y=145+(j%6)*8
                width,height=draw(raw,y)
                if bytes.fromhex('fe08') in raw:
                    check_speech(raw)
                    require(room==51 and (width,height)==(251,16),'casco')
                    rows=[row.decode('cp850') for row in raw.split(bytes.fromhex('fe08'))]
                    require(book['haveHelmet']==['\n'.join(rows)],rows)
                    require([sum(glyphs[c]['w'] for c in row) for row in rows]==[251,101],rows)
                else:
                    text=raw.replace(money,str(balance).encode()).decode('cp850')
                    require((width,height)==(sum(glyphs[c]['w'] for c in text),8),(text,width,height))
                    if room!=51:
                        label=text.replace(chr(15),'™')
                        require(any(v[0].replace('{saldo}',str(balance))==label for v in book.values()),label)
                choices+=1
                for x in (-1,0,width-1,width):
                    for py in (y-1,y,y+height-1,y+height):
                        expected=99 if 0<=x<width and y<=py<y+height else 0
                        require(hit(x,py)==expected,(key,j,x,py,expected))
                        checks+=1
    print(choices,'rectángulos y',checks,'puntos de borde verificados en DOS')


if __name__=='__main__':verify()
