"""Contrasta SC 5, sus entradas y la respuesta de SC 2 con la copia de referencia."""
import json
from bloques import index_disks, require, root

records=index_disks(root/'MONKEY')

def script(room,name):
    return records[room,name][2][6:]

require(script(10,'SC_0001')[0x614:0x619]==bytes.fromhex('1a 1c 00 05 00'),'VAR_ENTRY_SCRIPT')
light=bytes.fromhex('70 0b 00 00')
require(script(10,'SC_0005')==light+b'\xa0','SC 5')
for room,offset in [(1,0x62),(20,0xd0),(62,0x34)]:
    require(script(room,'EN')[offset:offset+4]==light,(room,offset))

# Local[0] == 9 y VAR_CURRENT_LIGHTS == 0. En ambos saltos el destino es 016A.
branch=script(10,'SC_0002')[0x140:0x16a]
require(branch[:16]==bytes.fromhex('48 00 40 09 00 23 00 48 09 00 00 00 1c 00 d8 0f'),'SC 2, mirar')
require(branch[-4:]==bytes.fromhex('00 18 ab ff'),'SC 2, retorno a 0115')
lines=json.loads((root/'game/dialogues/respuestas.json').read_bytes())
require(lines['dark']==[branch[16:-4].decode('cp850')],'SC 2, texto')
print('SC 5, EN 1/20/62, SC 2 y respuesta de oscuridad contrastados')

def focus():
    """Ventana de luz de E8B4, aislada del bucle de vídeo."""
    from struct import pack
    from analizar import unpack
    from unicorn import Uc,UC_ARCH_X86,UC_MODE_16
    DS=0x197b0
    from unicorn.x86_const import UC_X86_REG_CS,UC_X86_REG_DS,UC_X86_REG_SS,UC_X86_REG_IP,UC_X86_REG_SP
    cpu=Uc(UC_ARCH_X86,UC_MODE_16)
    cpu.mem_map(0,0x60000)
    code,_=unpack((root/'MONKEY/MONKEY.EXE').read_bytes())
    cpu.mem_write(0,code)
    cpu.mem_write(0xe4c6,bytes([0xcb])) # Registro de rectángulos modificados.
    cpu.reg_write(UC_X86_REG_DS,DS>>4)
    cpu.reg_write(UC_X86_REG_SS,DS>>4)
    def word(address,value):
        cpu.mem_write(DS+address,pack('<H',value))
    def run(start,stop):
        cpu.reg_write(UC_X86_REG_CS,0)
        cpu.reg_write(UC_X86_REG_SP,0xf000)
        cpu.emu_start(start,stop,count=150000)
        require(cpu.reg_read(UC_X86_REG_IP)==stop,hex(start))
    for light in range(16):
        word(0x7742,light)
        run(0x4eb,0xe8b4 if light&4 and not light&2 else 0x503)
    word(0x7732,1)
    word(0x3b9c,144)
    word(0x6f70,0x4000)
    word(0x6f80,0x5000)
    word(0x729b,0x70)
    word(0x6f5c,0x3000)
    src=bytes(i%251+1 for i in range(320*144+160))
    cpu.mem_write(0x50006,src)
    word(0x7742,4)
    for w,h in ((7,7),(4,3),(0,7),(7,0)):
        word(0x6f5a,0)
        cpu.mem_write(0x30000,bytes([w,h,1]))
        run(0x8b34,0x8b7d)
        for x,y,camera in ((0,0,0),(163,87,0),(319,143,0),(325,77,20),(470,2,20)):
            word(0x769a,0)
            word(0x3d1c,x)
            word(0x3d90,y)
            word(0x394a,camera)
            cpu.mem_write(0x40006,bytes(len(src)))
            run(0xe8b4,0xeaf8)
            left=8*(camera+max(0,min(40-w,x//8-w//2-camera)))
            top=max(0,min(144-8*h,y-4*h))
            expected=bytearray(len(src))
            for j in range(8*h):
                side=min(j,8*h-1-j,7)
                trim=(8,5,4,3,2,1,1,0)[side]
                begin=(top+j)*320+left+trim
                end=begin+8*w-2*trim
                if end>begin:expected[begin:end]=src[begin:end]
            require(cpu.mem_read(0x40006,len(src))==expected,('foco',w,h,x,y,camera))
    print('Foco VGA, 20 casos de tamaño, posición y cámara')

if __name__=='__main__':
    focus()
